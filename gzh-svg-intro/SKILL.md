---
name: gzh-svg-intro
description: 为中文 AI 实测、教程和工具评测公众号文章定制纯内嵌 SVG+SMIL 开头动画（1246×220，8秒循环，零 text/image/script/defs），输出可一键复制粘贴到公众号后台的交互预览页，并可传给 md-wechat-layout 替换默认开头 GIF。也可只策划片头创意分镜。用户说「给这篇文章做个开头动画」「做个片头动画」「摸鱼小李同款片头」「生成 SVG 片头」时使用。
---

# 公众号 SVG 片头动画

先读 [references/storyboard-dna.md](references/storyboard-dna.md)，掌握 1246×220 画布规范、8 秒循环时间轴、点阵口号坍缩母版，以及从正文提取真实案例做物理因果反馈的设计法则。

## 目标

根据用户指定的公众号文章（标题 + 正文真实案例/数据），为每篇文章**从零定制**一段可直接内嵌进微信公众号草稿的 **纯 SVG + SMIL 声明式矢量开头动画**（零 `<text>`、零 `<image>`、零 `<script>`、零 `<defs>`、零外部依赖）。

固定品牌前奏（`0.0s – 1.92s`）由预烘焙母版 `assets/brand-opener.svg.frag` 提供：
- 左侧高清像素立绘「程序员梦哥」（`2.2s` 呼吸微摆 + `3.2s` 眨眼，与主时间轴异步）；
- 右侧带 0.5px 网格缝隙的大号点阵字「**程序员梦哥，分享AI少踩坑**」，在 `1.20s – 1.92s` 分为 16 个点阵区块同步向中心坍缩为像素方块粒子。

主舞台（`1.76s – 7.04s`）**必须围绕每篇文章独有的核心隐喻与动词从零绘制**，严禁套用“飞入卡片”或“光点走节点路线”等通用模板。

默认交付：
- `intro.svg`：1246×220 纯内嵌 SVG+SMIL 源文件。
- `preview.html`：带「一键复制片头（可直接 `Ctrl+V` 粘贴到公众号后台）」按钮和关键时间点定格检视的预览页。
- 如用户要求连同全文一起排版，可将生成的 `intro.svg` 通过 `--intro-svg` 传给 `md-wechat-layout`，替换默认品牌 GIF 片头。

## 工作流

1. **读取文章标题与全文**：
   - 提取文章主角（产品/模型名）、作者亲自实测的 **2–4 个核心案例/设置项**，以及正文中令读者印象最深的具体数字、惊喜点或槽点（如 `5 小时用量 76.29%`、`0.055mm -> 10mm`、`42 折到月球`）。
   - 严禁虚构正文没有测过的功能、价格或结论。

2. **先做创意分镜，再写动画代码**：
   - 用一句话写清正文里的核心变化：“什么东西，经过哪个操作，最后变成什么？”从中提取能画出来的物理动词。
   - 开放命题默认构思三个故事，让主角、空间构图和连续动作都有实质差异（不要三案只是换皮的卡片或路线）。
   - 每案用两三句话说明道具为何适合本文、开场是什么、哪一个动作触发下一个动作、最后看见什么结果，以及需要新画哪些部件。可参照[分镜示例](references/storyboard-dna.md#从正文动作构思分镜)。
   - 选案时遮住字幕，判断动作能否看懂；再试着换一篇文章，看哪个细节只属于本篇。优先选择动作因果清楚、在手机横幅里轮廓仍可辨认的一案。
   - 用户只要创意时，交付候选分镜与推荐理由；用户要成片时，自行择优并继续制作；用户已选故事、道具或明确要求先选案时，遵循约定。

3. **基于纯 SMIL 引擎从零编写专属舞台**：
   - 导入 `scripts/build_svg_intro.py` 提供的纯矢量引擎与物理动作原语：
     - 文字转矢量：`FontEngine.text(...)`（所有画面文字必须转成闭合 `<path>`）
     - 动画原语：`smil_opacity`、`smil_attr`、`smil_stroke_draw`、`smil_motion`、`smil_transform`、`scale_around`、`rotate_around`、`skew_around`
     - 物理反馈复合原语：`launch_recoil`、`particle_fountain`、`stagger_bounce`、`ripple_pulse`、`perspective_grid`、`check_badge`
     - 组装与输出：`wrap_stage`、`assemble_svg`、`save_intro_bundle`、`validate_svg_compliance`
   - 在 `x=260..1180` 的透明舞台上，围绕选中故事的真实道具和物理因果链直接绘制 `<g>`、`<path>`、`<rect>`、`<circle>`、`<line>` 等矢量部件（支持自定义周期 `dur` 如 `5s`/`6s`/`8s`）。
   - **禁止偷懒**：不要把所有内容都塞进矩形边框卡里，也不要用“节点连线 + 光点移动”充当万金油。真正好的片头是物体本身的**形变、装配、透视、发射、缩放、像素化、擦除转场**。

4. **合规校验与生成预览页**：
   - 调用 `save_intro_bundle(svg, out_svg, out_preview, title=...)` 自动执行微信富文本合规校验（禁止 `<text>`/`<image>`/`<script>`/`<defs>`/`<style>`/`<foreignObject>`，强制 `calcMode="spline"` 与 `viewBox="0 0 1246 220"`），并落盘 `intro.svg` 与 `preview.html`。
   - 也可对已有 `.svg` 文件执行命令行校验或补生成预览页：
     ```powershell
     python scripts/build_svg_intro.py --validate "输出目录/intro.svg" --out-preview "输出目录/preview.html" --title "文章标题"
     ```

5. **多时间点定格视觉检查**：
   - 在浏览器打开 `preview.html`（或用无头浏览器截取 `0.5s`、`1.55s`、`2.8s`、`4.5s`、`6.5s` 关键帧），检查：
     - `0.5s` 点阵口号是否完整、无右侧裁切；
     - `1.55s` 点阵字坍缩成粒子时是否干净、无残字与舞台重叠；
     - 主舞台各幕中的动态部件、标签与印章绿勾是否互相遮挡；
     - 收尾绿勾、总结点睛与正文结论是否完全一致。

6. **与 `md-wechat-layout` 排版联动（可选）**：
   - 当用户需要把专属 SVG 片头直接嵌入整篇公众号排版时，在调用 `md-wechat-layout` 时传入 `--intro-svg "输出目录/intro.svg"`，即可用该内嵌 SVG 片头替换默认的品牌 GIF。
   - 提醒用户：本地浏览器预览通过后，仍需在微信公众号草稿箱粘贴、保存重载并在手机微信端确认动画播放效果。

维护与回归核对见 [tests/intro-cases.md](tests/intro-cases.md) 与自动化测试 `tests/test_build_svg_intro.py`。
