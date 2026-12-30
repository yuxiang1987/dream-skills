# 封面风格 DNA（题材自适应 + 单命题隐喻）

## 核心原则

1. **画面纯净，题材驱动**：不强塞固定人物、角标或印章，按当期文章题材自由切换底色、介质与字体气质，避免信息流审美疲劳。
2. **一图一命题**：每张封面只讲一个核心视觉隐喻，文字与主体之间有明确呼应，绝不堆砌杂乱元素。
3. **高反差可读性**：文字区必须干净、低干扰，在手机订阅号列表缩略图尺寸下依然一眼看清。

## 5 档题材视觉路由

| 题材类型 | 推荐版式 | 背景与配色 | 视觉主体介质 | 字体气质 |
| --- | --- | --- | --- | --- |
| 模型发布 / 横评对比 / AI 视频工具 | 左文右图（重磅 KV 可居中） | 深色科技/黑金/深蓝底 + 白字 + 明黄/青蓝重点词 | 写实人像、电影感 AI 场景、或 3D 科技实物 | 厚重正体粗黑体，双色反差 |
| 个人整活 / 趣味实操（「我让 AI 做了 X」） | 左文右图 | 高饱和亮黄平底（`#FACC15`）+ 纯黑粗字 + 黑底白字反白条 | 3D 可爱拟人小机器人/小动物，或 2D 粗线扁平漫画 | 微倾斜粗黑体 / 圆润大字，局部放大数字 |
| API 路由 / 自动化工作流 / 办公工具 / 画质对比 | 左文右图 | 干净浅白、柔灰或暖米色棚拍底 + 纯黑字 + 晴蓝/紫/青重点词 | 3D 实物隐喻（钥匙串、放映机、文件夹、名画改造） | 利落正体黑体，干净克制 |
| 编程工具 / 多模型 Agent 实战 | 左文右图 或 居中上下 | 深蓝/炭黑科技渐变底 + 干净白字 | 悬浮产品 UI 卡片、模型下拉菜单、输入框与作品扇形卡片 | 简洁现代无衬线体 |
| 纯视觉惊艳 AI 视频/生图作品秀 | 居中全幅（可无字） | 电影级全幅实景光影 | 高完成度单帧作品画面居中展示 | 无字或极简 1 行品牌大字 |

## 封面文字规范（生图模型直出，字体不固定）

- **字数**：1–2 行，总计 5–13 个汉字（英文产品名算 1–2 个短词），禁止长段落或小字密排。
- **字体随题材多变（禁止锁死单一黑体）**：文字字形必须和画面情绪、底色介质融为一体，按需从以下字形中挑选或组合：
  - **厚重正体粗黑体**：用于模型横评、行业判断、严肃实测（稳重、权威、高对比）；
  - **动感微倾粗体 / 笔刷手写展示体**：用于「神级玩法」「大白话直出」「我让 AI 干了 X」等强钩子、高能量整活题材，可搭配轻微上扬倾斜、手绘强调下划线或局部放大数字；
  - **黑底反白条 / 彩色标签块**：用于突出核心动作词或身份词（如 `拉进工作群`、`实测`），增强视觉节奏；
  - **粗描边白字**：用于明亮户外、插画或复杂实景底，用厚重深色描边拉高可读性；
  - **宽体科幻 / 极简现代无衬线体**：用于重磅新品发布 KV 或编程/Agent 产品界面展示。
- **层级**：双色区分「主题背景词」与「唯一钩子词」（例如：白字 `AI 视频模型` + 明黄 `怎么选？`；黑字 `一个` + 蓝/紫高亮 `API Key` + 黑字 `调用三款模型`）。
- **1:1 裁切意识**：在 900×383 画布中，居中 383×383 区域（横向约占中间 42%）是分享卡片和部分信息流缩略图的裁切范围。若需要强兼容 1:1 裁切，可采用居中版式或适当向中收紧文字与主体边距。

## 生图提示词组装模板

```text
Create a high-impact horizontal WeChat Official Account article cover (wide 2.35:1 composition on a 16:9 canvas safe for center vertical crop).

Layout & Composition:
{Left text + right single visual subject / Full-bleed centered KV}.
Keep the layout clean, balanced, and uncluttered across the entire frame.

Background & Lighting:
{按 5 档题材填写底色与光线，例如：Deep charcoal-navy studio backdrop with subtle amber rim light / High-saturation flat vivid yellow (#FACC15) background / Clean warm ivory minimal studio backdrop}

Visual Subject (Single Metaphor):
{一个清晰、具体的单命题视觉主体描述，如：A glossy 3D metallic keyring holding one glowing sky-blue key and three colored tags labeled...}

Integrated Chinese Cover Typography (adapt font style to match scene mood — do NOT reuse one generic font):
Render crisp, typo-free Simplified Chinese headline text naturally integrated into the {left clean area / upper center}. Choose the most fitting typography treatment for this topic (e.g., heavy upright bold sans / dynamic tilted brush-display lettering / bold italic with black highlight bar / white bold text with heavy dark outline / sleek futuristic wide sans):
Line 1: "{第1行文字}" ({颜色与具体字形/装饰})
Line 2: "{第2行文字}" ({强调色与具体字形/装饰})

Strict Constraints:
- Crisp, accurate Simplified Chinese characters with zero gibberish or malformed strokes.
- High figure-ground contrast, instantly readable at mobile thumbnail size.
- Do NOT draw any corner ribbon, circular stamp, logo badge, or watermark anywhere on the image.
- Keep the central square region visually complete and balanced.
```
