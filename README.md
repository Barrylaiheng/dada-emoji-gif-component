# DaDa 表情 GIF 组件

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](idf_component.yml)

**21 个橙色 DaDa 机器人动态表情，小智 AI 标准命名，拿来即用。**

一套原创的 `240×240` 动态 GIF，全部由 Python 程序化绘制生成，**无任何外部图片素材**。文件名严格对齐小智 AI（xiaozhi-esp32）`EmojiCollection` 的 21 个标准情绪名，与同类组件同序，换设备零适配。下方 21 张均为实际资源文件，在 GitHub 上会动。

## 表情

<table>
  <tr>
    <td align="center"><img src="gifs/neutral.gif" width="96" alt="neutral"><br><code>neutral</code><br><sub>0 · 中性</sub></td>
    <td align="center"><img src="gifs/happy.gif" width="96" alt="happy"><br><code>happy</code><br><sub>1 · 开心</sub></td>
    <td align="center"><img src="gifs/laughing.gif" width="96" alt="laughing"><br><code>laughing</code><br><sub>2 · 大笑</sub></td>
    <td align="center"><img src="gifs/funny.gif" width="96" alt="funny"><br><code>funny</code><br><sub>3 · 俏皮</sub></td>
    <td align="center"><img src="gifs/sad.gif" width="96" alt="sad"><br><code>sad</code><br><sub>4 · 难过</sub></td>
    <td align="center"><img src="gifs/angry.gif" width="96" alt="angry"><br><code>angry</code><br><sub>5 · 生气</sub></td>
    <td align="center"><img src="gifs/crying.gif" width="96" alt="crying"><br><code>crying</code><br><sub>6 · 哭泣</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="gifs/loving.gif" width="96" alt="loving"><br><code>loving</code><br><sub>7 · 喜爱</sub></td>
    <td align="center"><img src="gifs/embarrassed.gif" width="96" alt="embarrassed"><br><code>embarrassed</code><br><sub>8 · 害羞</sub></td>
    <td align="center"><img src="gifs/surprised.gif" width="96" alt="surprised"><br><code>surprised</code><br><sub>9 · 惊讶</sub></td>
    <td align="center"><img src="gifs/shocked.gif" width="96" alt="shocked"><br><code>shocked</code><br><sub>10 · 震惊</sub></td>
    <td align="center"><img src="gifs/thinking.gif" width="96" alt="thinking"><br><code>thinking</code><br><sub>11 · 思考</sub></td>
    <td align="center"><img src="gifs/winking.gif" width="96" alt="winking"><br><code>winking</code><br><sub>12 · 眨眼</sub></td>
    <td align="center"><img src="gifs/cool.gif" width="96" alt="cool"><br><code>cool</code><br><sub>13 · 酷</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="gifs/relaxed.gif" width="96" alt="relaxed"><br><code>relaxed</code><br><sub>14 · 放松</sub></td>
    <td align="center"><img src="gifs/delicious.gif" width="96" alt="delicious"><br><code>delicious</code><br><sub>15 · 美味</sub></td>
    <td align="center"><img src="gifs/kissy.gif" width="96" alt="kissy"><br><code>kissy</code><br><sub>16 · 亲亲</sub></td>
    <td align="center"><img src="gifs/confident.gif" width="96" alt="confident"><br><code>confident</code><br><sub>17 · 自信</sub></td>
    <td align="center"><img src="gifs/sleepy.gif" width="96" alt="sleepy"><br><code>sleepy</code><br><sub>18 · 困倦</sub></td>
    <td align="center"><img src="gifs/silly.gif" width="96" alt="silly"><br><code>silly</code><br><sub>19 · 搞怪</sub></td>
    <td align="center"><img src="gifs/confused.gif" width="96" alt="confused"><br><code>confused</code><br><sub>20 · 困惑</sub></td>
  </tr>
</table>

- 240 × 240，橙色 DaDa 脸，程序化生成，无手绘源素材
- 共 21 个文件，文件名即小智标准名，无需别名映射

## 两种用法

这套资源有两条使用路径，按需选择，**不用两条都走**。

### 用法一：上传到小智 AI 网页（最简单）

如果你只是想在**小智 AI 的网页控制台**里给设备换表情，不需要写任何代码：

1. 下载 `assets/dada-emoji-21pack.zip`（或本仓库 release 里的同名附件），解压得到 21 个 GIF。
2. 在小智 AI 网页的表情上传入口，把这 21 个 GIF 上传即可。
3. 文件名已经是小智标准名，上传后无需改名、无需映射。

也可以单独只用其中某几个：`gifs/happy.gif`、`gifs/thinking.gif` …… 直接取用。

### 用法二：作为 ESP-IDF 组件引用（给写固件的人）

如果你在自己的 ESP32 固件里用 LVGL 显示表情，一行依赖即可引入：

在项目的 `main/idf_component.yml` 中加入：

```yaml
dependencies:
  Barrylaiheng/dada-emoji-gif-component: "^1.0.0"
```

构建时组件管理器会自动拉取。之后可用极简 C API 查询资源：

```c
#include "dada_emoji_gif.h"

printf("version: %s\n", dada_emoji_gif_get_version());  /* "1.0.0" */
printf("count:   %d\n", dada_emoji_gif_get_count());    /* 21 */

const char *name = dada_emoji_gif_get_name(11);         /* "thinking" */
```

GIF 文件随组件拉到 `gifs/` 目录，可复制到 SPIFFS 或图像分区，LVGL 用 `lv_gif_set_src()` 打开。

> 若暂未提交到组件注册表，可先用 git URL 引用：
> `Barrylaiheng/dada-emoji-gif-component: "https://github.com/Barrylaiheng/dada-emoji-gif-component.git"`

## 重新生成

`tools/generate_dada.py` 是完整的生成脚本，21 个表情全部由代码绘制，可自行复现：

```bash
pip install pillow numpy
python tools/generate_dada.py
```

脚本会在 `dada/` 下输出静态 PNG、拼图和动态 GIF。仅需 Pillow 与 NumPy；文字渲染会尝试系统微软雅黑（`msyh.ttc`），缺失时自动回退到默认字体，不影响图形本体。

## 授权

- 本仓库中的 **GIF 资源、生成脚本、C 代码均为原创**，采用 [MIT License](LICENSE)。
- 文件名遵循小智 AI（xiaozhi-esp32）开源项目的 `EmojiCollection` 标准命名，仅为兼容约定；表情图形本身为本项目原创绘制。
- **本仓库刻意不包含任何取自 OTTO 或其他第三方项目的参考图片**，仅保留原创的 DaDa 表情。

## 支持与反馈

如果这个项目帮到了你，欢迎给个 ⭐ —— 这是我继续更新的动力。

想请我喝杯咖啡也欢迎（微信扫码，金额随意）：

<img src="image/reward.png" width="200">

有问题或建议，提个 Issue 就好。

## English

DaDa emoji GIF component: 21 original animated GIFs (240×240) matching the Xiaozhi AI `EmojiCollection` standard, programmatically generated with Python, no external art assets. Use them by uploading the GIFs to the Xiaozhi AI web console, or reference this repo as an ESP-IDF component (`get_version` / `get_count` / `get_name`). MIT licensed. See the table above for the live previews and the Chinese sections for the full guide.
