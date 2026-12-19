# -*- coding: utf-8 -*-
"""AVM1 字节码遍历/重写：处理 Push/ConstantPool/DefineFunction/DefineFunction2/With。
所有跳转均为相对偏移，长度变化不影响跳转正确性（前提：重写后指令边界一致）。
回调 fn(kind, idx, value) -> newvalue|None
  kind='lit': Push 字面字符串 (value=bytes, 不含 \0)
  kind='pool': ConstantPool 字符串 (value=bytes)，idx=pool index
  kind='push': 整条 Push 指令（不重写字面量，仅用于自定义）
返回 (new_bytes, changed)
"""
import struct

CTRL_OPS = {0x00, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09}  # no payload (inline)


def _push_items(body):
    """logical Push payload list; each item = dict(kind, raw...)"""
    items = []
    j = 0
    while j < len(body):
        t = body[j]; j += 1
        if t == 0:
            e = body.index(b'\0', j); items.append(('str', body[j:e])); j = e + 1
        elif t == 1:
            items.append(('raw', body[j:j + 4])); j += 4
        elif t == 2:
            items.append(('null', b''))
        elif t == 3:
            items.append(('undef', b''))
        elif t == 4:
            items.append(('raw1', body[j:j + 1])); j += 1
        elif t == 5:
            items.append(('raw1', body[j:j + 1])); j += 1
        elif t == 6:
            items.append(('raw', body[j:j + 8])); j += 8
        elif t == 7:
            items.append(('raw', body[j:j + 4])); j += 4
        elif t == 8:
            items.append(('c1', body[j:j + 1])); j += 1
        elif t == 9:
            items.append(('c2', body[j:j + 2])); j += 2
        else:
            raise ValueError('bad push type %d' % t)
    return items


def _enc_push(items):
    b = bytearray()
    for k, v in items:
        if k == 'str':
            b += b'\x00' + v + b'\x00'
        elif k == 'raw':
            tmap = {4: 1, 8: 6}
            # infer type from original prefix? keep explicit kinds instead
            raise ValueError('raw needs type')
    return bytes(b)


def _enc_items(items):
    """items: list of (type_byte, payload_bytes)"""
    b = bytearray()
    for t, p in items:
        b += bytes([t]) + p
    return bytes(b)


def _iter_ins(d):
    """yield (start, op, payload, nextpos) for top-level instructions"""
    i = 0; n = len(d)
    while i < n:
        st = i; op = d[i]; i += 1
        if op >= 0x80:
            if i + 2 > n:
                raise ValueError('truncated op %02x' % op)
            ln = struct.unpack_from('<H', d, i)[0]; i += 2
            body = d[i:i + ln]; i += ln
        else:
            ln = 0; body = b''
        yield st, op, body, i


def scan(d, res, where='', consts=None):
    """collect all (where_ctx, kind, string) for review"""
    c = consts or []
    for st, op, body, nxt in _iter_ins(d):
        if op == 0x88:
            cnt = struct.unpack_from('<H', body, 0)[0]; p = 2; c = []
            for _ in range(cnt):
                e = body.index(b'\0', p); c.append(body[p:e]); p = e + 1
            for k, s in enumerate(c):
                res.append((where, 'pool', k, s))
        elif op == 0x96:
            for t, v in _pitems(body):
                if t == 'str':
                    res.append((where, 'lit', -1, v))
        elif op in (0x9B, 0x8E):
            hdr, clen = _fn_split(op, body)
            scan(body[len(hdr):len(hdr) + clen], res, where + '.fn', c)
        elif op == 0x94:
            wl = struct.unpack_from('<H', body, 0)[0]
            scan(body[2:2 + wl], res, where + '.with', c)


def _pitems(body):
    """returns list of (kind, value) with kinds: str/float4/null/undef/r1/bool/f8/int/c1/c2"""
    items = []; j = 0; n = len(body)
    while j < n:
        t = body[j]; j += 1
        if t == 0:
            e = body.index(b'\0', j); items.append(('str', body[j:e])); j = e + 1
        elif t == 1:
            items.append(('f32', body[j:j + 4])); j += 4
        elif t == 2:
            items.append(('null', None))
        elif t == 3:
            items.append(('undef', None))
        elif t == 4:
            items.append(('reg', body[j:j + 1])); j += 1
        elif t == 5:
            items.append(('bool', body[j:j + 1])); j += 1
        elif t == 6:
            items.append(('f64', body[j:j + 8])); j += 8
        elif t == 7:
            items.append(('int', body[j:j + 4])); j += 4
        elif t == 8:
            items.append(('c1', body[j:j + 1])); j += 1
        elif t == 9:
            items.append(('c2', body[j:j + 2])); j += 2
        else:
            raise ValueError('bad push item type %d at %d' % (t, j - 1))
    return items


_TYPE_OF = {'str': 0, 'f32': 1, 'null': 2, 'undef': 3, 'reg': 4, 'bool': 5, 'f64': 6, 'int': 7, 'c1': 8, 'c2': 9}


def _enc_pe(items):
    b = bytearray()
    for k, v in items:
        b.append(_TYPE_OF[k])
        if k in ('null', 'undef'):
            continue
        b += v
        if k == 'str':
            b += b'\x00'   # AVM1 Push 字符串以 \0 结尾
    return bytes(b)


def _fn_split(op, body):
    """returns (header_bytes, code_len) where body = header + code"""
    j = 0
    e = body.index(b'\0', j); j = e + 1
    if op == 0x8E:
        np = struct.unpack_from('<H', body, j)[0]; j += 2
        j += 1  # register count
        j += 2  # flags (u16)
        for _ in range(np):
            j += 1  # register
            e = body.index(b'\0', j); j = e + 1
    else:
        np = struct.unpack_from('<H', body, j)[0]; j += 2
        for _ in range(np):
            e = body.index(b'\0', j); j = e + 1
    clen = struct.unpack_from('<H', body, j)[0]; j += 2
    return body[:j], clen


def rewrite(d, fn, consts=None):
    """fn(kind, idx, value_bytes) -> new bytes or None.
    kind: 'lit' (Push literal), 'pool' (ConstantPool string).
    Returns new bytes."""
    out = bytearray()
    c = list(consts) if consts else []
    for st, op, body, nxt in _iter_ins(d):
        if op == 0x88:
            cnt = struct.unpack_from('<H', body, 0)[0]; p = 2; c = []
            for _ in range(cnt):
                e = body.index(b'\0', p); c.append(body[p:e]); p = e + 1
            nc = []
            for k, s in enumerate(c):
                r = fn('pool', k, s)
                nc.append(r if r is not None else s)
            nb = bytearray(struct.pack('<H', len(nc)))
            for s in nc:
                nb += s + b'\0'
            out += b'\x88' + struct.pack('<H', len(nb)) + bytes(nb)
        elif op == 0x96:
            items = _pitems(body); changed = False
            for k, (t, v) in enumerate(items):
                if t == 'str':
                    r = fn('lit', k, v)
                    if r is not None and r != v:
                        items[k] = ('str', r); changed = True
            nb = _enc_pe(items)
            if changed:
                out += b'\x96' + struct.pack('<H', len(nb)) + nb
            else:
                out += b'\x96' + struct.pack('<H', len(body)) + body
        elif op in (0x9B, 0x8E):
            hdr, clen = _fn_split(op, body)
            code = body[len(hdr):len(hdr) + clen]
            ncode = rewrite(code, fn, c)
            if ncode != code:
                h = bytearray(hdr)
                # locate codeSize position: last 2 bytes before code in hdr
                struct.pack_into('<H', h, len(h) - 2, len(ncode))
                nb = bytes(h) + ncode
                out += bytes([op]) + struct.pack('<H', len(nb)) + nb
            else:
                out += bytes([op]) + struct.pack('<H', len(body)) + body
        elif op == 0x94:
            wl = struct.unpack_from('<H', body, 0)[0]
            inner = body[2:2 + wl]
            ninner = rewrite(inner, fn, c)
            nb = struct.pack('<H', len(ninner)) + ninner
            out += b'\x94' + struct.pack('<H', len(nb)) + nb
        else:
            if op >= 0x80:
                out += bytes([op]) + struct.pack('<H', len(body)) + body
            else:
                out += bytes([op])
    return bytes(out)
