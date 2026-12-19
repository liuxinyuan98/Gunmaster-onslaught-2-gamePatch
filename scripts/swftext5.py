# -*- coding: utf-8 -*-
"""精确提取 DefineText(11) 文本：按 Ruffle bit-level 语义解析。"""
import struct, zlib, sys

class Bits:
    def __init__(self, b, bitpos=0):
        self.b = b; self.bitpos = bitpos
    def ub(self, n):
        v = 0
        for _ in range(n):
            v = (v << 1) | ((self.b[self.bitpos >> 3] >> (7 - (self.bitpos & 7))) & 1)
            self.bitpos += 1
        return v
    def sb(self, n):
        v = self.ub(n)
        if n and (v >> (n - 1)) & 1:
            v -= (1 << n)
        return v
    def align(self):
        self.bitpos = (self.bitpos + 7) & ~7
    def pos(self):
        return self.bitpos >> 3

def rect(b, p):
    bs = Bits(b, p * 8)
    nb = bs.ub(5)
    for _ in range(4):
        bs.sb(nb)
    bs.align()
    return bs.pos()

def matrix(b, p):
    bs = Bits(b, p * 8)
    if bs.ub(1):
        nb = bs.ub(5)
        bs.sb(nb); bs.sb(nb)
    if bs.ub(1):
        nb = bs.ub(5)
        bs.sb(nb); bs.sb(nb)
    nb = bs.ub(5)
    bs.sb(nb); bs.sb(nb)
    bs.align()
    return bs.pos()

def font2_codes(data):
    cid = struct.unpack_from('<H', data, 0)[0]
    flags = data[2]; nlen = data[4]
    p = 5 + nlen
    ng = struct.unpack_from('<H', data, p)[0]
    wide = bool(flags & 0x04)
    sz = 2 if wide else 1
    start = len(data) - ng * sz
    if wide:
        return cid, [struct.unpack_from('<H', data, start + 2 * k)[0] for k in range(ng)]
    return cid, [data[start + k] for k in range(ng)]

def parse_text(data, fonts):
    cid = struct.unpack_from('<H', data, 0)[0]
    p = 2
    p = rect(data, p)
    p = matrix(data, p)
    gb = data[p]; ab = data[p + 1]; p += 2
    runs = []
    while p < len(data):
        flags = data[p]; p += 1
        if flags == 0:
            break
        fid = None
        if flags & 0x08:
            fid = struct.unpack_from('<H', data, p)[0]; p += 2
        color = None
        if flags & 0x04:
            color = data[p:p + 3].hex(); p += 3
        if flags & 0x01: p += 2
        if flags & 0x02: p += 2
        height = None
        if flags & 0x08:
            height = struct.unpack_from('<H', data, p)[0]; p += 2
        ng = data[p]; p += 1
        bs = Bits(data, p * 8)
        s = ''
        for _ in range(ng):
            gi = bs.ub(gb)
            adv = bs.sb(ab)
            codes = fonts.get(fid)
            if codes is not None and gi < len(codes):
                c = codes[gi]
                if c:
                    s += chr(c)
        bs.align(); p = bs.pos()
        runs.append((fid, height, color, s))
        if p >= len(data): break
    return cid, runs

def main(path):
    raw = open(path, 'rb').read()
    body = zlib.decompress(raw[8:]) if raw[:3] == b'CWS' else raw[8:]
    def tags(buf, start):
        out = []; p = start
        while p < len(buf):
            hdr = struct.unpack_from('<H', buf, p)[0]; code = hdr >> 6; ln = hdr & 0x3f; hlen = 2
            if ln == 0x3f:
                ln = struct.unpack_from('<I', buf, p + 2)[0]; hlen = 6
            out.append((p, code, hlen, ln, p + hlen))
            p += hlen + ln
            if code == 0: break
        return out
    nbits = body[0] >> 3
    t = tags(body, (5 + 4 * nbits + 7) // 8 + 4)
    fonts = {}
    for i, (p, code, hln, ln, do) in enumerate(t):
        if code == 48:
            cid, codes = font2_codes(body[do:do + ln])
            fonts[cid] = codes
            print('FONT2 cid', cid, 'glyphs', len(codes), repr(''.join(chr(c) if 32 <= c < 127 else '.' for c in codes)))
    print()
    for i, (p, code, hln, ln, do) in enumerate(t):
        if code == 11:
            data = body[do:do + ln]
            try:
                cid, runs = parse_text(data, fonts)
                s = ''.join(r[3] for r in runs)
                print('DT idx %-4d cid %-4d len %-4d : %r  | runs=%r' % (i, cid, ln, s, runs[:6]))
            except Exception as e:
                print('DT idx %-4d ERR %s  hex=%s' % (i, e, data.hex(' ')))

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'gmo2.swf')
