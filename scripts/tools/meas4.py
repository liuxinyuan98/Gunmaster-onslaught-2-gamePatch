# -*- coding: utf-8 -*-
"""测量 64px 字体度量（CanvasFontRenderer 口径）+ 每条中文译文所需宽度。
输出 _metrics.json: {fid: {a,d,px_per_em...}}, widths: {key: width_twips}
用法: python meas4.py
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cdplib
DATA = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'data')

# font id -> canvas font string (Ruffle to_font_str: italic? bold? "64px \"family\"")
FONTS = {
    8:   'bold 64px "Courier New"',
    89:  'bold 64px "Arial"',
    93:  'bold 64px "Comic Sans MS"',
    505: '64px "Arial"',
    560: 'bold 64px "Courier New CE"',
}

# (key, fid, text)
ITEMS = [
    ('9',   8,  '加载中…'),
    ('18',  8,  '访问 lostvectors.com 获取更多精彩游戏！'),
    ('91',  89, '名称'),
    ('94',  93, '×'),
    ('96',  8,  '选项'),
    ('107', 89, '音乐'),
    ('108', 89, '音效'),
    ('110', 8,  '当前模式：'),
    ('113', 89, '模式'),
    ('115', 89, '音乐：Marcus Tyr'),
    ('174', 89, '排行榜'),
    ('472', 89, '得分'),
    ('473', 89, '关卡'),
    ('474', 89, '游戏结束'),
    ('476', 89, '重新开始'),
    ('506', 505,'目标'),
    ('508', 505,'敌人'),
    ('510', 505,'提示'),
    ('512', 505,'火箭'),
    ('513', 505,'帮助主题：'),
    ('515', 505,'榴弹'),
    ('517', 505,'机枪'),
    ('519', 505,'操作'),
    ('520', 8,  '更多精彩小游戏'),
    ('520b',8,  'www.lostvectors.com'),
    ('535', 8,  '关卡：'),
    ('574', 8,  '帧率'),
    ('599', 8,  '×'),
    ('601', 89, '已暂停'),
    ('603', 8,  '血量'),
    ('612', 505,'选项'),
    ('613', 505,'排行'),
    ('614', 505,'帮助'),
    ('616', 8,  '关卡'),
    ('670', 8,  '玩家：'),
    ('672', 8,  '得分：'),
    ('683', 8,  '我已满 17 岁'),
    ('684', 8,  '我未满 17 岁'),
    ('685', 8,  '请选择你的年龄组：'),
    ('502c', 89, '操作说明：'),
    ('502a', 89, 'A（按住）：向左移动'),
    ('502l', 89, 'C（按一下）：下蹲（瞄准更准，但下蹲时不能移动）'),
    ('606', 89, '继续'),
    ('101', 8,  '关'),
    ('opt1', 89, '切换音效开/关'),
    ('opt2', 89, '切换循环音乐开/关'),
    ('opt3', 89, '循序渐进：每个关卡的敌人数量和类型都不同。'),
    ('go1', 89, '新纪录！第 1 名'),
]

JS = r"""
(function(){
  var cv=document.createElement('canvas'); var ctx=cv.getContext('2d');
  var fonts=__FONTS__; var items=__ITEMS__;
  var out={fonts:{},widths:{}};
  for (var k in fonts){
    ctx.font=fonts[k]; var t=ctx.measureText('Myjg');
    out.fonts[k]={a:t.fontBoundingBoxAscent, d:t.fontBoundingBoxDescent, w:t.width};
  }
  for (var i=0;i<items.length;i++){
    var it=items[i]; ctx.font=fonts[it[1]];
    out.widths[it[0]]=ctx.measureText(it[2]).width;
  }
  return JSON.stringify(out);
})()
"""

if __name__ == '__main__':
    c = cdplib.CDP(9480, os.path.join(HERE, '_ud_meas4'), 'about:blank')
    c.pump(0.6)
    js = JS.replace('__FONTS__', json.dumps({str(k): v for k, v in FONTS.items()}, ensure_ascii=False))
    js = js.replace('__ITEMS__', json.dumps([[k, str(f), t] for k, f, t in ITEMS], ensure_ascii=False))
    res = c.ev(js)
    c.close()
    if isinstance(res, dict) and '__exc' in res:
        print('ERR', res); sys.exit(1)
    data = json.loads(res)
    json.dump(data, open(os.path.join(DATA, '_metrics.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(data, ensure_ascii=False, indent=1))
