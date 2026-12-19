# 《孤胆枪手》中文修复版 · 构建脚本与汉化数据

> **GunMaster Onslaught 2.0**（Jason Reinsvold / Lost Vectors，2006）的粉丝自制汉化 + Bug 修复脚本集合。
>
> 你眼前这个仓库里**没有游戏本体**，只有把「原版 SWF」变成「中文修复版 HTML」的代码、翻译文本和字体度量数据。
> 游戏本体请自行获取。本项目**非官方**，与原作者、Ruffle 项目均无关联。

---

## 起源：一条十五年前的回忆

这一切都始于一句提问。

> **大肥鱼，帮我找找以前在4399玩过的射击类小游戏，后面很久都找不到了。**
> 游戏是一个固定场景的2D画面，画面是雪地场景，左右有两个高哨台，地面有起伏，主角是一个小人，主角可以左右移动、跳跃，武器有：无线子弹的步枪、冲锋枪，有限子弹的榴弹、火箭筒等重武器，前5-6轮是敌军步兵从左右进攻，并且后面高台上或地面会空降敌军狙击手和榴弹兵，6-10关有敌机轰炸，10关后会左右会出现敌军坦克。大概的画面简图我用ppt画出截图了。请帮我查找该游戏。

—— 这是用户（一位 2010 年前在 4399 上玩过它的玩家）的第一段提示词，原文照录。

凭这段描述，游戏被找到了。下面是整个过程的完整记录——尤其是那几个**决定性的突破**。

### 第一轮：把记忆画出来（却找错了方向）

用户先用 PPT 画了画面简图：雪地、左右两座高哨台、起伏的地面、一个小人。搜索从此开始：

- 关键词检索、4399 站内搜索、Flash 游戏站（kbhgames、FlashLegacy 等）交叉比对；
- 找到一堆「雪地 + 射击」的候选：雪地大混战、雪地狙击手、雪域坦克、雪地争夺战、Storm Ops、Ragdoll Parashooter、Incoming/Bunker/Palisade Guardian……

用户看了候选后，给出了更精确的修正——**第二段提示词原文**：

> **火柴人画风，但是细节好一点，受伤后会在地面上留下红色痕迹。高台上是狙击手是不会动的。重武器只需切换就能用。候选的游戏请把画面截张图给我确认**

于是方向被带到了「火柴人守城」系列：最后的火柴人、火柴要塞3、火柴人单兵守城、Artillery Tower、小人防守战2、抵御火柴人入侵……每一款都做了截图对照页，逐条核对「雪地 / 双塔 / 空降 / 换武器 / 血迹」。

**全部被否定了。** 用户给出了整场寻找中**最关键的一段话**——第三段提示词原文：

> **都不是。人物也不是火柴人画风，应该更接近于像素风。哨塔是矩形的简笔画式的框架结构。玩家只是在地面活动，当时玩的时候没有找到安全爬上哨塔的方式，哨塔的高度太高了，跳跃太矮根本够不到，以前想上去我摸索出的唯一的方法就是以合适的角度，在自己脚下来一榴弹，但这样基本就残血了。游戏操作上是键盘控制移动跳跃，鼠标控制射击。雪地背景是人物脚下的地面是白色的条条，地基的颜色是黑色的。背景里应该没有其它树木，远山之类的已经没有印象了。当时玩这个游戏是2010年前。**

这一轮纠正，既是排除法（全部火柴人候选出局），也交出了三枚**只有真正玩过的人才能说出来的指纹**：

1. **塔是矩形格子框架**（不是石柱、不是木屋），**塔底是黑色方块地基**，**脚下是白色的雪地条条**；
2. **只能靠榴弹跳上塔**——「在自己脚下来一榴弹，靠爆炸把自己崩上去，上去基本残血」；
3. **键盘移动跳跃 + 鼠标瞄准射击**，2010 年前。

### 重大突破一：把 4399 翻个底朝天

「靠关键词搜不到」这件事本身成了一个线索。于是换了个思路：不猜名字，把题库整个拉下来自己筛。

- 摸到 4399 的站内搜索真实接口 `https://so2.4399.com/search/search.php?k=<GBK>&p=<页>&view=pic`（此前直接访问 `www.4399.com/search.php` 全是 404）；
- 顺着射击分类列表（`www.4399.com/flash_fl/more_4_<页>.htm`，共 22 页）解析出**全站 12,069 个游戏的编号 + 名称**；
- 按关键词「雪地 / 哨塔 / 空降 / 狙击 / 坦克」批量抓缩略图，拼成 **296 张联系表**（六列一张）逐张目视排查；
- 再抓了 **430 张封面**，并批量抓取 **7,909 个详情页**的「操作说明 / 游戏目标」文本；
- 用机器条件筛「**鼠标瞄准 + 有跳跃 + 2010 年前发布**」，两次收敛：先缩到很小一批，再筛出 **102 条**逐条复核。

结果：**这 102 条里没有第二个候选能同时满足所有特征**。更说明问题的是——用「双塔 / 雪地 / 空降 / 坦克」在 4399 站内搜，根本搜不到它。它 2006 年就挂在外网，4399 当年只是转载，而且中文名撞了车。

### 重大突破二：百度知道上一句几乎逐字相同的描述

把用户的原话直接丢给搜索，找到了一条**别人问同一个游戏**的帖子：

> 百度知道上的提问，描述和用户的话几乎一字不差，回答给出的名字是 **《雪地枪战2》**。

顺着《雪地枪战2》查百度百科，词条指向英文原名——**Gunmaster Onslaught 2**，作者 **Jason Reinsvold / Lost Vectors**，2006 年发布。

### 重大突破三：一句官方提示，正中了「榴弹上塔」的指纹

锁定系列后，对照官方说明时看到了这样一句话：

> ***"Don't shoot at your own feet."***

**别对着自己脚下开火。** ——因为爆炸会把自己的角色炸飞。

这正是用户记忆里的「在脚下来一发榴弹把自己崩上塔」。游戏设计本身就把这种玩法当成了常规操作，官方甚至专门写了警告。至此，**身份确认**。

### 逐项对上：记忆 vs. 实机

| 用户回忆里的细节 | GunMaster Onslaught 2.0 实机 |
|---|---|
| 固定场景 2D 雪地，左右两座高哨台 | 单屏雪地，左右两座**矩形格子铁架**哨塔，顶部一块黑色平台 |
| 地面起伏，白色条条，黑色地基 | 雪地纯白、塔底黑色方块地基，背景只有灰色雪山，**没有树** |
| 小人，像像素风、不像火柴人 | 粗线条极简矢量造型，低精度画风 |
| 左右移动、跳跃；鼠标射击；重武器切换即用 | 键盘 A/D 移动、空格二段跳、鼠标左键瞄准开火，数字键 1–5 换武器 |
| 高台空降狙击手、站着不动 | **伞兵直接降落在两座塔顶**，站着的那位就是狙击手 |
| 步兵 → 敌机 → 坦克 | 步兵 → 直升机 → A-10 → 轰炸机 → 最后两侧开进坦克 |
| 受伤地面留下红色痕迹 | 雪地上大片红色血迹，尸体会坠落 |
| 塔太高跳不上去，只能榴弹炸自己上去、上去基本残血 | 只能爬梯（W/S）；**"Don't shoot at your own feet."** |

### 为什么十几年都搜不到它

**中文译名太乱了。** 一个名字下面挂着好几个不相干的游戏：

- 4399 上的「孤单枪手」（编号 33003）与「孤单枪手无敌版」（45751）其实是**别的游戏**（狙击打靶 / 斜 45 度打怪）；
- 「孤胆枪手」这名字在国内更多指另一款斜 45 度动作射击；
- 「GunMaster枪魂」（4399 编号 1670）也是另一款第一人称打飞碟的游戏；
- 而这个系列本身有四部（Onslaught 1.0 / 2.0 / Urban Warfare 城市战 / Jungle Madness 丛林战），互不相同——**1.0 没有伞兵到坦克这一整套递进，所以是 2.0**。

一个名字对应四款游戏、四款游戏对应好几个译名，再叠加 Flash 的退役，它就这样从搜索引擎里消失了十年。

---

## 找回它的那一刻

确认之后，用户只回了一句话：

> **你太强了，是这个。但是现在edge浏览器没有flash插件应该玩不了。能否帮我复刻一个html文件版的游戏，让我在edge浏览器上也能玩。**

「你太强了，是这个。」—— 一个隔了十几年、只凭文字描述和一张 PPT 简图被重新认出来的童年游戏。那种失而复得的喜悦，是这个项目唯一的起点与全部的动力。

然后才有了后面的一切：先用 Canvas 手写复刻了一版，用户说「复刻的精度不行，背景、地形、人物、音乐需要完美复刻」；于是改为**原版 SWF + Ruffle 内嵌单文件**，100% 原版运行；再后来用户提出了两个真实遇到的 Bug 和「出一个中文版」——

> 1、角色完蛋后会进入pause，然后按p都没反应，无法正常开启下把游戏，只能刷新网页。
> 2、角色完蛋后，不知道怎么鼠标是点到哪里了，后面出现了至少3个不同音轨的bgm，非常混乱，正常关闭edge都还有bgm在后台运行，我打开任务管理器，在后台进程里把Microsoft Edge的两个后台进程结束后，bgm才停下来。

于是有了这个仓库：**一百多行逆向补丁、几十条汉化字符串、两个 Bug 的根因修复，全都压缩在几个纯 Python 标准库脚本里。**

---

## 向原作者致敬

- **Jason Reinsvold（Lost Vectors）** —— 2006 年 3 月 27 日，你把雪地、双塔、伞兵、战机与坦克塞进了同一块 728×400 的屏幕里，还顺手埋了一个「对着自己脚下开火就能飞上塔」的隐藏玩法。谢谢你的作品陪一个孩子度过了许多个下午。
- **Marcus Tyr**（www.marcustyr.com）—— 谢谢那段让人十几年后还记得的循环 BGM。
- **Ruffle 项目** —— 谢谢你们让 Flash 退役之后，这些老游戏还能在浏览器里继续呼吸。

**版权声明：** 《孤胆枪手》/ GunMaster Onslaught 2.0 的全部著作权（游戏代码、美术、音效、音乐）归原作者及音乐作者所有。本仓库**不是**官方项目，**不含**游戏本体，**未获**原作者授权或背书；本仓库中的补丁与翻译仅为个人学习、汉化与本地游玩之用。如权利人认为本仓库内容不妥，请通过 Issue 联系，将立即删除。

---

## 这个仓库是什么 / 不是什么

**是：**

- 一套针对原版 `gmo2.swf`（Flash 6 / CWS，471,713 字节）的**二进制补丁脚本**：
  - `build_zh.py` —— 只修两个 Bug（Bug1 重开、Bug2 换曲叠播）的最小补丁；
  - `build_cn.py` —— 全量中文化（38 处 DefineText → DefineEditText + 字节码字符串改写）+ 两个 Bug 修复；
  - `build_cn_html.py` —— 把 Ruffle 0.8.0 的 `ruffle.js` + wasm + 中文版 SWF base64 内嵌成**单文件离线 HTML**，并加入页面层的音频生命周期修复；
- 一套不依赖第三方库的 **SWF / AVM1 小工具**（`swflib`、`strrewrite`、`po2`、`btn2`、`mk_edittext` 等）；
- 中文化所需的**翻译数据与字体度量**（`data/*.json`）。

**不是：**

- ❌ 不是游戏本体（仓库里**没有任何** `.swf`、内嵌 HTML 或截图）；
- ❌ 不是官方版本，也未获授权；
- ❌ 不是「一键汉化任意 SWF」的通用工具——所有补丁都针对 `gmo2.swf` 这一个文件的确切字节偏移，换一个 SWF 会直接断言失败。

---

## 目录结构

```
gunmaster-onslaught-2-cn/
├── README.md                  ← 你正在读的这份
├── LICENSE                    ← MIT（仅覆盖自写代码与数据，不含游戏本体）
├── THIRD-PARTY-NOTICES.md     ← Ruffle (MIT/Apache-2.0) 与原作者署名
├── .gitignore
├── scripts/
│   ├── build_cn.py            ← 入口①：原版 SWF → 中文修复版 SWF（+ Bug1/Bug2 修复）
│   ├── build_cn_html.py       ← 入口②：SWF → 单文件离线 HTML（内嵌 Ruffle）
│   ├── build_zh.py            ← 最小补丁：只修 Bug1/Bug2，不含汉化（被 build_cn 复用）
│   ├── swflib.py              ← SWF 读写（CWS 解压 / tag 解析 / EditText 读写）
│   ├── strrewrite.py          ← AVM1 字节码遍历与重写（Push / ConstantPool / DefineFunction / With）
│   ├── mk_edittext.py         ← 构造 DefineEditText
│   ├── swftext5.py            ← DefineText 精确解析（按 Ruffle 的 bit 语义）
│   ├── po2.py  btn2.py  mx.py ← PlaceObject2 / Button2 / 矩阵 的二进制解析
│   ├── sprparse.py            ← Sprite 子 tag 遍历工具
│   ├── avm1b.py               ← AVM1 反汇编（排查用，构建不依赖）
│   └── tools/
│       ├── get_ruffle.py      ← 下载 Ruffle 0.8.0（ruffle.js + wasm）到 vendor/ruffle/
│       ├── meas4.py           ← （可选）重新测量字体上/下伸部
│       ├── meas5.py           ← （可选）重新测量每条译文的中文渲染宽度
│       └── cdplib.py          ← 无头 Edge 的 CDP 小工具（仅 meas 用）
├── data/
│   ├── inv_text2.json         ← 38 处待汉化 DefineText 的字号、颜色、矩阵锚点
│   ├── inv_et.json            ← 原有动态 EditText 清单
│   ├── _metrics.json          ← 5 个字体在 64px 下的 ascent/descent
│   └── _cnw.json              ← 每条中文译文的宽度上界（twips）
├── third_party/
│   └── ruffle/                ← LICENSE_MIT / LICENSE_APACHE 原文
├── vendor/                    ← （git 忽略）放 Ruffle 二进制，由 get_ruffle.py 生成
└── dist/                      ← （git 忽略）构建产物：gmo2_zh.swf、孤胆枪手-中文版.html
```

---

## 构建与使用

**环境要求：** Python 3.8+（只用标准库，`pip install` 都不需要）；Windows / Linux / macOS 均可。
**你需要自己准备：** 原版 `gmo2.swf`（471,713 字节，文件头 `CWS`）。从 Newgrounds / Flash 博物馆 / 你信得过的存档站获取，放在仓库根目录改名为 `gmo2.swf` 即可（或设环境变量 `GMO2_SWF=<路径>`、或在命令行传第二个参数）。

```bash
# 0) 下载 Ruffle 0.8.0（约 30MB，可加 --registry https://registry.npmmirror.com 走镜像）
python scripts/tools/get_ruffle.py

# 1) 生成中文修复版 SWF  -> dist/gmo2_zh.swf
python scripts/build_cn.py

# 2) 生成单文件离线 HTML  -> dist/孤胆枪手-中文版.html（约 20.8 MB，双击即玩）
python scripts/build_cn_html.py
```

三步跑完，得到的就是那个**双击就能在 Edge / Chrome 里离线玩的中文版**。
`build_cn.py` 与 `build_cn_html.py` 都支持显式传参（`python scripts/build_cn.py out.swf src.swf`、
`python scripts/build_cn_html.py dist/gmo2_zh.swf out.html --ruffle-dir DIR --wasm FILE`）。

> 想只修 Bug、不要汉化？`python scripts/build_zh.py dist/gmo2_fix.swf` 即可。

**可复现性：** 用同一份原版 `gmo2.swf`（md5 `a832f7402f0d7ef3cfafc9e057fd2ea7`）与 Ruffle 0.8.0，
本仓库脚本的产物是逐字节确定的：`gmo2_zh.swf` 为 469,997 字节（md5 `30d710754cd9843ad7889bbf80bf14d9`），
生成的 HTML 为 20,839,963 字节。不是这个数，多半是你的 `gmo2.swf` 不是原版。

---

## 汉化与修复了什么

### 中文化

- **静态文本**：38 处 `DefineText`（tag 11）在原 tag 位置替换为同 cid 的 `DefineEditText`（tag 37），用**设备字体**渲染中文（Ruffle 配置 `deviceFontRenderer: "canvas"`）；每个文本框的包围盒由 `data/_cnw.json` 的逐字宽度上界 + 字体 ascent/descent 计算得出，避免中文被裁切。
- **动态文本**：原有 38 个 `DefineEditText` 保留，其中初值为英文的（`Continue`→「继续」、`On`→「开」、`Off`→「关」、`progressive`→「循序」）改写初值。
- **字节码字符串**：主脚本（tag 872）的 ConstantPool、帮助面板 7 个主题的按钮字面量、操作说明 / 暂停按钮的 pool、选项面板 Sprite 的 PlaceObject2 clipactions 字面量（音效开关、音乐开关、模式说明）全部改写；`progressive`/`all` 三个位置（主 pool、步进器 pool、EditText 初值）统一译为「循序」/「全部」，保证逻辑一致。
- **页面**：中文标题、中文加载遮罩、底部中文操作提示（A/D 移动、空格二段跳、W/S 爬梯、鼠标左键瞄准开火、数字键换武器、C 下蹲、E 手雷、R 地雷、P 暂停）。

### Bug 1：角色死亡后无法重开，只能刷新

**根因（读字节码读出来的）：** 死亡界面的「重新开始」按钮（tag 634）里，先调 `_root.closeGameOver()`，再调 `_root.restartGame()`。
`closeGameOver()` 会把承载该按钮的 `game_over_screen` 整个 `unloadMovie()` 掉；在 Ruffle 里，方法调用完成后会检查 base clip 是否仍存在，**不存在就中止后续动作**——于是 `restartGame()` 永远执行不到，游戏卡死在死亡界面。按 P 也没用：`P` 键的逻辑是 `if(!_root.game_ended) paused=!paused`，死亡后 `game_ended=true`，按键被直接跳过（这是原版设计，不是 bug）。
**修复：** 把按钮动作里两条 10 字节调用序列**交换顺序**——先 `restartGame()`（内部会重置 `game_ended=false`、`paused=false`、hp=100、level=1），再 `closeGameOver()`。2×8 字节对调，不增删任何指令。

### Bug 2：死亡后多轨 BGM 叠播，关掉 Edge 后台还有声音

**根因有两层：**
1. **SWF 层**：`playMusic` 函数在 `g_song` 上 `attachSound("music.mp3")` 并 `start(2,0)`，但重播前**没有先停掉上一遍**。曲长 86.26 秒，而重播阈值写的是 80000ms——于是每次到点就再叠一层，死亡重来后更是指数级叠加。
2. **页面层**：Ruffle 默认在页面不可见时继续后台执行；关闭标签页时，内嵌播放器的 AudioContext 也不保证被释放，于是 BGM 会在后台进程里继续响。

**修复（两层一起治）：**
- **SWF 层**（`patch_playmusic`）：在 `playMusic` 代码偏移 70 处插入 `g_song.stop("music.mp3")`（16 字节），把两处 `If` 跳转目标 124→146 重算，把重播阈值 80000→90000（略大于曲长），并同步修正 `DefineFunction` 的 codeSize。
- **页面层**（`build_cn_html.py`）：
  - Ruffle 配置 `backgroundExecutionMode: "none"`；
  - 在 `<head>` 最早处 hook `AudioContext`，把创建的上下文记进 `window.__actxs`；
  - `visibilitychange`：切到后台 → 记录 `isPlaying()` → `suspendAudio()`；切回前台 → `resumeAudio()` 并在原来在播时 `play()`；
  - `pagehide` / `beforeunload` → 把 `ruffle-player` 元素从 DOM 移除（触发 Ruffle 的 `disconnectedCallback → destroy`，日志会打出 `Ruffle instance destroyed.`）→ `closeAudio()` 关掉所有上下文。
- **验证方式**：用无头 Edge + CDP 发真实鼠标事件走完整流程，统计「并发活动的 `AudioBufferSourceNode` 数量」（Ruffle 的 MP3 是按 ~0.09s 的小块流式 `start` 的，所以要看并发数而不是长音源）——全流程稳定为 2、峰值 3（瞬态）、`stop()` 调用 0 次，死亡/乱点/连续重开都不增长；真实切换标签页时 `AudioContext.state` 在 `suspended`↔`running` 间切换；`pagehide` 后出现销毁日志、上下文全部 `closed`。

---

## 许可

- **本仓库自写的脚本、翻译文本与数据**：**MIT License**，见 [`LICENSE`](LICENSE)。选 MIT 的理由很简单——这是最宽松、最常见、最不给人添麻烦的条款：任何人可以拿去读、改、再发布，只要保留版权声明；而它**不覆盖**游戏本体（本来也不在仓库里）。
- **Ruffle**：MIT 或 Apache-2.0 双许可，由 Ruffle LLC 及贡献者发布。许可原文见 `third_party/ruffle/`，说明见 [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md)。仓库不随附 Ruffle 二进制，由 `scripts/tools/get_ruffle.py` 按需下载。
- **游戏本体及其汉化衍生物**：著作权归原作者 Jason Reinsvold（Lost Vectors）与音乐作者 Marcus Tyr 所有。`dist/gmo2_zh.swf` 和 `dist/孤胆枪手-中文版.html` 是对原版的改编，**仅限本地构建、本地游玩**；不要把这两个产物或任何原版素材上传到公开仓库 / 网盘 / 游戏站。

---

## 写在最后

一个名字被四个译名搅乱、又随着 Flash 一起沉没的 2006 年小游戏，在十几年后被一段文字描述重新捞了上来。

如果你也有一款找了很久的老游戏，别放弃描述它——**细节越具体越好，尤其是那些只有玩过的人才知道的「怪事」**，比如对着自己脚下来一发榴弹。

*本仓库为粉丝自制，非官方，与 Jason Reinsvold、Lost Vectors、Ruffle 项目均无关联。如有侵权，请联系删除。*
