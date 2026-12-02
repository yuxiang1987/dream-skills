---
name: gzh-svg-intro
description: 为中文 AI 实测、教程和工具评测公众号文章定制纯内嵌 SVG+SMIL 开头动画（1246×220，4–8秒自适应循环，零 text/image/script/defs），输出可一键复制粘贴到公众号后台的交互预览页与 14 帧连续接触表，并可传给 md-wechat-layout 替换默认开头 GIF。也可只策划片头创意分镜。用户说「给这篇文章做个开头动画」「做个片头动画」「摸鱼小李同款片头」「生成 SVG 片头」时使用。
---

# 公众号 SVG 片头动画

先读 [references/storyboard-dna.md](references/storyboard-dna.md)，掌握 1246×220 画布硬约束、**梦哥微立体工业插画设计系统（80/15/5 色板 + 无 `<defs>` 立体三要素）**、**纯视觉哑剧优先**、**4s–6s 短平快节奏**，以及 8 种非重复视觉导演手法。

## 目标

根据用户指定的公众号文章，为每篇文章**从零定制**一段可直接内嵌进微信公众号草稿的 **纯 SVG + SMIL 声明式矢量开头动画**（零 `<text>`、零 `<image>`、零 `<script>`、零 `<defs>`、零外部依赖）。

- **固定品牌前奏**：由预烘焙母版 `assets/brand-opener.svg.frag` 提供（左侧像素立绘「程序员梦哥」异步 `2.2s` 呼吸 + `3.2s` 眨眼；右侧点阵字「**程序员梦哥，分享AI少踩坑**」坍缩为 16 组方块粒子）。
- **主舞台**：**围绕 1 个核心隐喻从零绘制精致的微立体道具**，用纯视觉连续动作 + 次级微动作把文章魂演出来；默认**零右侧大字幕区**、结尾绿勾为可选小点缀（不强行塞满文字和总结口号）。
- **默认周期**：按题材密度选 **`4s` / `5s` / `5.5s` / `6s`**（短平快），仅三幕高密度对比/多轮编辑演示用 `8s`。

默认交付（建议落盘到 `output/svg-intro/<文章短名>-<YYYYMMDD>/`，保留生成脚本便于复现）：
- `build_intro.py`：生成该片头的独立脚本。
- `intro.svg`：1246×220 纯内嵌 SVG+SMIL 源文件。
- `preview.html`：带「一键复制片头（可直接 `Ctrl+V` 粘贴到公众号后台）」按钮和按实际周期自动适配的定格预览页。
- `contact-sheet.png`：14 帧竖排连续接触表，用于肉眼验收动作连贯性、节奏与质感。

## 工作流

1. **通读文章 + 去重检查**：
   - 提取文章主角与**最抓人的 1 个核心反差/变化**（绝不把 3–5 个案例平铺报菜名）。如正文中确有极强冲击力的短数字（如 `0.01x`、`-34%`），可备选嵌入道具屏幕/仪表内；严禁虚构正文没测过的数据。
   - 若工作区已有同一篇文章的旧版片头，先扫一遍旧版的 `aria-label`，确保新分镜在道具和手法上完全不重复。

2. **先做纯视觉创意分镜，再写代码**：
   - 用一句话写清核心动作变化：“什么微立体道具，经过哪几个因果动作 + 次级联动，最后呈现什么状态？”
   - 开放命题默认构思 3 个候选案，**必须分别来自 `storyboard-dna.md` 中 3 种不同的视觉导演手法**（如“物件变形流” vs “等轴测微缩片场” vs “草图折成实体发射”），禁止三案换皮。
   - 选案自检：**遮住所有文字，单看轮廓和连续动作，能否一眼觉得好玩且认出这篇主题？**
   - 用户只要创意时，交付 3 案与推荐理由；用户直接要成片时，择优并立即制作。

3. **用纯 SMIL 引擎从零编写微立体舞台**：
   - 导入 `scripts/build_svg_intro.py` 的底层引擎与原语：
     - 工业风微立体构件：`ground_shadow`、`iso_box`、`perspective_grid`、`scan_bar`、`cursor_click`、`check_badge`
     - 动画与多段缓动：`smil_opacity`、`smil_window`、`smil_attr`、`smil_attr_multi`、`smil_stroke_draw`、`smil_motion`、`smil_transform`、`smil_transform_multi`、`scale_around`、`rotate_around`、`skew_around`、`flip_3d`
     - 物理反馈复合原语：`launch_recoil`、`particle_fountain`、`stagger_bounce`、`ripple_pulse`
     - 必要文字转曲：`FontEngine.text` / `FontEngine.text_width` / `FontEngine.centered_text`（克制使用，只放道具内部）
     - 组装、校验与渲染：`wrap_stage`、`assemble_svg`、`save_intro_bundle`、`validate_svg_compliance`、`render_contact_sheet`
   - **配色与质感硬约束**：严格执行 80% 冷灰白阶梯 + 15% 科技蓝 `#1E6FFF` + ≤5% 单一点缀色；主体道具必须有落地阴影 + 明暗双面/厚度；每个主动作配至少 1 个次级联动反馈（下沉回弹、按键随动、热气、火星、3D 翻面等）。
   - Windows 下修改含中文的 Python 脚本时，使用文件编辑工具或 Python UTF-8 写入，避免用 PowerShell 管道覆写导致编码乱码。

4. **严格合规校验 + 14 帧连续接触表自检**：
   - `save_intro_bundle(svg, out_svg, out_preview, title=...)` 自动校验：零 `<text>`/`<image>`/`<script>`/`<defs>`/`<style>`/`<foreignObject>`、`viewBox="0 0 1246 220"`、以及每条 `<animate>`/`<animateTransform>`/`<animateMotion>` 的 `values`/`keyTimes`/`keySplines` 段数与单调性。
   - 必须运行接触表导出并用视觉查看生成的 `contact-sheet.png`：
     ```powershell
     python scripts/build_svg_intro.py --validate "输出目录/intro.svg" --out-preview "输出目录/preview.html" --contact-sheet "输出目录/contact-sheet.png" --title "文章标题"
     ```
   - 看 14 帧接触表逐项核对：
     - 开场点阵口号是否完整无裁切，坍缩粒子是否干净交接给主角；
     - 主体道具是否占满焦点、微立体光影和色板是否克制统一；
     - 动作连贯度、次级微动作是否肉眼可见，有无元素相互遮挡或溢出边界；
     - 结尾退场是否干净复位，进入下一轮无缝循环。

5. **与 `md-wechat-layout` 排版联动（可选）**：
   - 需要嵌入整篇公众号排版时，在调用 `md-wechat-layout` 时传入 `--intro-svg "输出目录/intro.svg"`。
   - 提醒用户：本地接触表和预览页通过后，仍需在微信公众号草稿箱粘贴、保存重载并在手机微信端确认动画播放效果。

维护与回归核对见 [tests/intro-cases.md](tests/intro-cases.md) 与自动化测试 `tests/test_build_svg_intro.py`。
