# -*- coding: utf-8 -*-
"""SWF(CWS) 顶层 tag 解析 / 重写工具。"""
import struct, zlib

class Swf:
    def __init__(self, raw):
        self.raw = raw
        self.sig = raw[:3]
        self.ver = raw[3]
        body = zlib.decompress(raw[8:]) if self.sig == b'CWS' else raw[8:]
        self.body = body
        nb = body[0] >> 3
        self.hdr_len = (5 + 4 * nb + 7) // 8 + 4   # rect bytes + framerate(2)+framecount(2)
        self.tags = self._parse(body, self.hdr_len)

    @staticmethod
    def _parse(buf, p):
        out = []
        while p < len(buf):
            hdr = struct.unpack_from('<H', buf, p)[0]
            code = hdr >> 6; ln = hdr & 0x3f; hlen = 2
            if ln == 0x3f:
                ln = struct.unpack_from('<I', buf, p + 2)[0]; hlen = 6
            do = p + hlen
            out.append({'p': p, 'code': code, 'hlen': hlen, 'len': ln, 'do': do, 'data': buf[do:do + ln], 'ext': (hlen == 6)})
            p += hlen + ln
            if code == 0:
                break
        return out

    def build(self, tags=None):
        """tags: list of dicts (modified copies). returns bytes of CWS."""
        tags = tags if tags is not None else self.tags
        out = bytearray(self.body[:self.hdr_len])
        for t in tags:
            d = t['data']
            code = t['code']
            ln = len(d)
            if ln < 0x3f and not t.get('ext'):
                out += struct.pack('<H', (code << 6) | ln) + d
            else:
                out += struct.pack('<HI', (code << 6) | 0x3f, ln) + d
        body = bytes(out)
        comp = zlib.compress(body, 9)
        hdr = bytearray(self.raw[:8])
        # SWF 规范：FileLength 是【解压后】整文件长度（8 + body），不是压缩后长度
        struct.pack_into('<I', hdr, 4, 8 + len(body))
        return bytes(hdr) + comp

def cstr(b, p):
    e = b.index(b'\0', p)
    return b[p:e], e + 1

def rect_len(b, p):
    nb = b[p] >> 3
    return (5 + 4 * nb + 7) // 8

def parse_edit_text(data):
    """returns dict with offsets, for patching ver_name/initial text."""
    cid = struct.unpack_from('<H', data, 0)[0]
    p = 2 + rect_len(data, 2)
    flags = struct.unpack_from('<H', data, p)[0]; p += 2
    if flags & 1: p += 2
    if flags & 0x8000:
        _, p = cstr(data, p)
    if flags & 1 or flags & 0x8000: p += 2
    if flags & 4: p += 4
    if flags & 2: p += 2
    if flags & 0x2000: p += 9
    vstart = p
    _, p = cstr(data, p)
    vend = p
    tstart = tend = None
    if flags & 0x80:
        tstart = p
        _, p = cstr(data, p)
        tend = p - 1
    return {'cid': cid, 'flags': flags, 'vstart': vstart, 'vend': vend, 'tstart': tstart, 'tend': tend, 'data': data}

def rebuild_edit_text(et, var=None, text=None):
    d = et['data']
    vs, ve = et['vstart'], et['vend']
    if et['tstart'] is not None:
        ts, te = et['tstart'], et['tend']
        new = d[:vs] + (var if var is not None else d[vs:ve]) + d[ve:ts] + (text if text is not None else d[ts:te]) + d[te:]
    else:
        new = d[:vs] + (var if var is not None else d[vs:ve]) + d[ve:]
        if text is not None:
            # 原本无初始文本：需要置 HAS_TEXT 位并在末尾追加 text+0
            new = bytearray(new)
            fl = struct.unpack_from('<H', new, 2 + rect_len(new, 2))[0]
            fl |= 0x80
            struct.pack_into('<H', new, 2 + rect_len(new, 2), fl)
            new = bytes(new) + text + b'\0'
    return new
