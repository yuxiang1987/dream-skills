# 变更记录

规则的来源与日期记在这里，不写进 SKILL.md 正文。

## 2026-12-29 改为无背景透明底、细化像素边框并取消右下角署名

- 来源：2026-12-29 制作《期末考试告别题海战术！用 ima 知识库 + WorkBuddy 帮孩子精准查漏补缺（优化版）》3 张插图与 1 个效果演示 GIF 时，用户明确要求取消右下角署名、去掉外围背景（不要纯白底方框，改为真透明无背景紧贴窗口）并把边框收细，同时要求优化沉淀到技能。
- 改动：更新 `SKILL.md`、`references/style-dna.md`、`references/prompt-template.md` 与 `tests/illustration-cases.md`，移除右下角署名与淡蓝网格/星光背景要求，改为细像素边框 + 无外围背景透明底规范；新增 `scripts/transparent_window.py` 后处理脚本与自动化单测，确保生图结果能稳定转为零白边真透明 RGBA PNG，同时补充实操截图演示 GIF 同风格像素窗口包装说明。

## 2026-12-26 抽取晴蓝复古像素窗口插图风格并固定公众号头像元素

- 来源：基于 2026-12-25 至 2026-12-26 制作的 `active-learning` 系列晴蓝像素插图，按用户要求抽取为独立技能，并在每张图中固定加入公众号像素头像元素与克制署名。
- 改动：新建 `gzh-pixel-illustrations` 技能，沉淀配色与窗口风格 DNA、五种版式骨架、带双参考图的提示词模板、示例图 `assets/style-reference-sample.jpg`、头像原图 `assets/mengge-avatar.png` 及行为回归样例。
