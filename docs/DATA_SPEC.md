# Singapore AI Radar 数据采集与提交规范

> 本文档写给负责采集活动信息的 AI 助手（ChatGPT）。请完整阅读后再往仓库提交内容。
> 版本：v1.6（2026-12-07）。v1.6 起图片由自动化按数据生成，你不再生成或提交图片，只在 `issue.md` 里写图片文字 `image_text`（见 3.2、3.6）。v1.5 新增自动核实和自动上线，见第 5 节和 5.1。三方协作以仓库 main 分支上的最新规范为准，不依赖任何一方保存的历史对话。
>
> 相关规范：[IMAGE_SPEC.md](IMAGE_SPEC.md)（生图）· [PERSONAL_REPORT_SPEC.md](PERSONAL_REPORT_SPEC.md)（个人活动报告）

## 0. 项目背景（你需要知道的）

Singapore AI Radar 收集新加坡的 AI 活动信息（Meetup、Workshop、黑客松、讲座、大会等），每期整理成一篇小红书笔记（一组图 + 正文），同时发到小红书群和网站上。

- **你（ChatGPT）负责内容**：采集活动、核实信息、整理成结构化数据、写中文介绍和每期文案（包括图片上的几段概括文字 `image_text` 和精选活动的 `card.*`），提交到仓库。**图片不再由你生成**；另外每周生成一份个人活动报告（**不提交到本仓库**，见 [PERSONAL_REPORT_SPEC.md](PERSONAL_REPORT_SPEC.md)）。
- **自动化（GitHub Actions）负责核实和上线**：你每次推送后几分钟内，自动读取 Luma、Meetup、Eventbrite 官方页面，修正活动的时间、费用、报名状态和是否需审核；按修正后的数据自动生成最新一期的全部图片；最新一期数据检查通过后自动在网站上线；自动生成小红书素材包；结果写进 `checks/report.md`。见 5.1。
- **工程侧（Claude）负责维护**：维护网站、规范文档和自动化，处理自动化解决不了的问题。
- **项目负责人**：需求决策、最终审核，发布小红书笔记和群消息。

你提交的数据会**直接出现在网站上**，图片里的信息也要和数据一致，准确比数量重要。

---

## 1. 仓库结构

```
sg_ai_radar/
├── events/                    # ✅ 你写：每个活动一个文件
│   └── 2026/
│       └── 2026-12-08-ai-robotics-demo-night.md
├── issues/                    # ✅ 你写：每期一个文件夹
│   └── 2026-11-26/
│       ├── issue.md           # 本期范围、精选活动、文案
│       ├── images/            # ⛔ 自动生成：本期图片，每页一张（见 3.6）
│       ├── completion-report.md # ✅ 你写：本次执行的完成报告（见 3.7）
│       └── publish/           # ⛔ 自动生成：可直接发布的素材包
├── assets/
│   └── backgrounds/           # 📖 只读：暂不使用（图片由程序排版生成）
├── checks/
│   └── report.md              # 📖 只读：自动检查报告，每次推送后自动更新（见 5.1）
├── docs/                      # 📖 只读：规范文档和示例
│   ├── DATA_SPEC.md           # 本文：数据规范
│   ├── IMAGE_SPEC.md          # 生图规范
│   ├── PERSONAL_REPORT_SPEC.md # 个人报告规范
│   └── examples/
└── site/ 、 scripts/ 、 .github/   # ⛔ 不要改：网站、自动化
```

**你可以写入的位置只有两处**：
1. `events/`
2. `issues/<发布日期>/` 下的 `issue.md` 和 `completion-report.md`

`images/`、`publish/` 以及其他目录不要新建、修改或删除文件。**个人活动报告不得提交到本仓库的任何位置**（本仓库是公开的）。

---

## 2. 活动文件（events/）

### 2.1 文件位置与命名

- 路径：`events/<年份>/<开始日期>-<slug>.md`
- 例：`events/2026/2026-12-08-ai-robotics-demo-night.md`
- `slug`：小写英文字母、数字和连字符 `-`，3–6 个词，从活动英文标题提取；不用中文、空格、下划线。
- 同一天 slug 重复时，末尾加主办方简称区分，如 `...-meetup-aws`。
- **年份目录按活动开始日期**，不按采集日期。

### 2.2 文件格式

开头 `---` 之间是 **YAML 字段**，之后是 **中文正文**。

```markdown
---
id: 2026-12-08-ai-robotics-demo-night
title: AI & Robotics Demo Night
display_title: ""
subtitle: ""
category: tech
status: open
start: 2026-12-08T18:30:00+08:00
end: 2026-12-08T20:30:00+08:00
doors_open: ""
format: offline
venue:
  name: National Library, Level 7
  address: 100 Victoria Street, Singapore
  area: Central
  tba: false
organizer:
  name: Menlo Research
  url: https://example.com
partners: []
event_type: demo-day
topics: [robotics, ai-product]
labels: [Demo, 机器人]
language: en
price:
  type: free
  note: ""
registration:
  url: https://lu.ma/example
  platform: luma
  requires_approval: false
  note: 需通过活动页面登记
card:
  audience: 构建 AI 产品、机器人原型或相关研究项目的开发者
  theme: AI 产品、机器人、应用原型与研究项目展示
  highlights: Networking + 闪电演讲与项目 Demo
unverified: []
source_url: https://lu.ma/example
verified_at: 2026-11-26
---

## 简介
2–3 句中文介绍……

## 推荐理由
适合谁、为什么值得去……

## 注意事项
（可选）需要审核、带证件、名额少等。
```

### 2.3 字段说明

**必填字段**：

| 字段 | 说明 | 格式 / 可选值 |
|---|---|---|
| `id` | 与文件名一致（不含 `.md`） | 字符串 |
| `title` | 活动**原始标题**，照抄官方页面，不翻译 | 字符串 |
| `category` | 大类，决定出现在哪一页 | `tech` 技术与开发 / `community` 创业与社群 |
| `status` | 报名状态 | `open` 可报名 / `waitlist` 候补 / `full` 已满 / `closed` 已截止 / `cancelled` 已取消 / `postponed` 延期 / `unknown` 无法确认 |
| `start` | 开始时间 | ISO 8601，**必须带 `+08:00`**（新加坡时间） |
| `format` | 形式 | `offline` 线下 / `online` 线上 / `hybrid` 线上线下 |
| `organizer.name` | **主办方**（负责组织活动的机构/社群），图片上显示的就是这个 | 字符串；联合主办时用 ` × ` 连接，如 `AINight × SQ Collective`。赞助方、场地方不写在这里，写在 `partners` |
| `event_type` | 活动类型 | 见 2.4 |
| `topics` | 主题，1–3 个 | 见 2.4，用于网站筛选 |
| `labels` | 短标签，1–2 个，与图片列表页右侧的标签一致；网站和群消息也会用 | 每个 ≤ 8 个字符，如 `[Agent, 调试]`、`[AI Coding]`、`[社区, 交流]` |
| `language` | 活动语言 | `en` / `zh` / `mixed` / `unknown` 无法确认 |
| `price.type` | 费用 | `free` / `paid` / `unknown` |
| `registration.url` | **官方报名链接**（必须能打开）。活动页在 Meetup/Luma 等平台、但要求去外部网站报名时，填官方活动页，见 4.3 第 6 条 | URL |
| `registration.platform` | 报名平台 | `luma` / `meetup` / `eventbrite` / `peatix` / `website` / `other` |
| `source_url` | 你从哪里看到这条信息 | URL（可以和报名链接相同） |
| `verified_at` | 你**最后一次打开官方页面核对**的日期 | `YYYY-MM-DD` |

**条件必填**：

| 字段 | 什么时候必填 |
|---|---|
| `venue.name`、`venue.address` | `format` 是 `offline` 或 `hybrid` 时。`venue.name` 是图片上显示的地点名，`venue.address` 是完整地址。**官方说明地址在报名通过后才公布时**：`venue.tba: true`，`venue.name` 和 `venue.address` 留空 `""`，`venue.area` 能确定就填 |
| `venue.area` | 线下活动尽量填：`CBD` / `Central` / `West` / `East` / `North` / `North-East` / `One-North` |
| `price.note` | `paid` 时写金额，如 `SGD 25；学生 SGD 10`；`free` 但有附加说明时也写，如 `饮品自费` |
| `card.audience`、`card.theme`、`card.highlights` | 该活动被列为本期**精选**（有单独的详情卡图片）时。内容与详情卡上的“目标参与人群 / 主要交流主题 / 活动形式与亮点”一致，网站详情页也会显示。每项一句话，≤ 30 个字 |

**选填字段**（拿不准就不写，不要猜）：

| 字段 | 说明 |
|---|---|
| `display_title` | 图片上用的标题。官方标题太长（超过 40 个字符）时，写一个忠于原意的缩短版，如去掉年份、届数等。`title` 始终保留官方原文 |
| `subtitle` | 副标题，显示在详情卡标题下方，如 `The Mega AI Year-End Party`、`Mingle and/or Code` |
| `end` | 结束时间，格式同 `start` |
| `doors_open` | 入场时间，和正式开始时间不同时填，格式同 `start`。例如 18:00 入场交流、18:30 正式开始，则 `doors_open` 是 18:00，`start` 是 18:30 |
| `venue.tba` | 地址报名通过后才公布时填 `true`，图片和网站显示“报名通过后公布” |
| `partners` | 联合主办以外的合作方，列表，每项 `{name: ..., role: ...}`，`role` 取 `sponsor` 赞助方 / `venue` 场地方 / `community` 合作社区。只在网站显示，图片不显示 |
| `organizer.url` | 主办方主页 |
| `registration.requires_approval` | 报名需审核时填 `true` |
| `registration.note` | 报名方式说明，≤ 15 字，如 `需注册并通过审核`、`需通过活动页面登记` |
| `registration.deadline` | 报名截止日 `YYYY-MM-DD` |
| `audience` | 目标人群，**数组**，用于网站筛选：`developers` / `founders` / `students` / `researchers` / `product` / `business` / `investors` / `general`。注意 `card.audience` 是一句中文**字符串**，两者不同 |
| `level` | 难度：`beginner` / `intermediate` / `advanced` / `all` |
| `speakers` | 主讲人，只写**公开页面上的**姓名和头衔，如 `["Jane Tan, ML Lead @ Grab"]` |
| `unverified` | 尚未核实的字段名列表，见 4.3 |
| `merged_from` | 合并重复文件后，被删除文件的 `id` 列表，如 `["2026-12-07-mega-ai-year-end-party"]`。网站据此把旧链接跳转到本文件，见 6.1 |

### 2.4 固定取值表

**`event_type`**（选一个）：
`meetup` 聚会 · `talk` 讲座 · `workshop` 动手工作坊 · `hackathon` 黑客松 · `conference` 大会 · `networking` 社交/派对 · `demo-day` Demo Night/路演 · `course` 课程 · `other`

**`topics`**（选 1–3 个）：
`llm` 大模型 · `agents` 智能体/Agent Harness · `rag` 检索增强 · `open-models` 开源模型 · `genai` 生成式 AI（泛） · `ml` 机器学习 · `data` 数据工程/数据库 · `cv` 计算机视觉 · `robotics` 机器人/Physical AI · `ai-coding` AI 编程工具 · `ai-product` AI 产品 · `ai-startup` 创业/融资 · `ai-business` 企业应用/商业化 · `ai-policy` 政策/治理/伦理 · `ai-career` 求职/职业发展 · `community` 社区交流 · `other`

**`category` 怎么选**：活动主要内容是技术分享、动手开发、工程实践 → `tech`；主要是创业交流、社交、社区聚会、商业应用 → `community`。拿不准时看主办方定位。

需要新的取值时，不要自己发明，在本期 `issue.md` 的“给工程侧的备注”里提出来。

### 2.5 正文写法

- **简介**（必写）：2–3 句，说清楚活动是什么、有什么环节。用自己的话写，**不要大段照搬官网原文**。
- **推荐理由**（必写）：1–2 句，站在“新加坡华人 AI 从业者/学习者”的角度，说明适合谁、为什么值得去。
- **注意事项**（选写）：需审核、要带 IC/护照、名额很少、需提前到场、仅限学生等。
- 语气简洁实用，不写营销腔。

正文用于网站详情页。

---

## 3. 每期文件（issues/）

### 3.1 位置与命名

- 文件夹：`issues/<发布日期>/`，如 `issues/2026-11-30/`
- 主文件：`issue.md`
- 图片：`images/`，自动生成（见 3.6）
- 完成报告：`completion-report.md`（见 3.7）
- **每周一出一期**，发布日期就是当周周一。
- 默认覆盖**从本周一起的 14 天**（周一到下下周日），即 `period_end = publish_date + 13 天`。相邻两期会有一周重叠，这是正常的，重叠的活动直接引用已有文件。
- 特殊情况（如节假日）可以调整范围，以 `period_start` / `period_end` 为准。

### 3.2 issue.md 格式

```markdown
---
id: 2026-11-26
status: draft
publish_date: 2026-11-26
period_start: 2026-11-26
period_end: 2026-12-09
xhs_title: 🇸🇬未来两周，12场AI活动整理
events:
  - 2026-11-26-clickhouse-agent-meetup
  - 2026-12-08-ai-robotics-demo-night
featured:
  - 2026-12-08-ai-robotics-demo-night
image_text:
  cover:
    - Agent 工程与模型推理
    - AI 编程与机器人
    - 创业交流与年终聚会
  overview_tech:
    - Agent 架构与部署
    - 本地及生产级推理
    - 机器人与 Demo
  overview_community:
    - AI 创业与融资
    - 年末社区交流
  focus_directions:
    - Agent 可靠性
    - 模型推理
    - 机器人
  focus_organizers:
    - Lorong AI
    - Menlo Research
  focus_tips:
    - 部分活动需要主办方审核
    - 动手活动建议携带电脑
    - 出发前确认活动时间及地址
images: []
---

## 小红书正文
（发布用的完整文案，见 3.4）

## 群消息
（发到小红书群的简短版本，见 3.5）

## 给工程侧的备注
（可选：需要新增的标签、数据疑问、图片说明等）
```

### 3.3 字段说明

| 字段 | 说明 |
|---|---|
| `status` | **你新建时一律写 `draft`**。数据检查通过后，自动化会改成 `published`，网站随即显示这一期。不要自己改成 `published` |
| `publish_date` | 发布日期，与文件夹名一致 |
| `period_start` / `period_end` | 本期覆盖的日期范围 |
| `xhs_title` | 小红书笔记标题，≤ 20 字 |
| `events` | 本期收录的全部活动 id，每个都必须在 `events/` 里有对应文件 |
| `featured` | 有单独详情卡的精选活动 id，按图片里的顺序。这些活动必须填写 `card.*` |
| `image_text` | 图片上的概括文字，见下表。**只写概括，不写事实**：日期、数量、组织方、地点、费用、状态都由程序从数据生成 |
| `images` | **自动维护**，新建时写 `images: []`。自动化生成图片后会改成实际文件名，你不要再改 |

`image_text` 的各项（都是字符串列表；没写的项由程序按活动主题自动生成，但效果不如你写的好，请尽量写全）：

| 键 | 用在 | 数量 / 长度 |
|---|---|---|
| `cover` | 封面的内容概括 | 3–4 条，每条 ≤ 14 字 |
| `overview_tech` | 概览页“技术与开发”的主题概括 | 3–5 条，每条 ≤ 14 字，只概括本期该类实际有的活动 |
| `overview_community` | 概览页“创业与社群”的主题概括 | 同上 |
| `focus_directions` | 重点关注页“值得关注的技术方向” | 3–6 个短词 |
| `focus_organizers` | 重点关注页“活跃的社区与组织” | 3–6 个，写本期活动 `organizer.name` 里出现的名字；不写则按出现次数自动选 |
| `focus_tips` | 重点关注页“报名及参与小贴士” | 3–4 条，每条 ≤ 20 字；不写则按本期数据自动生成 |

含 `:`、`#` 或以 `[`、`&` 开头的文字要加双引号。

### 3.4 小红书正文写法

参照这个结构：

```
整理了新加坡 11.26–12.9 的 AI 活动，一共 12 场，按日期排：
11.26（四）ClickHouse Agent Meetup
11.26（四）MLSG – Decisions & Harnesses
……
偏技术的可以看 Agent、AI Coding、机器人相关的几场；想认识创业者和社区的朋友，年底几场聚会比较合适。
组织方、地点、费用和报名方式见图。部分信息还在核实，报名状态可能变化，以活动页面为准。
#新加坡 #新加坡AI活动 #人工智能 #AI #新加坡生活
```

- 活动列表那几行可以留空，写 `【活动列表】` 占位，工程侧会自动按日期生成；你只需要写开头和结尾的个性化文字。
- 正文里**不放链接**。

### 3.5 群消息写法

群里的链接经常被屏蔽或点不开，所以：

- 同样可以用 `【活动列表】` 占位，工程侧自动生成，格式为 `12.08（二）AI & Robotics Demo Night｜Central｜免费`
- **整段只放一个网址**：网站首页 `https://radar.aiyosg.com/`
- 不要在群消息里逐条放报名链接

### 3.6 图片

**图片由 GitHub Actions 自动生成，你不再生成、上传或用 ZIP 交付图片。**

- 每次推送后（以及每天早上），自动化先按 5.1 核实并修正活动数据，再用 `scripts/render_images.py` 按**修正后的数据**生成最新一期的全部图片，提交到 `issues/<发布日期>/images/`，并把 `issue.md` 的 `images` 改成实际文件名。只有数据变化时才重新生成；过了发布日期就不再改动（小红书已经发出去了）。
- 图片上的事实信息（日期、星期、时间、组织方、地点、费用、报名状态、活动数量、日期范围）全部来自活动文件和 `issue.md`。要改图片上的内容，就改数据：活动信息改活动文件；标题用 `display_title`；概括文字改 `image_text`；精选卡正文改活动的 `card.*`。
- 页面组成：封面 → 概览 → 技术与开发一览（每页最多 8 场，放不下自动加续页 `list-tech-2`）→ 创业与社群一览 → 精选活动详情卡（按 `featured` 顺序）→ 本期重点关注。视觉规范见 [IMAGE_SPEC.md](IMAGE_SPEC.md)。
- 数据标了 `unverified` 的字段，图片上自动显示“待核实”。
- 生成失败（例如标题里有一个特别长、放不下的英文单词）时，`checks/report.md` 会写明原因，按提示改数据即可。

### 3.7 完成报告（completion-report.md）

每次执行定时任务都**必须**提交一份完成报告，作为交给工程侧的工作记录。**无论成功、部分完成还是失败都要写**；失败时也尽量提交，让工程侧知道是哪个环节出了问题，不用重新排查整个流程。

- 位置：`issues/<发布日期>/completion-report.md`，每期一份。同一期重跑时**在原文件末尾追加**一节“第 N 次执行”，不覆盖之前的记录。
- 这是公开的工程执行记录，**只写客观结果**：不写个人评分、推荐等级、行程或兴趣分析（这些只属于个人报告）。
- 内容按以下顺序，格式见 [examples/completion-report-example.md](examples/completion-report-example.md)：
  1. **基本信息**：期刊 id、覆盖范围、执行状态（`success` / `partial` / `failed`）、期刊状态（`draft` / `published`）、所用规范版本
  2. **采集结果**：候选数量、收录数量、新建和更新的活动文件数量、合并的重复文件（保留哪个、删除哪个）；数量和预期有差异时说明原因
  3. **未收录的候选活动**：每一条都要写活动名称、活动日期、线索来源（链接），并标明属于下面哪一类，只写客观原因，不写个人评价：
     - **已核实，不符合标准**：打开过官方页面，写明不符合哪一条（如“官方页面没有开始时间”“AI 不是核心主题”）
     - **未完成核实**：这次没来得及打开官方页面核对。**不能只写“核实尚未完成”**，要写明卡在哪一步（如“还没找到官方页面”“页面打不开”“时间不够”）。这类候选下次运行时必须优先补核实，见第 5 节第 3 步
  4. **交付物**：活动文件、精选卡字段、`issue.md`（含 `image_text`）各多少，分别是“已提交 / 未提交”
  5. **GitHub 提交结果**：成功的提交 hash；失败的写明是哪一步、错误信息原文
  6. **图片**：图片由自动化生成，这里只写 `checks/report.md` 里图片部分的状态（已生成 / 有问题及原因）
  7. **异常与规范偏差**：执行中遇到的问题、没有按规范做的地方及原因
  8. **需要工程侧或项目负责人处理的事项**
  9. **隐私检查**：确认没有提交个人报告、个人评分、私人行程或密钥
- 完成报告是最后一个提交，所以里面的提交 hash 不包括它自己。

---

## 4. 采集标准

### 4.1 收录范围

收录：
- 在新加坡举办的线下活动，或新加坡机构/社群主办的线上活动
- AI 是活动的**核心主题**，而不只是顺带提到
- 公众可以报名参加（免费或付费都可以）
- 开始时间在本期范围内

不收录：
- 纯产品推销 Webinar、只对内部员工或特定客户开放的活动
- 找不到任何官方页面的活动
- 已取消的活动（已收录的改 `status`，见第 6 节）

### 4.2 信息来源

主要信息源：OpenBuilder、SGInnovate、AI Singapore、Luma、Meetup、Eventbrite、Peatix、AI Tinkerers Singapore、Agentic Builders Collective、AI Power Users、Menlo Research、AI Builders、SQ Collective、Machine Learning Singapore、Lorong AI。

活动聚合网站和社交媒体（包括小红书）只作为发现线索，最终以**官方报名页面和主办方公告**为准，必须找到官方页面才能收录。

### 4.3 准确性规则（最重要）

1. **不编造**：拿不准的信息绝对不要猜，尤其是时间、地点、价格、主办方。
2. **允许“待核实”**：活动值得收录，但个别信息官方页面没写清楚时：
   - 把字段名加进 `unverified` 列表，如 `unverified: [price, organizer]`
   - **用明确的未知值，不填猜测值**：有 `unknown` 取值的字段直接用 `unknown`（`price.type`、`status`、`language`）；文字字段只写官方页面上确实出现的内容，没有就留空 `""`
   - 图片和网站上会显示“待核实”
   - 可以列入 `unverified` 的字段：`price`、`organizer`、`venue`、`end`、`doors_open`、`status`、`language`、`registration`
   - **`registration.url` 不能待核实**，拿不到就不收录
   - **`start` 原则上也不能待核实**。唯一的例外：报名页在 Luma、Meetup 或 Eventbrite 上，而你读不到页面上的时间栏（例如 Luma 读取失败）时，可以先按活动目录或聚合网站上的时间填 `start`（还有 `end`），并把 `start` 加进 `unverified`。自动化会在几分钟内从官方页面确认或更正，再把 `start` 从 `unverified` 删掉。确认之前，这场活动不会显示在网站上，也不能进入期刊（见 5.1）。其他平台的活动，`start` 拿不到就不收录
   - 地址报名后才公布不算待核实，用 `venue.tba: true`（见 2.3）
3. **时间统一新加坡时间**：官网是其他时区的，换算成 `+08:00`。
4. **官方页面前后矛盾时**（比如两处结束时间不同）：以报名页面上的活动信息栏为准，把该字段加进 `unverified`，在正文“注意事项”里写明矛盾之处。
5. **每次提交前重新打开官方页面核对**，更新 `verified_at`；之前待核实的信息确认后，从 `unverified` 里删掉。
6. **活动页和报名网站不在同一处时**：主办方在 Meetup、Luma 等平台发布了官方活动页，页面写明要去另一个网站报名（例如“Please register at https://…”）：
   - `registration.url` 填这个**官方活动页**，它算确定的报名链接，**不能**因为外部报名网站打不开或读不到内容就不收录
   - `registration.note` 写清楚，如 `需在 sisc.club 报名`
   - 在正文“注意事项”里写明外部报名网站的地址
   - 外部网站上的费用、名额等信息读不到时，按第 2 条列入 `unverified`

### 4.4 隐私和版权

仓库是**公开的**，所有内容任何人都能看到：

- 不写任何个人的手机号、私人邮箱、微信号；主办方只写机构名和官方网址。
- 主讲人只写公开页面上已有的姓名和头衔。
- 不要把主办方的海报原图存进仓库。
- 不要提交任何 API Key、Token、密码。

---

## 5. 每周流程（每周一上午 9:00，新加坡时间）

你的定时任务每周一 9:00 运行，按顺序做：

1. **读取最新规范**：从 GitHub main 分支读取本文、[IMAGE_SPEC.md](IMAGE_SPEC.md)、[PERSONAL_REPORT_SPEC.md](PERSONAL_REPORT_SPEC.md)，不依赖历史对话里的旧版本。
2. **更新已有活动**：找出 `events/` 里开始时间在未来的活动，重新打开官方页面核对，更新 `status`、`verified_at`，确认了的信息从 `unverified` 删掉；取消或延期的改 `status`。
3. **采集未来 30 天的活动**：统一搜索、核实、去重。
   - **先补上次没核实完的候选**：读取上一期 `completion-report.md` 里“未完成核实”的候选，开始日期还没过的，这次先核实。
   - **核实顺序按活动日期从近到远**：7 天内举行的候选优先，免得活动开始前来不及收录。
   - 核实是指**真正打开官方页面**对照第 4.1、4.3 节判断；没打开过的候选只能算“未完成核实”，不能当作“不符合标准”排除。
   - **建新文件之前先查重**（见 6.1），已有文件就更新原文件，不新建。
   - 符合第 4.1 节收录标准的，不管在不在本期 14 天内，都建活动文件（下周的期刊可以直接用）。
   - 不符合收录标准的线索（如找不到官方页面）**不建活动文件**，只写进个人报告的“待核实线索”。
4. **建本期**：新建 `issues/<本周一日期>/issue.md`，`events` 列出本周一起 14 天内所有未取消的活动（包括之前已经收录的）。
5. **写图片文字**：在 `issue.md` 里写 `image_text`（见 3.3），并确认精选活动都填了 `card.*`。**不生成图片**，图片由自动化生成。
6. **自查后提交**：按第 8 节清单检查，然后按第 7 节提交。顺序：先提交活动更新，再提交新活动，最后提交本期 `issue.md`（`status: draft`）。
7. **读取自动检查报告**：提交后等几分钟，重新读取 main 上的活动文件和 `checks/report.md`（见 5.1）。报告里列出的问题（如缺 `display_title`、开始时间还没核实、图片生成失败）修正后再提交；图片会按修正后的数据自动重新生成。
8. **提交完成报告**：按第 3.7 节写 `completion-report.md` 并提交。前面任何一步失败，也要写到这一步再停。
9. **生成个人活动报告**：按 [PERSONAL_REPORT_SPEC.md](PERSONAL_REPORT_SPEC.md)，覆盖未来 30 天。**不提交到本仓库**，目前在回复里交付。
10. **在回复里汇报**：
   - 公开指南：完成报告的摘要（执行状态、收录数量、提交是否成功），详情见完成报告文件
   - 个人报告全文

提交后的事情由自动化完成：核实活动、网站上线、生成素材包。项目负责人决定小红书的发布。

### 5.1 自动核实和自动上线（GitHub Actions）

你每次推送 `events/` 或 `issues/` 后，以及每天早上 7:00（新加坡时间），GitHub Actions 会自动运行，几分钟内完成：

1. **核实即将举行的活动**：报名页在 Luma、Meetup、Eventbrite 上的，读取官方页面上的结构化数据，**直接修正**活动文件里的 `start`、`end`、`status`（已满、候补、重新开放、取消、延期）、`price`（Luma、Eventbrite）、`registration.requires_approval`（Luma），从 `unverified` 里删掉已确认的字段，并把 `verified_at` 改成当天。同一活动既有免费票又有付费票（如自愿捐款）时，费用不自动修改。提交者显示为 `github-actions[bot]`，提交说明以 `auto:` 开头。
2. **上线最新一期**：最新一期 `issue.md` 的数据检查全部通过（活动文件都在、日期在本期范围内、没有取消或延期、开始时间都已核实、长标题有 `display_title`、正文和群消息符合 3.4、3.5）后，自动把 `status` 改为 `published`，网站显示这一期。
3. **生成图片**：按修正后的数据生成最新一期的全部图片（见 3.6），只在数据变化时重新生成。
4. **生成素材包**：数据和图片都齐全后，自动生成 `publish/` 里的小红书标题、正文和群消息。
5. **写检查报告** `checks/report.md`：列出最新一期的状态，以及还需要你处理的问题。**每次运行开始前都要读它**，按报告修正。

注意：
- 自动化只修正官方页面上写得清楚的字段，其他字段仍然要你按第 4.3 节核实。
- 自动化修正后，你本地读取的旧数据就过时了。写正文前，重新从 main 读取活动文件。
- 网站上线后，本期 `issue.md` 仍可以继续修正（例如补活动、改 `image_text`），直到下一期发布；网站和图片会自动更新。

---

## 6. 更新和维护

- **活动信息变了**：直接修改原文件，更新 `verified_at`。**不要新建重复文件**。
- **活动取消/延期**：`status` 改成 `cancelled` / `postponed`，**不要删除文件**。延期后有新日期时改 `start`/`end`，**`id` 和文件路径都不改**，即使延期到了另一年也一样。
- **报名满了**：改成 `full` 或 `waitlist`。
- **活动结束**：保留文件不动，网站会自动归档。
- **同一活动在多个平台都有**：只建一个文件，`registration.url` 用主办方主要使用的报名页面。
- **一个活动跨多期**：同一个文件可以被多个 `issue.md` 引用，不要复制。
- **往期期刊不再修改**：下一期发布后，之前各期的 `issue.md` 和 `images/` 就是当时的快照，不要再改。活动信息后来有变化时，只改活动文件；网站上活动详情页显示最新信息，往期页面会提示“信息以活动详情页为准”。

### 6.1 去重与合并

同一场活动只能有一个活动文件。连续几期都出现同一场活动是正常的（各期 `issue.md` 引用同一个 `id`），**不算重复**；同一场活动有两个活动文件才是重复。

**建新文件之前先查重**。在 `events/` 里找，满足任一条就是同一场活动，更新原文件，不新建：
1. 报名链接相同（忽略 `http/https`、`www.`、`lu.ma` 与 `luma.com` 的差别、`?` 后面的参数、末尾的 `/`）
2. 开始时间相同，标题相似
3. 同一天、同一组织方，标题相似

换了报名平台（如从 Meetup 换到 Luma）、改了标题、改了时间或延期，都还是原来那场活动，改原文件。

**工程侧自动检查**：每次推送后网站构建都会按上面三条查重。发现疑似重复时，网站只显示**较早提交的那个文件**，并在构建日志中给出警告；工程侧检查时会把需要合并的文件告诉你。也可以自己运行 `python3 scripts/duplicates.py` 检查。

**合并步骤**（这是唯一允许删除活动文件的情况）：
1. 保留较早提交的文件，**它的 `id` 和路径不变**。
2. 把重复文件里更新、更准确的信息合并进保留文件，更新 `verified_at`；两边冲突时以官方报名页为准，拿不准的列入 `unverified`。
3. 在保留文件里加上 `merged_from: [<重复文件的 id>]`，让旧链接继续跳转。
4. 删除重复文件。
5. 最新一期 `issue.md` 里如果引用了重复文件的 `id`，改成保留文件的 `id`。**往期期刊不改**，网站会自动跳转。
6. 提交说明写 `events: merge <重复 id> into <保留 id>`，并在完成报告的“采集结果”里记录。

如果判断两个文件其实是**不同的活动**（例如同一主办方同一天办了两场），不要合并，在完成报告的“需要处理的事项”里说明，工程侧会调整检查规则。

---

## 7. 提交方式

- 直接提交到 `main` 分支；如果你的工具只能开 Pull Request，就开 PR。
- 一次提交只做一件事，提交说明格式：

```
events: add 12 events for 2026-11-26
events: update status of 2026-12-08-ai-robotics-demo-night (full)
issue: publish 2026-11-26
events: merge 2026-12-07-mega-ai-year-end-party into 2026-12-07-ai-salon-year-end
report: completion report for 2026-11-26
fix: verify price of 2026-12-07-ai-salon-year-end
```

---

## 8. 提交前自查清单

- [ ] 文件放在 `events/<年份>/` 或 `issues/<发布日期>/` 下，文件名符合规则
- [ ] `id` 和文件名（或文件夹名）一致
- [ ] 新建的活动文件都按 6.1 查过重，没有和已有文件重复
- [ ] 上一期“未完成核实”的候选都补核实了；这次的未收录候选都标明了“已核实不符合”还是“未完成核实”，以及具体原因
- [ ] 所有必填字段都有；线下活动填了 `venue`（或 `venue.tba: true`）；收费活动填了 `price.note`
- [ ] 时间都带 `+08:00`
- [ ] `category`、`status`、`event_type`、`topics`、`language` 只用了固定取值
- [ ] `labels` 每个 ≤ 8 个字符
- [ ] 精选活动（`featured`）都填了 `card.audience` / `card.theme` / `card.highlights`
- [ ] 待核实的字段都列进了 `unverified`，用的是明确的未知值而不是猜测；报名链接是确定的；`start` 是确定的，或者属于 4.3 第 2 条的例外（Luma、Meetup、Eventbrite）并列进了 `unverified`
- [ ] 报名链接是官方页面；你打开核对过的活动，`verified_at` 是今天
- [ ] `issue.md` 里的每个活动 id 都有对应文件
- [ ] `issue.md` 新建时是 `status: draft`
- [ ] 已读取 `checks/report.md`，报告里的问题都处理了
- [ ] `issue.md` 写了 `image_text`，新建时 `images: []`；没有提交任何图片
- [ ] 正文和群消息里没有逐条报名链接，群消息只有一个网址
- [ ] 没有个人联系方式、没有密钥、没有别人的海报原图
- [ ] 已提交 `completion-report.md`，数量差异、未收录原因和失败环节都写清楚了
- [ ] 没有把个人活动报告或其中的评分、推荐等级写进本仓库
- [ ] YAML 格式正确：冒号后有空格；含 `:`、`#`、`&`、`[` 开头的文字用双引号括起来

完整示例见 `docs/examples/`。
