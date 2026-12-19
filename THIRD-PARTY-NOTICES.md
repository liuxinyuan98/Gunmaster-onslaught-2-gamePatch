# 第三方许可与声明 / Third-Party Notices

本仓库**不包含**任何第三方二进制或游戏素材；运行时需要的 Ruffle 播放器由用户通过
`scripts/tools/get_ruffle.py` 自行下载。为满足 Ruffle 许可的署名与声明保留义务，
其在 `third_party/ruffle/` 下保存了许可原文。

## 1. Ruffle（Flash 模拟器）

- 项目主页：https://ruffle.rs
- 源码仓库：https://github.com/ruffle-rs/ruffle
- 使用的版本：**0.8.0**（npm 包 `@ruffle-rs/ruffle@0.8.0`）
- 许可：**MIT License 或 Apache License 2.0，二者任选其一**（`(MIT OR Apache-2.0)`）
- 版权声明：`Copyright (c) 2018 Ruffle LLC <ruffle@ruffle.rs> and Ruffle contributors`

许可原文见本目录下：

- `third_party/ruffle/LICENSE_MIT`
- `third_party/ruffle/LICENSE_APACHE`

本仓库对 Ruffle 的用法：`scripts/build_cn_html.py` 把 `ruffle.js`、
`ruffle_web_bg.QDRSAAAZ.wasm`（或 mvp 版本）以 base64 内嵌进单文件 HTML。
这属于对 Ruffle 的使用与分发，未修改其源码；Ruffle 的版权与许可声明不因内嵌而改变。
若你把生成后的 HTML 再分发，请同时保留本文件与 `third_party/ruffle/` 下的许可原文
（生成器已在 `LICENSE` / README 中给出说明；如担心遗漏，可在 HTML 内留下注释链接）。

获取方式（二选一）：

```bash
# 本仓库自带脚本（走 npm 官方源，可加 --registry 走镜像）
python scripts/tools/get_ruffle.py
# 或手动
npm install @ruffle-rs/ruffle@0.8.0
# 然后把 ruffle.js、ruffle_web_bg.QDRSAAAZ.wasm、ruffle_web-wasm_mvp_bg.UMWKJ7EM.wasm 放进 vendor/ruffle/
```

## 2. 《孤胆枪手》/ GunMaster Onslaught 2.0（游戏本体，未随仓库分发）

- 作者：Jason Reinsvold / Lost Vectors（https://www.lostvectors.com）
- 首发：2006-03-27，Newgrounds（https://www.newgrounds.com）
- 音乐：Marcus Tyr（https://www.marcustyr.com）
- 版权归属：**原作者保留全部权利**。本项目未获得原作者授权，也不分发游戏本体。
  汉化后的 SWF（`dist/gmo2_zh.swf`）属于对原版的改编作品，仅在本地构建、本地游玩；
  如要公开分发该 SWF 或其内嵌 HTML，需要另行取得原作者许可。

本仓库仅包含：自行编写的 SWF 二进制分析与重写脚本、中文翻译文本、
以及为排版测量得到的字体度量数据。

## 3. Python 运行时依赖

- 构建脚本（`build_cn.py` / `build_zh.py` / `build_cn_html.py` 及其模块）：
  **仅使用 Python 标准库**（`struct`、`zlib`、`json`、`base64` 等），无第三方依赖。
- 可选工具 `scripts/tools/meas4.py`、`meas5.py`（重新生成字体度量时才需要）：
  - `websocket-client`（经 CDP 驱动无头 Edge，调用 canvas `measureText`）
  - `cdplib.py` 默认指向 Windows 版 Edge 的安装路径，可用环境变量 `EDGE` 覆盖
  这些依赖只在开发阶段用于生成 `data/_metrics.json` 与 `data/_cnw.json`；
  两个 JSON 已随仓库提交，常规构建无需运行它们。

## 4. 致谢

感谢 **Jason Reinsvold（Lost Vectors）** 在 2006 年做出这样一款把雪地、双塔、
伞兵、战机与坦克塞进一屏的经典 Flash 小游戏，也感谢 **Marcus Tyr** 的配乐。
感谢 **Ruffle 项目**让这些老 Flash 游戏在 Flash 被淘汰之后还能在浏览器里继续运行。
