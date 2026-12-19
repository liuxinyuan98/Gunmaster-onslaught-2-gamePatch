# -*- coding: utf-8 -*-
"""把 DefineText 转换为等价的 DefineEditText（同 cid），用于中文化显示。"""
import struct
from swftext5 import Bits

def enc_rect(xmin, xmax, ymin, ymax):
    def nbits(v):
        n = 1
        for arr in ((xmin, ymin), (xmax, ymax)):
            pass
        for val in (xmin, xmax, ymin, ymax):
            m = 1
            while not (-(1 << (m - 1)) <= val <= (1 << (m - 1)) - 1):
                m += 1
            n = max(n, m)
        return n
    nb = max(1, max((v.bit_length() + 1) if v >= 0 else ((~v).bit_length() + 1) for v in (xmin, xmax, ymin, ymax)))
    # simpler: two's complement minimal bits
    nb = 1
    for v in (xmin, xmax, ymin, ymax):
        for m in range(1, 32):
            lo = -(1 << (m - 1)); hi = (1 << (m - 1)) - 1
            if lo <= v <= hi:
                nb = max(nb, m); break
    bits = []
    bits.append((nb, 5))
    for v in (xmin, xmax, ymin, ymax):
        vv = v & ((1 << nb) - 1)
        bits.append((vv, nb))
    out = bytearray(); cur = 0; n = 0
    for val, k in bits:
        for i in range(k - 1, -1, -1):
            cur = (cur << 1) | ((val >> i) & 1); n += 1
            if n == 8:
                out.append(cur); cur = 0; n = 0
    if n:
        out.append(cur << (8 - n))
    return bytes(out)

def make_edit_text(cid, bounds, flags, fid, height, color, layout=None, var=b'', text=None):
    """bounds=(xmin,xmax,ymin,ymax) twips; flags int; color 'rrggbb'; layout dict or None"""
    b = bytearray()
    b += struct.pack('<H', cid)
    b += enc_rect(*bounds)
    b += struct.pack('<H', flags)
    if flags & 1:
        b += struct.pack('<H', fid)
    if flags & 0x8000:
        b += b'\0'
    if flags & 1 or flags & 0x8000:
        b += struct.pack('<H', height)
    if flags & 4:
        b += bytes.fromhex(color) + b'\xff'
    if flags & 2:
        b += struct.pack('<H', 0)
    if flags & 0x2000:
        al = layout.get('al', 0) if layout else 0
        l = layout.get('l', 0) if layout else 0
        r = layout.get('r', 0) if layout else 0
        ind = layout.get('ind', 0) if layout else 0
        lead = layout.get('lead', 0) if layout else 0
        b += struct.pack('<BHHhh', al, l, r, ind, lead)
    b += var + b'\0'
    if text is not None:
        b += text.encode('utf-8') + b'\0'
    return bytes(b)
