---
name: md-wechat-layout
description: 先提供三个文章专属片头动画分镜，用户选定后将片头与 Obsidian 或普通 Markdown 全文排版为可复制到微信公众号草稿正文的富文本 HTML，默认使用晴蓝手记（大号章节编号、晴蓝下划虚线高亮），也支持雾蓝气泡、青绿山水与薄荷气泡。用于公众号排版、微信 HTML 导出，不负责改写文章或自动发布。
---

# 公众号排版

将 Obsidian 或普通 Markdown 全文排版为可复制到微信公众号草稿正文的富文本 HTML，默认使用「晴蓝手记」（`blue-journal`，别名「洛洛蓝」），也支持显式指定「雾蓝气泡」「青绿山水 / 青山绿水」「薄荷气泡」。不改写源文，不自动登录或发布。

## 按需读取的参考文件

- 四套主题样式、自动双层强调、阅读排版规则与 Obsidian 兼容范围：[references/layout-details.md](references/layout-details.md)
- 晴蓝手记主题细节：[references/blue-journal.md](references/blue-journal.md)
- 品牌片头 GIF 说明：[references/brand-intro.md](references/brand-intro.md)
- 上游渲染器来源与许可：[references/upstream.md](references/upstream.md)
- 个人简介测试：[tests/author-bio.test.mjs](tests/author-bio.test.mjs)

## 先选片头，再排全文

1. 收到文章排版请求，先读标题和全文，按 `gzh-svg-intro` 流程给出 A、B、C 三个片头动画方案（每案两三句话写主角、触发动作、结尾与取自本文的细节，三案明显区分）。
2. 首轮只呈现分镜，等待用户选定。用户定案后直接制作并检查 SVG，再用 `--intro-svg` 将它嵌入全文，交付可复制的完整排版预览，无需再确认。
3. 同篇已有选定方案、指定片头文件，或明确选用品牌 GIF / 不要片头时，按该选择直接执行。

## 品牌 GIF 与片头参数

直接运行 CLI 且未指定片头参数时，默认在正文最前面放置「程序员梦哥」像素粒子消散版GIF（内嵌 [兼容版 GIF](assets/brand-intro/intro-wechat.gif)，源稿已有时不重复添加），同时在预览旁导出 `.intro.gif` 并在预览顶部提供「单独下载片头 GIF」（不进入复制内容）。传入 `--intro-svg "片头.svg"` 可替换为定制纯 SVG+SMIL 片头；不要片头传 `--no-brand-intro`。整篇粘贴、转存与播放仍须在微信草稿箱实测。

## 默认结尾个人简介

默认在正文及参考资料末尾添加单条 Markdown `---` 分隔横线与整句加粗普通段落（不改源稿，已有相同简介时规范化不重复；不要时传 `--no-author-bio`）：

```markdown
---

**我是梦哥，十年程序员，爱折腾 AI。分享实用 AI 工具、有趣玩法和实操心得，一起把想法做出来。**
```

## 执行与交付

1. 确定 Markdown 文件与片头方案，按 [references/layout-details.md](references/layout-details.md) 在文章旁生成临时排版副本（`.layout.md`），不修改源稿。
2. 在技能目录检查 `node_modules`（缺少时执行 `npm ci`，需 Node.js 18+），然后从技能目录运行（使用绝对路径）：

   ```powershell
   node scripts/render.mjs "D:/Obsidian/文章.md" --intro-svg "输出目录/intro.svg" --vault "D:/Obsidian" --out "输出目录"
   node scripts/render.mjs "D:/Obsidian/文章.md" --theme "晴蓝手记" --intro-svg "输出目录/intro.svg" --vault "D:/Obsidian" --out "输出目录"
   ```

   常用参数：`--theme` 切换主题、`--code-max-height 320`（`0` 为不限高展开）、`--link-footnotes` 外链转参考资料、`--font-size 18` 调字号、`--avoid-orphans` 按需防孤字。
3. 检查 `.report.json` 警告与 `.wechat.html`，并在约 375px 手机视口检查 `.preview.html` 的段落行数与图文留白；回归测试运行 `npm test`。
4. 完整排版一次交付单个完整预览与复制入口，提醒视频需在公众号后台重新插入。**排版完成后默认自动打开预览页**：有内置浏览器时起本地 `127.0.0.1` HTTP 静态服务并用内置浏览器打开 `.preview.html`；否则 Windows 用 `Start-Process` 打开预览页。提示用户点击「复制完整公众号排版」（复制 HTML 源码文本不会保留排版）。
