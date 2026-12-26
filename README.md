# Dream Skills

**中文** | [English](README.en.md)

我的个人 Codex 技能集合。后续自定义技能统一收录在本仓库，每个技能使用根目录下的独立目录；本机 `~/.codex/skills/` 作为安装副本。

## 技能列表

| 技能 | 用途 |
| --- | --- |
| [gzh-webchat-cover](gzh-webchat-cover/SKILL.md) | 将公众号长标题转译成电影场景、品牌科技图或编辑图解风格的横版封面 |
| [gzh-pixel-illustrations](gzh-pixel-illustrations/SKILL.md) | 生成 16:9 晴蓝复古像素窗口风格公众号正文配图，统一淡冰蓝浅网格底与 16-bit 像素图标，每张图在窗口标题栏左侧嵌入梦哥像素头像、右下角带「程序员梦哥」署名 |
| [gzh-svg-intro](gzh-svg-intro/SKILL.md) | 从正文提炼可见动作，先构思创意分镜，再按选中的故事定制 1246×220、8 秒循环的纯内嵌 SVG+SMIL 开头动画（零 text/image/script/defs），输出可一键复制粘贴到公众号后台的交互预览页，并可传给 md-wechat-layout 替换默认 GIF |
| [md-wechat-layout](md-wechat-layout/SKILL.md) | 将 Markdown 文章排版成公众号富文本，默认晴蓝手记、15px正文，行内代码使用浅蓝虚齿邮票样式，普通英文使用细浅蓝虚线下划线；统一留白、不缩进、中文引号与中英数字间距，检查手机段落；先给三个文章专属片头创意，用户选定后制作动画并用 `--intro-svg` 排入全文，末尾附个人简介；简介明确分享实用 AI 工具，前置 Markdown 分隔线 |
| [gzh-final-check](gzh-final-check/SKILL.md) | 公众号最终定稿检查，校对语言、四层 AI 味、实测与媒体引用，核对案例解释和阅读承诺、正文至少2500字；有材料时检查封面与预览，默认只检查；固定简介不计正文，支持新版 AI 工具表述 |
| [wechat-article-writing](wechat-article-writing/SKILL.md) | 程序员梦哥公众号案例策划、正文写作和定向改稿，检查材料与判断来路，优化中文句序和段落推进，保留真实感受、实测与商单边界；按正文具体动作、成果与变化选择标题结构，交付前实测正文至少2500字；文末使用用户确认的梦哥简介 |
| [gzh-topic-planning](gzh-topic-planning/SKILL.md) | 从六类可追溯来源为AI实测公众号选题，结合账号历史比较至多3个候选，推荐最小实测任务；不设爆款分数门槛 |

## 公众号封面

`gzh-webchat-cover` 从标题中提取对象、动作、成果与情绪，将长标题压缩成一个可视化命题。它根据题材在作品场景、产品科技、功能对比、教程、行业判断和机制图解之间选择画面模式。

- 默认生成 `900 × 383` 横版 PNG。
- 先生成无字背景，再用脚本叠加清晰中文，避免生成模型写错字。
- 附带 12 张参考封面、标题映射和风格 DNA。
- 只呈现正文能够支撑的完成度，不把“尝试”画成“已经量产”。

在 Codex 中调用：

```text
$gzh-webchat-cover 根据文章标题和正文要点生成公众号横版封面
```

## 公众号排版

默认使用「晴蓝手记」：白底黑字、大号浅蓝斜体章节编号、居中黑色小节标题、浅蓝行内高亮。晴蓝手记自动给二级标题编号，`==文字==` 控制高亮，普通加粗保持黑色粗体；也支持「雾蓝气泡」（四芒星标题、浅蓝底虚线卡片）、「青山绿水」与绿色「薄荷气泡」。[主题说明](md-wechat-layout/references/blue-journal.md)。

- 解析 Obsidian 本地图片，内嵌附件，统一小圆角和柔和阴影。
- 围栏代码使用浅色浏览器窗口；预览限高并滚动，复制时保留完整内容。
- 默认将链接和行内代码转换为显示文字，不新增参考资料。
- 晴蓝手记使用微信系统字体栈，默认15px字号、25.5px行高（1.7倍）、1px字距，亮天蓝编号配浅蓝高亮，最后一节自动为较小的END（默认56.25px，数字编号67.5px）；图片恢复原比例自适应，完整宽度外框内左右各留32px固定间距，需微信重贴确认；提示词及代码窗口使用浅蓝标题栏。
- 保留原 Markdown 文件；兼容输出可能扩大强调范围。

### 安装

需要 Node.js 18+。将 `md-wechat-layout` 文件夹复制到 `~/.codex/skills/`（Windows 通常是 `%USERPROFILE%\.codex\skills\`），在技能目录运行：

```sh
npm ci
```

### 在 Codex 中调用

```text
$md-wechat-layout 给 /你的路径/文章.md 做公众号排版
```

不声明主题时使用「晴蓝手记」（别名「洛洛蓝」），也可以明确指定「雾蓝气泡」、「青山绿水」或「薄荷气泡」。

### 命令行使用

在仓库根目录运行：

```sh
node md-wechat-layout/scripts/render.mjs "文章.md" --vault "Obsidian库路径" --out "输出目录"
node md-wechat-layout/scripts/render.mjs "文章.md" --theme "薄荷气泡" --vault "Obsidian库路径" --out "输出目录"
node md-wechat-layout/scripts/render.mjs "文章.md" --theme "晴蓝手记" --vault "Obsidian库路径" --out "输出目录"
```

输出 `.preview.html`、`.wechat.html` 和 `.report.json`。打开预览，点击「复制公众号排版」，粘贴到公众号草稿正文。复制 HTML 源码文本无法获得富文本排版。

微信粘贴效果需要实际检查，本地预览或结构检测通过不代表微信验收通过。图片转存失败时，请在公众号后台上传替换。本技能不自动保存草稿或发布。

### 测试

安装依赖后运行：

```sh
npm --prefix md-wechat-layout test
```

## 来源与许可证

公众号渲染器基于 [md-wechat](https://github.com/laogou717/md-wechat)。上游 MIT 许可证完整保留于 [LICENSE](md-wechat-layout/assets/upstream/LICENSE)，版本和适配说明见 [上游来源](md-wechat-layout/references/upstream.md)。
