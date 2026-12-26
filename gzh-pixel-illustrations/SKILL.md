---
name: gzh-pixel-illustrations
description: 为「程序员梦哥」公众号生成 16:9「晴蓝复古像素窗口」风格正文配图。统一采用淡冰蓝浅网格底、复古像素桌面窗口、晴蓝与纯白卡片、16-bit 像素图标，并在每张图的窗口标题栏左侧嵌入梦哥像素头像、右下角带「程序员梦哥」克制署名，适用于流程闭环、双方案对比、原理拆解、指标对比与角色分工图。
---

# 晴蓝复古像素窗口正文配图（gzh-pixel-illustrations）

## 核心定位

为「程序员梦哥」公众号文章制作 16:9 横版「晴蓝复古像素窗口」信息图。画面以淡冰蓝浅网格为底、居中放置复古像素 OS 窗口，内部用纯白底卡片、晴蓝主强调色和 16-bit 像素图标把抽象流程、对比、原理或分工讲清楚，与「晴蓝手记」公众号排版视觉统一。

## 固定品牌元素（每张必带）

1. **公众号像素头像**：将本技能自带的 [mengge-avatar.png](assets/mengge-avatar.png) 转为与整张图一致的清晰 16-bit 像素风圆形头像（蓬松黑短发、圆黑框眼镜、微笑、带黄色小星星的晴蓝连帽卫衣、浅蓝圆形底），嵌入**复古像素窗口标题栏最左侧**（紧邻窗口主标题左边，作为窗口应用图标），清晰可辨、不喧宾夺主。
2. **右下角品牌署名**：在窗口外侧右下角淡蓝网格留白处放置一行精致克制的小号蓝灰像素感署名 `程序员梦哥`，不遮挡窗口与卡片。
3. **风格锚点参考**：每次生图同时传入 [style-reference-sample.jpg](assets/style-reference-sample.jpg) 与 [mengge-avatar.png](assets/mengge-avatar.png)，锁定像素边界、配色与头像位置。

## 参考文档

按需直接读取：

- [references/style-dna.md](references/style-dna.md)：配色系统、复古窗口规范、头像与署名规范、字数控制与禁忌。
- [references/layout-patterns.md](references/layout-patterns.md)：五种常用版式骨架与选型规则。
- [references/prompt-template.md](references/prompt-template.md)：单张生图提示词组装模板。
- [references/changelog.md](references/changelog.md)：规则变更记录。
- [tests/illustration-cases.md](tests/illustration-cases.md)：行为回归样例。

## 工作流

### 1. 提炼配图锚点
通读文章或指定段落，只为需要视觉降维的关键节点配图（核心流程、双方案对比、原理机制、前后对照、角色或模块分工），不为了填满篇幅平均配图。

### 2. 输出配图清单（若用户先要方案）
当用户先要规划时，列出每张图的放置位置、窗口主标题 + 胶囊副标签、选用版式（见 [references/layout-patterns.md](references/layout-patterns.md)）、卡片核心文案与像素图标设想，确认后再逐张出图。

### 3. 逐张生图
调用内置 `image-generator` 单张生成，严格按 [references/prompt-template.md](references/prompt-template.md) 组织提示词，并显式引用 [style-reference-sample.jpg](assets/style-reference-sample.jpg) 和 [mengge-avatar.png](assets/mengge-avatar.png)。

### 4. 出图核对与保存
每张图生成后必须实际读图检查：
- 窗口标题栏最左侧是否清晰呈现梦哥像素圆形头像，且五官、圆眼镜与蓝卫衣辨识度正常。
- 右下角网格留白处是否有克制的 `程序员梦哥` 署名且未遮挡主体。
- 所有中文标题、胶囊标签与卡片文案是否零错字、零缺字、零乱码。
- 配色是否保持淡冰蓝网格底 + 纯白窗内底 + 晴蓝主强调，无暗色背景、无 3D 写实风、无杂乱多色。

核对无误后保存到目标文章目录（如 `output/<article-slug>/imgs/`），按序号命名（如 `01-主题名-晴蓝像素.jpg`）。
