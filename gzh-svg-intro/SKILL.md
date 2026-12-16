---
name: gzh-svg-intro
description: 为中文公众号文章定制纯内嵌 SVG+SMIL 开头动画（1246×220，保留固定像素梦哥、点阵字口号与粒子消散前奏，零 text/image/script/defs），先给出 3 个创意方案，再生成可一键复制粘贴到公众号后台的预览页与 14 帧接触表，可配合 md-wechat-layout 使用。用户说「给这篇文章做个开头动画」「做个片头动画」「生成 SVG 片头」时使用。
---

# 公众号 SVG 片头动画

## 核心要求

1. **固定品牌前奏（唯一保留的视觉固定项）**：
   - 统一画布 `1246×220`（`viewBox="0 0 1246 220"`），透明背景。
   - 由预烘焙母版 `assets/brand-opener.svg.frag` 提供固定前奏：左侧像素立绘「程序员梦哥」（呼吸 + 眨眼）、右侧点阵字「**程序员梦哥，分享AI少踩坑**」，以及切换时的粒子消散与结尾回流衔接。
2. **自由创意与高级效果**：
   - **生成时，要提取文章的要点，设计元素动画，发挥创意，做出最高级的效果。**
   - 除上述固定前奏与微信技术底线外，不再限制配色、画风、构图、周期或文字排版；画面中若出现具体数字、模型名或产品名，须源自原文，不虚构。
3. **微信富文本技术底线（保证粘贴可用）**：
   - 纯内嵌 SVG + SMIL 声明式动画，**严禁** `<text>`、`<image>`、`<script>`、`<defs>`、`<style>`、`<foreignObject>` 或外部依赖。
   - 如需画面文字，使用 `scripts/build_svg_intro.py` 中的 `FontEngine` 预先转为闭合 `<path>`。

## 工作流

1. **生成前先给 3 个创意方案**：
   - 通读文章，提取最核心的要点或反差，先输出 **3 个创意方案**供用户选择。
   - 每个方案简要说明：取自文章的要点、核心元素与动作设计、最终呈现效果；三个方案在元素、动作或构图上要有明显区分。
   - 用户只要创意时，交付 3 案；用户选定（或明确要求直接出成片）后再编写动画代码。

2. **用引擎编写并组装片头**：
   - 导入 `scripts/build_svg_intro.py` 提供的工具（按需选用）：
     - 文字转曲：`FontEngine.text` / `FontEngine.text_width` / `FontEngine.centered_text`
     - SMIL 与动画原语：`smil_opacity`、`smil_window`、`smil_attr`、`smil_attr_multi`、`smil_stroke_draw`、`smil_motion`、`smil_transform`、`smil_transform_multi`、`scale_around`、`rotate_around`、`skew_around`、`flip_3d`、`launch_recoil`、`particle_fountain`、`stagger_bounce`、`ripple_pulse`
     - 图形构件：`ground_shadow`、`iso_box`、`perspective_grid`、`scan_bar`、`cursor_click`、`check_badge`
     - 组装、校验与输出：`wrap_stage`、`assemble_svg`、`save_intro_bundle`、`validate_svg_compliance`、`render_contact_sheet`
   - Windows 下修改含中文的 Python 脚本时，使用文件编辑工具或 UTF-8 写入，避免编码乱码。

3. **合规校验与 14 帧接触表验收**：
   - 默认交付落盘到 `output/svg-intro/<文章短名>-<YYYYMMDD>/`：
     - `build_intro.py`：生成该片头的独立脚本。
     - `intro.svg`：1246×220 纯内嵌 SVG+SMIL 源文件。
     - `preview.html`：带「一键复制片头（可直接 `Ctrl+V` 粘贴到公众号后台）」按钮和定格检视的预览页。
     - `contact-sheet.png`：14 帧竖排连续接触表，用于肉眼验收动作连贯性、遮挡、裁切与循环复位。
   - 运行校验并导出预览页与接触表：
     ```powershell
     python scripts/build_svg_intro.py --validate "输出目录/intro.svg" --out-preview "输出目录/preview.html" --contact-sheet "输出目录/contact-sheet.png" --title "文章标题"
     ```
   - 肉眼查看 `contact-sheet.png`，确认前奏点阵字无裁切、粒子消散自然交接、主体动画流畅无穿帮、结尾干净复位。

4. **与 `md-wechat-layout` 排版联动（可选）**：
   - 嵌入整篇公众号排版时，传入 `--intro-svg "输出目录/intro.svg"` 替换默认开头 GIF。
   - 提醒用户：本地验收通过后，仍需在微信公众号草稿箱粘贴、保存重载并在手机微信端确认播放效果。

维护与回归核对见 [tests/intro-cases.md](tests/intro-cases.md) 与自动化测试 `tests/test_build_svg_intro.py`。
