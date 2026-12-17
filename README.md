# DaDa 表情 GIF 组件

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](idf_component.yml)

**21 个橙色 DaDa 机器人动态表情，小智 AI 标准命名，拿来即用。**

一套原创的 `240×240` 动态 GIF，全部由 Python 程序化绘制生成，**无任何外部图片素材**。文件名严格对齐小智 AI（xiaozhi-esp32）`EmojiCollection` 的 21 个标准情绪名，与同类组件同序，换设备零适配。

![21 个表情预览](assets/preview.png)

> 排版说明：图为静态拼图，仅用于预览。实际资源是 `gifs/` 下 21 个独立动态 GIF。

---

## 两种用法

这套资源有两条使用路径，按需选择，**不用两条都走**。

### 用法一：上传到小智 AI 网页（最简单）

如果你只是想在**小智 AI 的网页控制台**里给设备换表情，不需要写任何代码：

1. 打开本仓库 `assets/dada-emoji-21pack.zip`，或直接下载 `gifs/` 目录。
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

int n = dada_emoji_gif_get_count();
for (int i = 0; i < n; i++) {
    const char *name = dada_emoji_gif_get_name(i);       /* 如 "happy" */
    /* 用 name 拼接路径，从文件系统或 LVFS 加载 gifs/<name>.gif */
}
```

GIF 位于组件的 `gifs/` 目录，可用 LVGL 从文件系统加载，或复制到你的资源分区。

> 若暂不发布到乐鑫组件注册表，也可用 git URL 引用：
> `Barrylaiheng/dada-emoji-gif-component: { git: https://github.com/Barrylaiheng/dada-emoji-gif-component.git, version: v1.0.0 }`

---

## 表情清单

| # | 文件名 | 中文 | # | 文件名 | 中文 |
|---|---|---|---|---|---|
| 0 | `neutral` | 中性 | 11 | `thinking` | 思考 |
| 1 | `happy` | 开心 | 12 | `winking` | 眨眼 |
| 2 | `laughing` | 大笑 | 13 | `cool` | 酷 |
| 3 | `funny` | 俏皮 | 14 | `relaxed` | 放松 |
| 4 | `sad` | 难过 | 15 | `delicious` | 美味 |
| 5 | `angry` | 生气 | 16 | `kissy` | 亲亲 |
| 6 | `crying` | 哭泣 | 17 | `confident` | 自信 |
| 7 | `loving` | 喜爱 | 18 | `sleepy` | 困倦 |
| 8 | `embarrassed` | 害羞 | 19 | `silly` | 搞怪 |
| 9 | `surprised` | 惊讶 | 20 | `confused` | 困惑 |
| 10 | `shocked` | 震惊 | | | |

## 规格

| 项 | 值 |
|---|---|
| 数量 | 21 |
| 尺寸 | 240 × 240 像素 |
| 格式 | 动态 GIF（帧数 10~33 不等） |
| 命名 | 小智 AI `EmojiCollection` 标准名 |
| 生成方式 | Python + Pillow + NumPy，程序化绘制 |
| 外部素材 | 无（纯代码绘制，字体缺失时自动回退） |

## 重新生成

`tools/generate_dada.py` 是完整的生成脚本，可自行复现全部表情：

```bash
pip install pillow numpy
python tools/generate_dada.py
```

脚本会在 `dada/` 下输出静态 PNG、拼图和动态 GIF。仅需 Pillow 与 NumPy；其中文字渲染会尝试系统微软雅黑（`msyh.ttc`），缺失时自动回退到默认字体，不影响图形本体。

## 授权

- 本仓库中的 **GIF 资源、生成脚本、C 代码均为原创**，采用 [MIT License](LICENSE)。
- 文件名遵循小智 AI（xiaozhi-esp32）开源项目的 `EmojiCollection` 标准命名，仅为兼容约定；表情图形本身为本项目原创绘制。
- **本仓库刻意不包含任何取自 OTTO 或其他第三方项目的参考图片**，仅保留原创的 DaDa 表情。

## English

DaDa emoji GIF component: 21 original animated GIFs (240×240) for the Xiaozhi AI `EmojiCollection` standard, programmatically generated with Python, no external art assets. Use them by uploading the GIFs to the Xiaozhi AI web console, or reference this repo as an ESP-IDF component. MIT licensed. See the Chinese sections above for the full guide.
