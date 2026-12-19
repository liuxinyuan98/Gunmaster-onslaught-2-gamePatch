# -*- coding: utf-8 -*-
"""中文修复版 SWF 构建：Bug1/Bug2 修复 + 全量中文化。
用法: python build_zh.py <out_swf> [phase=...]
阶段: bugs -> 仅修 bug；texts -> 加 DefineText 中文化；all -> 全部
"""
import struct, sys, json, re, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from swflib import Swf
from mk_edittext import make_edit_text
from swflib import parse_edit_text, rebuild_edit_text

# 原版 SWF 路径：优先命令行/环境变量 / 仓库根目录的 gmo2.swf（本仓库不包含游戏本体，需自行准备）
REPO_ROOT = os.path.dirname(HERE)
SRC = os.environ.get('GMO2_SWF') or os.path.join(REPO_ROOT, 'gmo2.swf')
STOP_SEQ = bytes.fromhex('960a0008ff07010000000900011c9603000901015217')

def load(src=None):
    path = src or SRC
    if not os.path.exists(path):
        raise SystemExit(
            '找不到原版 SWF：%s\n'
            '本仓库不包含游戏本体，请自行获取 GunMaster Onslaught 2.0 的原版 gmo2.swf（471,713 字节，Flash 6 / CWS 头），\n'
            '放到仓库根目录并命名为 gmo2.swf，或用参数 / 环境变量 GMO2_SWF 指定路径。' % path)
    return Swf(open(path, 'rb').read())

def find_def(swf, name):
    d = swf.tags[872]['data']
    base = d.find(b'\x9b', 0)
    while base >= 0:
        if d[base+3:base+3+len(name)+1] == name + b'\x00':
            break
        base = d.find(b'\x9b', base+1)
    assert base >= 0, name
    p = base + 3 + len(name) + 1
    np = struct.unpack_from('<H', d, p)[0]; p += 2
    for _ in range(np):
        p = d.index(b'\x00', p) + 1
    csoff = p
    cs = struct.unpack_from('<H', d, p)[0]; p += 2
    return base, csoff, p, cs

# ---------------- Bug 1 ----------------
def fix_restart_btn(swf):
    t = swf.tags[634]; d = bytearray(t['data'])
    a = b'\x1c\x96\x02\x00\x08\x01\x52\x17'   # _root.closeGameOver()
    b = b'\x1c\x96\x02\x00\x08\x02\x52\x17'   # _root.restartGame()
    assert d.count(a) == 1 and d.count(b) == 1
    i, j = d.index(a), d.index(b)
    d[i:i+len(a)], d[j:j+len(b)] = bytes(d[j:j+len(b)]), bytes(d[i:i+len(a)])
    t['data'] = bytes(d)

# ---------------- Bug 2 ----------------
def patch_playmusic(swf, threshold=90000):
    t = swf.tags[872]; d = bytearray(t['data'])
    base, csoff, cstart, cs = find_def(swf, b'playMusic')
    assert cs == 124, cs
    code = bytes(d[cstart:cstart+cs])
    ins = STOP_SEQ
    # 在 code 偏移 70（Push "music.mp3",1,g_song 之前）插入 stop 序列
    nc = bytearray(code[:70] + ins + code[70:])
    # 两处 If（If@7 / If@54）原目标 124 → 149
    # If@7: op at 7, len at 8..9, offset at 10..11 (目标 = 12 + off)
    # If@54: op at 54, len at 55..56, offset at 57..58 (目标 = 59 + off)
    assert nc[7] == 0x9d and nc[54] == 0x9d
    old1 = struct.unpack_from('<h', nc, 10)[0]; old2 = struct.unpack_from('<h', nc, 57)[0]
    assert 12 + old1 == 124 and 59 + old2 == 124, (old1, old2)
    struct.pack_into('<h', nc, 10, 124 + len(ins) - 12)
    struct.pack_into('<h', nc, 57, 124 + len(ins) - 59)
    # 重播阈值 80000 → 90000
    k = nc.index(b'\x07' + struct.pack('<i', 80000))
    struct.pack_into('<i', nc, k + 1, threshold)
    struct.pack_into('<H', d, csoff, len(nc))
    d[cstart:cstart+cs] = nc
    t['data'] = bytes(d)

if __name__ == '__main__':
    # 用法: python build_zh.py [out_swf] [src_swf]
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO_ROOT, 'dist', 'gmo2_fix.swf')
    src = sys.argv[2] if len(sys.argv) > 2 else None
    swf = load(src)
    fix_restart_btn(swf)
    patch_playmusic(swf)
    raw = swf.build()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'wb').write(raw)
    print('wrote', out, len(raw))
