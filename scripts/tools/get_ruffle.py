# -*- coding: utf-8 -*-
"""下载 Ruffle 0.8.0 网页播放器（ruffle.js + wasm）到 vendor/ruffle/。

Ruffle 是 MIT / Apache-2.0 双许可的开源 Flash 模拟器（https://ruffle.rs）。
本仓库不随附 Ruffle 的二进制文件，只保留其许可文本（third_party/ruffle/），
请运行本脚本从 npm 官方源拉取 @ruffle-rs/ruffle@0.8.0：

    python scripts/tools/get_ruffle.py

可加 --registry https://registry.npmmirror.com 走国内镜像。
"""
import io, os, sys, tarfile, urllib.request

VER = '0.8.0'
PKG = '@ruffle-rs/ruffle'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
VENDOR = os.path.join(REPO_ROOT, 'vendor', 'ruffle')
WANT = [
    'ruffle.js',
    'ruffle_web_bg.QDRSAAAZ.wasm',
    'ruffle_web-wasm_mvp_bg.UMWKJ7EM.wasm',
    'LICENSE_MIT',
    'LICENSE_APACHE',
]

def main():
    reg = 'https://registry.npmjs.org'
    argv = sys.argv[1:]
    if '--registry' in argv:
        i = argv.index('--registry')
        if i + 1 < len(argv):
            reg = argv[i + 1].rstrip('/')
    url = '%s/%s/-/ruffle-%s.tgz' % (reg, PKG.replace('/', '%2F'), VER)
    print('下载', url)
    req = urllib.request.Request(url, headers={'User-Agent': 'gunmaster-onslaught-2-cn/1.0'})
    data = urllib.request.urlopen(req, timeout=180).read()
    print('  已获取 %d 字节' % len(data))
    os.makedirs(VENDOR, exist_ok=True)
    tf = tarfile.open(fileobj=io.BytesIO(data), mode='r:gz')
    got = []
    for m in tf.getmembers():
        base = os.path.basename(m.name)
        if m.isfile() and base in WANT:
            f = tf.extractfile(m)
            out = os.path.join(VENDOR, base)
            with open(out, 'wb') as w:
                w.write(f.read())
            got.append((base, os.path.getsize(out)))
    for b, n in got:
        print('  %-45s %d' % (b, n))
    missing = [w for w in WANT if w not in [g[0] for g in got]]
    if missing:
        print('缺文件:', missing)
        sys.exit(1)
    print('完成 ->', VENDOR)

if __name__ == '__main__':
    main()
