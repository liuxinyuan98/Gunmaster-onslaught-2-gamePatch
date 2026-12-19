# -*- coding: utf-8 -*-
"""构建《孤胆枪手》中文版单文件 HTML：
   - 内嵌 ruffle.js + wasm + gmo2_zh.swf（中文化 + Bug1/Bug2 SWF 层修复）
   - 页面层修复 Bug2：backgroundExecutionMode=none；切到后台挂起 AudioContext；
     回到前台恢复；pagehide/beforeunload 销毁 Ruffle 实例并关闭 AudioContext。
用法:
  python build_cn_html.py <gmo2_zh.swf> <out_html> [--ruffle-dir DIR] [--wasm FILE]
    先运行 tools/get_ruffle.py 把 Ruffle 0.8.0 的 ruffle.js + wasm 下载到 <仓库根>/vendor/ruffle/
    --ruffle-dir 默认 <仓库根>/vendor/ruffle
    --wasm 默认自动在该目录下找 ruffle_web_bg.QDRSAAAZ.wasm / ruffle_web-wasm_mvp_bg.UMWKJ7EM.wasm / ruffle_web_bg.wasm
"""
import base64, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)

def _opt(flag, default=None):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default

_args = [a for a in sys.argv[1:] if not a.startswith('--')]
# 剔除 --flag value 里的 value
_skip = set()
for flag in ('--ruffle-dir', '--wasm'):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if i + 1 < len(sys.argv):
            _skip.add(sys.argv[i + 1])
_args = [a for a in _args if a not in _skip and not a.startswith('--')]

swf_path = _args[0] if len(_args) > 0 else os.path.join(REPO_ROOT, 'dist', 'gmo2_zh.swf')
out_path = _args[1] if len(_args) > 1 else os.path.join(REPO_ROOT, 'dist', '孤胆枪手-中文版.html')
RUFFLE_DIR = _opt('--ruffle-dir') or os.environ.get('RUFFLE_DIR') or os.path.join(REPO_ROOT, 'vendor', 'ruffle')

if not os.path.exists(os.path.join(RUFFLE_DIR, 'ruffle.js')):
    raise SystemExit(
        '找不到 Ruffle：%s/ruffle.js\n'
        '先运行: python scripts/tools/get_ruffle.py\n'
        '（会下载 @ruffle-rs/ruffle 0.8.0 的 ruffle.js 与两个 wasm 到 vendor/ruffle/；\n'
        '  本仓库不随附 Ruffle 二进制，只保留其 MIT / Apache-2.0 许可文本于 third_party/ruffle/）' % RUFFLE_DIR)

wasm_path = _opt('--wasm')
if not wasm_path:
    for cand in ('ruffle_web_bg.QDRSAAAZ.wasm', 'ruffle_web-wasm_mvp_bg.UMWKJ7EM.wasm', 'ruffle_web_bg.wasm'):
        p = os.path.join(RUFFLE_DIR, cand)
        if os.path.exists(p):
            wasm_path = p
            break
if not wasm_path or not os.path.exists(wasm_path):
    raise SystemExit('找不到 wasm 播放器内核（在 %s 下），请先运行 tools/get_ruffle.py' % RUFFLE_DIR)
if not os.path.exists(swf_path):
    raise SystemExit('找不到 SWF：%s\n先运行: python scripts/build_cn.py dist/gmo2_zh.swf' % swf_path)

ruffle_js = open(os.path.join(RUFFLE_DIR, 'ruffle.js'), encoding='utf-8').read()
wasm_b64 = base64.b64encode(open(wasm_path, 'rb').read()).decode()
swf_b64 = base64.b64encode(open(swf_path, 'rb').read()).decode()

cfg = {
    "autoplay": "on",
    "unmuteOverlay": "hidden",
    "letterbox": "on",
    "scale": "showAll",
    "quality": "high",
    "openUrlMode": "allow",
    "allowFullscreen": True,
    "showSwfDownload": False,
    "warnOnUnsupportedContent": False,
    "splashScreen": False,
    "contextMenu": "on",
    "base": None,
    "publicPath": None,
    "deviceFontRenderer": "canvas",
    "backgroundExecutionMode": "none",
    "logLevel": "warn",
}

html = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>孤胆枪手 中文版 GunMaster Onslaught 2.0 — 离线可玩</title>
<style>
  html,body{margin:0;height:100%;background:#0a0c10;overflow:hidden;
    font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif;color:#cfe0f5}
  #wrap{height:100%;display:flex;align-items:center;justify-content:center;flex-direction:column;
    background:radial-gradient(circle at 50% 30%,#1a222c,#05070a 75%)}
  #stage{position:relative;box-shadow:0 0 60px rgba(0,0,0,.9);border-radius:6px;overflow:hidden;
    background:#000;width:min(92vw,calc(92vh*728/400));height:min(calc(92vw*400/728),92vh)}
  #stage ruffle-player, #stage ruffle-object{width:100%;height:100%;display:block}
  #hint{margin-top:12px;font-size:12.5px;color:#6d7f93;letter-spacing:.3px;text-align:center;
    line-height:2;max-width:96vw}
  #hint b{color:#9cc3ff;font-weight:500}
  #hint .k{display:inline-block;padding:0 6px;margin:0 2px;border:1px solid #33455a;border-radius:4px;
    background:#141c26;color:#9cc3ff;font-size:11.5px;line-height:1.6}
  #veil{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
    background:#0b0e13;color:#8fa6bd;font-size:15px;letter-spacing:1px;z-index:5;
    transition:opacity .4s}
  #veil.gone{opacity:0;pointer-events:none}
  #veil .b{display:flex;align-items:center;gap:10px}
  .spin{width:15px;height:15px;border:2px solid #2c3a4c;border-top-color:#6fa8ff;border-radius:50%;
    animation:sp .8s linear infinite}
  @keyframes sp{to{transform:rotate(360deg)}}
</style>
<script>
/* 尽早 hook AudioContext，记录所有上下文，用于后台挂起 / 退出时关闭 */
(function(){
  try{
    window.__actxs = [];
    var ACs = [window.AudioContext, window.webkitAudioContext].filter(Boolean);
    function wrap(AC){
      if (!AC || AC.__wbWrapped) return AC;
      var W = function(){
        var ctx = new AC(...arguments);
        try { if (/^(running|suspended)$/.test(ctx.state)) window.__actxs.push(ctx); } catch(e){}
        return ctx;
      };
      W.prototype = AC.prototype;
      try { Object.setPrototypeOf(W, AC); } catch(e){}
      W.__wbWrapped = true;
      return W;
    }
    if (window.AudioContext) window.AudioContext = wrap(window.AudioContext);
    if (window.webkitAudioContext) window.webkitAudioContext = wrap(window.webkitAudioContext);
  }catch(e){}
})();
</script>
</head>
<body>
<div id="wrap">
  <div id="stage">
    <div id="veil"><div class="b"><span class="spin"></span><span>正在加载中文版…</span></div></div>
  </div>
  <div id="hint">孤胆枪手 中文版 · <b>GunMaster Onslaught 2.0</b> 汉化修复版 · 首次点击画面启用声音 · 切到后台自动静音、关闭页面即停止音乐<br>
  <span class="k">A / D</span> 移动　<span class="k">空格</span> 跳跃（二段跳）　<span class="k">W / S</span> 爬梯　<span class="k">鼠标左键</span> 瞄准+开火　<span class="k">数字键</span> 换武器　<span class="k">C</span> 下蹲　<span class="k">E</span> 手雷　<span class="k">R</span> 地雷　<span class="k">P</span> 暂停</div>
</div>

<script>/*__RUFFLE_JS__*/</script>

<script>
(function(){
  'use strict';
  var WASM_B64 = "__WASM_B64__";
  var SWF_B64  = "__SWF_B64__";
  var WASM_NAMES = ['ruffle_web_bg.QDRSAAAZ.wasm', 'ruffle_web-wasm_mvp_bg.UMWKJ7EM.wasm', 'ruffle_web_bg.wasm'];
  function b64ToBytes(b64){ var bin=atob(b64), n=bin.length, out=new Uint8Array(n); for(var i=0;i<n;i++) out[i]=bin.charCodeAt(i); return out; }

  // ---------- 拦截 fetch，file:// 下也能拿到 wasm / swf ----------
  var wasmBytes=null, swfBytes=null;
  var origFetch = window.fetch ? window.fetch.bind(window) : null;
  function urlOf(input){
    if (typeof input === 'string') return input;
    if (input && typeof input.href === 'string') return input.href;
    if (input && typeof input.url === 'string') return input.url;
    try { return String(input); } catch(e){ return ''; }
  }
  window.fetch = function(input, init){
    var url = urlOf(input);
    var base = url.split('?')[0].split('#')[0].split('/').pop();
    if (WASM_NAMES.indexOf(base) >= 0) {
      if (!wasmBytes) wasmBytes = b64ToBytes(WASM_B64);
      return Promise.resolve(new Response(wasmBytes.slice(), {status:200, headers:{'Content-Type':'application/wasm'}}));
    }
    if (base === 'gmo2.swf' || /\.swf(\?|#|$)/i.test(url)) {
      if (!swfBytes) swfBytes = b64ToBytes(SWF_B64);
      var r = new Response(swfBytes.slice(), {status:200, headers:{'Content-Type':'application/x-shockwave-flash'}});
      try { Object.defineProperty(r, 'url', {value:'http://www.lostvectors.com/gunmaster/gmo2.swf'}); } catch(e){}
      return Promise.resolve(r);
    }
    if (origFetch) return origFetch(input, init);
    return Promise.reject(new Error('fetch unavailable: ' + url));
  };

  // ---------- 音频生命周期（Bug2 页面层修复） ----------
  function allCtxs(){ return (window.__actxs || []).filter(function(c){ return c && c.state !== 'closed'; }); }
  function suspendAudio(){
    allCtxs().forEach(function(c){ try { if (c.state === 'running') c.suspend(); } catch(e){} });
  }
  function resumeAudio(){
    allCtxs().forEach(function(c){ try { if (c.state === 'suspended') c.resume(); } catch(e){} });
  }
  function closeAudio(){
    allCtxs().forEach(function(c){ try { c.close(); } catch(e){} });
    window.__actxs = [];
  }

  var playerRef = null, wasPlaying = false;

  function isPlayingNow(){
    try {
      var p = playerRef;
      if (!p) return false;
      var v = p.isPlaying;
      return typeof v === 'function' ? !!v.call(p) : !!v;
    } catch(e){ return false; }
  }

  function setupAudioGuards(){
    // 切到后台：Ruffle 自身（backgroundExecutionMode=none）会暂停动画；这里再挂起音频上下文，彻底静音
    document.addEventListener('visibilitychange', function(){
      try {
        if (document.hidden) {
          wasPlaying = isPlayingNow();
          suspendAudio();
        } else {
          resumeAudio();
          if (wasPlaying && playerRef) { try { playerRef.play(); } catch(e){} }
        }
      } catch(e){}
    });
    // 关闭 / 刷新 / 跳转：销毁 Ruffle 实例并关闭音频上下文，避免后台残留声音
    function teardown(){
      var p = playerRef; playerRef = null;
      try {
        if (p) {
          if (typeof p.destroy === 'function') p.destroy();
          else if (p.parentNode) p.parentNode.removeChild(p);
        }
      } catch(e){}
      closeAudio();
    }
    window.addEventListener('pagehide', teardown);
    window.addEventListener('beforeunload', teardown);
    window.addEventListener('pageshow', function(e){ if (e.persisted) { try { location.reload(); } catch(_){} } });
  }

  // ---------- 启动 ----------
  function boot(){
    var RufflePlayer = window.RufflePlayer = window.RufflePlayer || {};
    RufflePlayer.config = __CFG__;

    var ruffle = RufflePlayer.newest();
    var player = ruffle.createPlayer();
    player.style.width = '100%';
    player.style.height = '100%';
    document.getElementById('stage').appendChild(player);
    playerRef = window.__player = player;
    setupAudioGuards();

    player.load({ url:'http://www.lostvectors.com/gunmaster/gmo2.swf', autoplay:'on', unmuteOverlay:'hidden' })
      .then(function(){
        var v = document.getElementById('veil');
        if (v) {
          v.classList.add('gone');
          setTimeout(function(){ if (v.parentNode) v.parentNode.removeChild(v); }, 500);
        }
      })
      .catch(function(err){
        var v = document.getElementById('veil');
        if (v) v.innerHTML = '<div style="max-width:560px;text-align:center;line-height:1.8">' +
          '<div style="color:#ff8a7a;font-size:17px;margin-bottom:8px">启动失败</div>' +
          '<div style="color:#8fa6bd;font-size:13px">' + String(err && err.message || err) + '</div></div>';
        console.error(err);
      });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function(){ setTimeout(boot, 30); });
  else setTimeout(boot, 30);
})();
</script>
</body>
</html>
'''
html = html.replace('/*__RUFFLE_JS__*/', ruffle_js)
html = html.replace('__WASM_B64__', wasm_b64).replace('__SWF_B64__', swf_b64)
html = html.replace('__CFG__', json.dumps(cfg))
os.makedirs(os.path.dirname(out_path), exist_ok=True)
open(out_path, 'w', encoding='utf-8').write(html)
print('written', out_path, os.path.getsize(out_path))
