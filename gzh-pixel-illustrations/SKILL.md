---
name: gzh-pixel-illustrations
description: 为「程序员梦哥」公众号生成「晴蓝复古像素窗口」风格正文配图。统一采用无外围背景的真透明底（紧贴复古像素窗口边缘、无网格无白边）、精致细像素边框、纯白窗内底与 16-bit 像素图标，在窗口标题栏左侧嵌入梦哥像素头像、不加右下角署名，适用于流程闭环、双方案对比、原理拆解、指标对比、角色分工及实操截图演示 GIF 包装。
---

# 晴蓝复古像素窗口正文配图（gzh-pixel-illustrations）

## 核心定位

为「程序员梦哥」公众号文章制作「晴蓝复古像素窗口」信息图。画面只保留复古像素 OS 窗口本体（**无外围背景、真透明底、紧贴窗口边缘**），窗口采用精致细像素边框，内部用纯白底卡片、晴蓝主强调色和 16-bit 像素图标把抽象流程、对比、原理或分工讲清楚，同时适配浅色/深色主题与「晴蓝手记」公众号排版。

## 固定品牌元素

1. **公众号像素头像（每张必带）**：将本技能自带的 [mengge-avatar.png](assets/mengge-avatar.png) 转为清晰 16-bit 像素风圆形头像（蓬松黑短发、圆黑框眼镜、微笑、带黄色小星星的晴蓝连帽卫衣、浅蓝圆形底），嵌入**复古像素窗口标题栏最左侧**（紧邻窗口主标题左边，作为窗口应用图标），清晰可辨、不喧宾夺主。
2. **不加任何署名或水印**：窗口外围及右下角**严禁放置**「程序员梦哥」等署名或水印文字。
3. **风格锚点参考**：生图时同时传入 [style-reference-sample.jpg](assets/style-reference-sample.jpg) 与 [mengge-avatar.png](assets/mengge-avatar.png)，锁定像素图标、配色与头像位置；并按 [references/prompt-template.md](references/prompt-template.md) 明确覆盖外围背景（不要参考图里的网格与星光）、收细边框。

## 参考文档与脚本

按需直接读取或调用：

- [references/style-dna.md](references/style-dna.md)：无背景透明底规范、细边框窗口参数、配色系统、头像规范、字数控制与禁忌。
- [references/layout-patterns.md](references/layout-patterns.md)：五种常用版式骨架与选型规则。
- [references/prompt-template.md](references/prompt-template.md)：单张生图提示词组装模板（含纯白临时外底与细边框约束）。
- [references/changelog.md](references/changelog.md)：规则变更记录。
- [tests/illustration-cases.md](tests/illustration-cases.md)：行为回归样例。
- [scripts/transparent_window.py](scripts/transparent_window.py)：将生图结果从四边洪泛透明化并紧贴窗口边缘裁切为真透明 RGBA PNG（不破坏窗内纯白区域）。

## 工作流

### 1. 提炼配图锚点
通读文章或指定段落，只为需要视觉降维的关键节点配图（核心流程、双方案对比、原理机制、前后对照、角色或模块分工），不为了填满篇幅平均配图。若文章包含多帧真实实操截图演示 GIF，可用脚本将真实截图 1:1 嵌进同一套无背景透明底 + 2px 细边框晴蓝复古像素窗口中，不要让生图模型重绘真实截图内容。

### 2. 输出配图清单（若用户先要方案）
当用户先要规划时，列出每张图的放置位置、窗口主标题 + 胶囊副标签、选用版式（见 [references/layout-patterns.md](references/layout-patterns.md)）、卡片核心文案与像素图标设想，确认后再逐张出图。

### 3. 逐张生图 + 透明无背景后处理
1. 调用内置 `image-generator` 单张生成，严格按 [references/prompt-template.md](references/prompt-template.md) 组织提示词：显式引用 [style-reference-sample.jpg](assets/style-reference-sample.jpg) 与 [mengge-avatar.png](assets/mengge-avatar.png)，要求**纯白临时外底（严禁网格、星光、署名与假棋盘格）+ 精致细像素边框**。
2. 生图完成后，运行 `python scripts/transparent_window.py <输入图> <输出PNG>`，自动剔除窗口外围纯白背景并紧贴窗口边缘裁切为真透明 RGBA PNG（窗内纯白区域保持 100% 不透明）。

### 4. 出图核对与保存
每张图处理后必须实际读图检查（建议用深色底合成检查外围透明边缘）：
- 窗口外围是否为真正的透明无背景（紧贴窗口边缘、无网格、无星光、无白边毛刺），且窗内纯白区域保持完全不透明。
- 窗口外框、分隔线与内部卡片边框是否细而利落、不显粗笨。
- 窗口标题栏最左侧是否清晰呈现梦哥像素圆形头像，且五官、圆眼镜与蓝卫衣辨识度正常。
- 画面边缘与右下角是否无任何署名或水印文字。
- 所有中文标题、胶囊标签与卡片文案是否零错字、零缺字、零乱码。

核对无误后保存到目标文章目录（如 `output/<article-slug>/imgs/`），按序号命名（如 `01-主题名-晴蓝像素.png`）。
