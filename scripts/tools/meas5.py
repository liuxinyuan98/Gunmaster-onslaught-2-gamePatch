# -*- coding: utf-8 -*-
"""测量中文版每条文本在目标字号下的渲染宽度（twips 上界）：按字形逐个 round_to_pixel 累加。
输出 _cnw.json: {key: width_twips_upper}
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cdplib
DATA = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'data')

FONTS = {8:'bold 64px "Courier New"', 89:'bold 64px "Arial"', 93:'bold 64px "Comic Sans MS"', 505:'64px "Arial"', 560:'bold 64px "Courier New CE"'}

# (key, fid, h, text)
ITEMS = [
 ('9',8,320,'加载中…'),
 ('18',8,320,'访问 lostvectors.com 获取更多精彩游戏！'),
 ('91',89,480,'名称'),
 ('94',93,480,'×'),
 ('96',8,480,'选项'),
 ('107',89,480,'音乐'),
 ('108',89,480,'音效'),
 ('110',8,320,'当前模式：'),
 ('113',89,480,'模式'),
 ('115',89,400,'音乐：Marcus Tyr'),
 ('174',89,480,'排行榜'),
 ('472',89,480,'得分'),
 ('473',89,480,'关卡'),
 ('474',89,700,'游戏结束'),
 ('476',89,480,'重新开始'),
 ('506',505,240,'目标'),
 ('508',505,240,'敌人'),
 ('510',505,240,'提示'),
 ('512',505,320,'火箭'),
 ('513',505,240,'帮助主题：'),
 ('515',505,240,'榴弹'),
 ('517',505,240,'机枪'),
 ('519',505,240,'操作'),
 ('520',8,400,'更多精彩小游戏'),
 ('520b',8,400,'访问'),
 ('520c',8,400,'www.lostvectors.com'),
 ('535',8,600,'关卡：'),
 ('574',8,480,'帧率'),
 ('599',8,320,'×'),
 ('601',89,480,'已暂停'),
 ('603',8,320,'血量'),
 ('612',505,240,'选项'),
 ('613',505,240,'排行'),
 ('614',505,240,'帮助'),
 ('616',8,240,'关卡'),
 ('670',8,240,'玩家：'),
 ('672',8,240,'得分：'),
 ('683',8,320,'我已满 17 岁'),
 ('684',8,320,'我未满 17 岁'),
 ('685',8,320,'请选择你的年龄组：'),
 ('606',89,360,'继续'),
 ('606b',89,360,'暂停'),
 ('101',8,480,'关'),
 ('101b',8,480,'开'),
]

JS = r"""
(function(){
  var cv=document.createElement('canvas'); var ctx=cv.getContext('2d');
  var fonts=__FONTS__; var items=__ITEMS__;
  var out={};
  for (var i=0;i<items.length;i++){
    var it=items[i]; var key=it[0], fid=it[1], h=it[2], text=it[3];
    ctx.font=fonts[fid];
    var adv=0;
    for (var ch of Array.from(text)){
      var w=ctx.measureText(ch).width;       // px @64
      var advT=Math.trunc(w*20);             // Twips::from_pixels(w)
      var scaled=Math.trunc(advT*(h/1280));  // i32
      var px=Math.round(scaled/20);          // round_to_pixel
      adv+=px*20;
    }
    out[key]={advUpper: adv + text.length*10, len: Array.from(text).length};
  }
  return JSON.stringify(out);
})()
"""
if __name__ == '__main__':
    c = cdplib.CDP(9481, os.path.join(HERE, '_ud_meas5'), 'about:blank')
    c.pump(0.6)
    js = JS.replace('__FONTS__', json.dumps({str(k): v for k, v in FONTS.items()}, ensure_ascii=False))
    js = js.replace('__ITEMS__', json.dumps([[k, str(f), h, t] for k, f, h, t in ITEMS], ensure_ascii=False))
    res = c.ev(js)
    c.close()
    if isinstance(res, dict) and '__exc' in res:
        print('ERR', res); sys.exit(1)
    data = json.loads(res)
    json.dump(data, open(os.path.join(DATA, '_cnw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, v in data.items(): print(k, v)
