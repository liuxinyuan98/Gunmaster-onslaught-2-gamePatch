# -*- coding: utf-8 -*-
"""中文修复版 SWF 构建：Bug1/Bug2 修复 + 全量中文化（DefineText->DefineEditText + 字节码字符串）。
用法: python build_cn.py [out_swf] [src_swf]
  src_swf 默认读环境变量 GMO2_SWF 或仓库根目录的 gmo2.swf（原版游戏本体需自行准备，不随仓库分发）
  out_swf 默认写到仓库 dist/gmo2_zh.swf
"""
import json, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO_ROOT = os.path.dirname(HERE)
DATA = os.path.join(REPO_ROOT, 'data')
from swflib import Swf, parse_edit_text, rebuild_edit_text
from mk_edittext import make_edit_text
from build_zh import load, find_def, fix_restart_btn, patch_playmusic
from po2 import skip_matrix, skip_cxform
import strrewrite as SR
import btn2
from sprparse import subtags

INV = {x['cid']: x for x in json.load(open(os.path.join(DATA, 'inv_text2.json'), encoding='utf-8'))}
MET = json.load(open(os.path.join(DATA, '_metrics.json')))['fonts']
CNW = json.load(open(os.path.join(DATA, '_cnw.json'), encoding='utf-8'))

PAD = 140

def asc(fid, h):
    return int(int(MET[str(fid)]['a'] * 20) * h / 1280)

def desc(fid, h):
    return int(int(MET[str(fid)]['d'] * 20) * h / 1280)

# cid -> (text, key, al, anchor, overrides)
# al: 0=left 1=right 2=center; anchor = x for al0/al1, center for al2 (in DefineText local twips)
T = {
    9:   ('加载中…', '9', 2, 992, {}),
    18:  ('访问 lostvectors.com 获取更多精彩游戏！', '18', 2, 1438, {}),
    91:  ('名称', '91', 1, 1404, {}),
    94:  ('×', '94', 2, 1438, {}),
    96:  ('选项', '96', 2, 1438, {}),
    107: ('音乐', '107', 1, 1528, {}),
    108: ('音效', '108', 1, 1706, {}),
    110: ('当前模式：', '110', 2, 1328, {}),
    113: ('模式', '113', 1, 1404, {}),
    115: ('音乐：Marcus Tyr', '115', 0, 0, {}),
    174: ('排行榜', '174', 2, 1666, {}),
    472: ('得分', '472', 0, 2060, {}),
    473: ('关卡', '473', 0, 160, {}),
    474: ('游戏结束', '474', 2, 2926, {}),
    476: ('重新开始', '476', 2, 1438, {}),
    506: ('目标', '506', 2, 226, {}),
    508: ('敌人', '508', 2, 452, {}),
    510: ('提示', '510', 2, 226, {}),
    512: ('火箭', '512', 2, 490, {}),
    513: ('帮助主题：', '513', 0, 0, {}),
    515: ('榴弹', '515', 2, 490, {}),
    517: ('机枪', '517', 2, 490, {}),
    519: ('操作', '519', 2, 490, {}),
    535: ('关卡：', '535', 0, 0, {}),
    574: ('帧率', '574', 0, 0, {}),
    599: ('×', '599', 2, 96, {}),
    601: ('已暂停', '601', 2, 1180, {}),
    603: ('血量', '603', 0, -68, {}),
    612: ('选项', '612', 2, 386, {}),
    613: ('排行', '613', 2, 473, {}),
    614: ('帮助', '614', 2, 366, {}),
    616: ('关卡', '616', 0, 0, {}),
    670: ('玩家：', '670', 0, 0, {}),
    672: ('得分：', '672', 0, 0, {}),
    683: ('我已满 17 岁', '683', 2, 1576, {}),
    684: ('我未满 17 岁', '684', 2, 1570, {}),
    685: ('请选择你的年龄组：', '685', 2, 4870, {}),
}

# 特殊：cid 520 三行居中
SPECIAL_520 = dict(text='更多精彩小游戏\n访问\nwww.lostvectors.com', fid=8, h=400, color='ffffff',
                   x_min=-712, x_max=4168, y_min=-31, y_max=1560, lead=40, al=2, multi=True)

def cvt_texts(swf):
    t520 = swf.tags[INV[520]['idx']] if False else None
    for i, t in enumerate(swf.tags):
        if t['code'] != 11:
            continue
        cid = struct.unpack_from('<H', t['data'], 0)[0]
        if cid == 520:
            s = SPECIAL_520
            flags = 0x308d | 0x20
            lay = {'al': 2, 'l': 0, 'r': 0, 'ind': 0, 'lead': 40}
            data = make_edit_text(cid, (s['x_min'], s['x_max'], s['y_min'], s['y_max']), flags,
                                  s['fid'], s['h'], s['color'], lay, var=b'', text=s['text'])
            swf.tags[i]['code'] = 37
            swf.tags[i]['data'] = data
            continue
        if cid not in T:
            continue
        text, key, al, anchor, ov = T[cid]
        info = INV[cid]
        r = info['runs'][0]
        fid = ov.get('fid', r['fid'])
        h = ov.get('h', r['h'])
        color = ov.get('color', r['col'])
        m = info['mtx']
        base = m['ty'] + r['yo']
        W = int(CNW[key]['advUpper']) + PAD
        if al == 0:
            x_min = anchor - 40
            x_max = x_min + 80 + W
        elif al == 1:
            x_max = anchor + 40
            x_min = x_max - 80 - W
        else:
            x_min = anchor - 40 - W // 2
            x_max = x_min + 80 + W
        y_min = base - 40 - asc(fid, h)
        y_max = y_min + 80 + asc(fid, h) + desc(fid, h) + 40
        flags = 0x308d
        lay = {'al': al, 'l': 0, 'r': 0, 'ind': 0, 'lead': 40}
        data = make_edit_text(cid, (x_min, x_max, y_min, y_max), flags, fid, h, color, lay, var=b'',
                              text=text)
        swf.tags[i]['code'] = 37
        swf.tags[i]['data'] = data
        print('cvt cid %-4d %-30s bounds=(%d,%d,%d,%d) fid=%d h=%d al=%d' % (cid, text, x_min, x_max, y_min, y_max, fid, h, al))

# ---------------- 字节码字符串 ----------------
HELP_TEXT = {
    673: '尽可能活得更久。\n消灭敌人赚取分数。\n拾取箱子补充弹药与生命。\n躲避爆炸与敌人的子弹。',
    676: '敌人有多种类型……提示：每个敌人都有弱点。',
    678: '按 C 键下蹲；下蹲时枪械瞄准精度大幅提高，而且你是更小的目标。下蹲时一旦移动角色就会站起。你可以站在哨塔平台上，但平台地板挡不住敌人的子弹。坠落的飞机会产生爆炸并伤害你。任何爆炸都会伤害你。',
    680: '点击鼠标左键发射火箭弹，火箭弹会尽量跟随鼠标光标飞行。急转弯时可能撞到其他物体。',
    683: '单击左键发射一枚触碰即爆的火箭推进榴弹（RPG）。千万别往自己脚下打！',
    685: '机枪是无需换弹的全自动步枪，但会耗尽弹药。连续开火越久，弹道越散；下蹲可提高精度。注意：射击时准星会变形，红线离鼠标中心越远，枪口越飘。UZI 通用同款子弹，射速更快，但子弹速度较低。',
}

HELP_CTRL = [
    '操作说明：\n',
    'A（按住）：向左移动\n',
    'D（按住）：向右移动\n',
    'W（按住）：向上爬梯\n',
    'S（按住）：向下爬梯\n',
    'E：投掷手雷\n',
    'R：投掷感应地雷\n',
    '空格：跳跃（连按两次二段跳）\n',
    'C（按一下）：下蹲（瞄准更准，但下蹲时不能移动）\n',
    '数字键：切换武器\n',
]
# tag691 pool 2..11 相同
CTRL_POOL = {i: HELP_CTRL[i - 2].encode('utf-8') for i in range(2, 12)}

PAUSE_POOL = {3: '继续'.encode('utf-8'), 4: '暂停'.encode('utf-8')}

MAIN_POOL = {
    20: '新纪录！第 1 名',
    21: '新纪录！第 2 名',
    22: '新纪录！第 3 名',
    23: '枪法不错！',
    24: '还不错，继续练习。',
    25: '哎呀……下次好运！',
    26: '新手提示：用鼠标左键开火 :P',
    259: '关',
    261: '开',
    285: '循序',
    286: '枪法不错！',
}
MAIN_POOL = {k: v.encode('utf-8') for k, v in MAIN_POOL.items()}

OPT_TEXTS = {
    0x2000 | 0x0: None,
}

def spool(mapping):
    def fn(kind, idx, value):
        if kind == 'pool' and idx in mapping:
            return mapping[idx]
        return None
    return fn

def patch_btn_lit(swf, idx, newtext):
    r = btn2.parse(swf.tags[idx]['data'])
    assert len(r['acts']) == 1
    a = r['acts'][0]
    assert a['len'] == 0, a['len']
    body = a['body']
    # 取该按钮 action 中最长的字符串字面量（即帮助正文）作为替换目标
    lits = []
    def collect(kind, k, v):
        if kind == 'lit':
            lits.append(v)
        return None
    SR.rewrite(body, collect)
    target = max(lits, key=len)
    def fn(kind, k, v):
        if kind == 'lit' and v == target:
            return newtext.encode('utf-8')
        return None
    nb = SR.rewrite(body, fn)
    assert nb != body, ('btn lit not replaced', idx, target[:40])
    swf.tags[idx]['data'] = swf.tags[idx]['data'][:a['body_off']] + nb
    print('btn', idx, len(body), '->', len(nb), '(%d chars -> %d chars)' % (len(target), len(newtext)))

def patch_btn_pool(swf, idx, mapping):
    r = btn2.parse(swf.tags[idx]['data'])
    a = r['acts'][0]
    assert a['len'] == 0
    nb = SR.rewrite(a['body'], spool(mapping))
    swf.tags[idx]['data'] = swf.tags[idx]['data'][:a['body_off']] + nb
    print('btn pool', idx, len(a['body']), '->', len(nb))

def rebuild_sprite(data, fn):
    """fn(sub_index, code, body) -> new bytes or None"""
    out = bytearray(data[:4]); p = 4; k = 0
    while p < len(data):
        hdr = struct.unpack_from('<H', data, p)[0]; code = hdr >> 6; ln = hdr & 0x3f; hl = 2
        if ln == 0x3f:
            ln = struct.unpack_from('<I', data, p + 2)[0]; hl = 6
        body = data[p + hl:p + hl + ln]
        nb = fn(k, code, body)
        if nb is None:
            nb = body
        if len(nb) < 0x3f and hl == 2:
            out += struct.pack('<H', (code << 6) | len(nb)) + nb
        else:
            out += struct.pack('<HI', (code << 6) | 0x3f, len(nb)) + nb
        p += hl + ln; k += 1
        if code == 0:
            break
    return bytes(out)

def patch_spr_doaction(swf, tagidx, subidx, mapping):
    def fn(k, code, body):
        if k == subidx and code == 12:
            return SR.rewrite(body, spool(mapping))
        return None
    swf.tags[tagidx]['data'] = rebuild_sprite(swf.tags[tagidx]['data'], fn)

def patch_po2_ca(body, fn):
    """fn(ev, kc, payload) -> new payload | None; rebuilds PO2 with updated action lengths"""
    flags = body[0]; p = 1
    p += 2
    if flags & 2: p += 2
    if flags & 4: p = skip_matrix(body, p)
    if flags & 8: p = skip_cxform(body, p, True)
    if flags & 0x10: p += 2
    if flags & 0x20: p = body.index(b'\0', p) + 1
    if flags & 0x40: p += 2
    if not (flags & 0x80):
        return None
    prefix = body[:p]
    q = p + 2 + 4
    recs = []
    allp = q
    while True:
        ev = struct.unpack_from('<I', body, q)[0]; q += 4
        if ev == 0:
            break
        ln = struct.unpack_from('<I', body, q)[0]; q += 4
        kc = None
        if ev & 0x020000:
            kc = body[q]; q += 1; ln -= 1
        payload = body[q:q + ln]; q += ln
        recs.append((ev, kc, payload))
    # 保留终止事件的 4 字节 0 标志（parse_po2 的 end 包含它）
    suffix = body[q - 4:]
    out = bytearray(prefix) + body[p:allp]
    changed = False
    for ev, kc, payload in recs:
        np = fn(ev, kc, payload)
        if np is None:
            np = payload
        else:
            changed = True
        ln = len(np) + (1 if kc is not None else 0)
        out += struct.pack('<II', ev, ln)
        if kc is not None:
            out.append(kc)
        out += np
    out += suffix
    return bytes(out)

def patch_spr153(swf):
    mapping_lit = {
        b'Toggle sound effects on/off': '切换音效开/关'.encode('utf-8'),
        b'Toggle looping music on/off': '切换循环音乐开/关'.encode('utf-8'),
        b'Progressive: different amounts and types of enemies for each level.\n\nAll Mode: every enemy has an equal chance of being loaded.\n\nIn both modes, the difficulty increases as the levels increase.':
            '循序渐进：每个关卡的敌人数量和类型都不同。\n\n全部模式：所有敌人被装载的几率相同。\n\n两种模式下，难度都会随关卡提升。'.encode('utf-8'),
    }
    def ca_fn(ev, kc, payload):
        # only rewrite the push-literal actions (event 0x2000) containing opt_text
        if ev & 0x2000 and b'opt_text' in payload:
            nb = SR.rewrite(payload, lambda kind, k, v: mapping_lit.get(v) if kind == 'lit' else None)
            if nb != payload:
                print('   spr153 ca rewritten', len(payload), '->', len(nb))
                return nb
        return None
    def fn(k, code, body):
        if code == 26 and (body[0] & 0x80):
            nb = patch_po2_ca(body, ca_fn)
            if nb is not None and nb != body:
                return nb
        return None
    swf.tags[153]['data'] = rebuild_sprite(swf.tags[153]['data'], fn)

def patch_stepper(swf):
    mp = {b'progressive': '循序'.encode('utf-8'), b'all': '全部'.encode('utf-8')}
    def ca_fn(ev, kc, payload):
        nb = SR.rewrite(payload, lambda kind, k, v: mp.get(v) if kind == 'pool' else None)
        if nb != payload:
            print('   stepper ca rewritten', len(payload), '->', len(nb))
            return nb
        return None
    nb = patch_po2_ca(swf.tags[1201]['data'], ca_fn)
    swf.tags[1201]['data'] = nb

def patch_main_pool(swf):
    d = swf.tags[872]['data']
    nd = SR.rewrite(d, lambda kind, k, v: MAIN_POOL.get(k) if kind == 'pool' else None)
    print('main script', len(d), '->', len(nd))
    swf.tags[872]['data'] = nd

def patch_et(swf, pairs):
    """pairs: cid -> (var|None, text|None)"""
    for i, t in enumerate(swf.tags):
        if t['code'] != 37:
            continue
        et = parse_edit_text(t['data'])
        cid = et['cid']
        if cid in pairs:
            var, text = pairs[cid]
            t['data'] = rebuild_edit_text(et, var=var, text=text)
            print('et', cid, 'text ->', text)

def build(out, src=None):
    swf = load(src)
    fix_restart_btn(swf)
    patch_playmusic(swf, 90000)
    cvt_texts(swf)
    for idx, txt in HELP_TEXT.items():
        patch_btn_lit(swf, idx, txt)
    patch_btn_pool(swf, 687, CTRL_POOL)
    patch_spr_doaction(swf, 691, 1, CTRL_POOL)
    patch_spr_doaction(swf, 945, 1, PAUSE_POOL)
    patch_spr153(swf)
    patch_stepper(swf)
    patch_main_pool(swf)
    patch_et(swf, {
        606: (None, '继续'.encode('utf-8')),
        101: (None, '关'.encode('utf-8')),
        103: (None, '关'.encode('utf-8')),
        111: (None, '循序'.encode('utf-8')),
    })
    raw = swf.build()
    open(out, 'wb').write(raw)
    print('wrote', out, len(raw))
    return raw

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO_ROOT, 'dist', 'gmo2_zh.swf')
    src = sys.argv[2] if len(sys.argv) > 2 else None
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    build(out, src)
