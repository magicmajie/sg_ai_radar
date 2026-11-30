# Singapore AI Radar — Completion Report

## 第 1 次执行

### 1. 基本信息
- 期刊：2026-11-30；公开范围：2026-11-30 至 2026-12-13；采集范围：2026-11-30 至 2026-12-29。
- DATA_SPEC v1.4、IMAGE_SPEC v1.0、PERSONAL_REPORT_SPEC v1.0（本轮读取 main）。
- 执行状态：partial；期刊状态：draft。已有发布期刊不改。

### 2. 采集结果
- 采集范围内原有 16 个活动文件，均打开官方报名页复访；本轮新建 5 个、更新 16 个既有文件。范围内现有 21 个活动（公开期刊 18 个：技术 9、创业社群 9；新增 4 个在公开范围，1 个在其后）。
- 发现并列明的候选至少 36 项（含上述21场及下表15条；目录搜索未穷尽，因此不宣称为全量候选数）。不设强制收录配额。
- 新建：2026-12-05-practical-ai-session、2026-12-10-ai-on-the-line、2026-12-12-ai-networking-event、2026-12-12-claude-ai-work-business、2026-12-22-div0-aisq-workshop。
- 去重：枚举 events/2026 文件并按报名链接、日期时间、标题、组织方对照；AI Networking Event 的两个 Meetup 页面指向同一活动，只建一个文件。此前工程侧提交 453dc27 已补活动，复用原 ID；无合并或删除。
- 状态：Conscious Builder、Women who AI 由 open 改 waitlist；AI Tinkerers、Lovable 由 full 改 waitlist。Devin 主办方改为 Devin Singapore Community、地点 SGInnovate；Grok 主办方核实；JustBuildLah、Daytona 的地点按报名后公布处理。
- 仍有待核实字段：Devin、AI Salon、AI On The Line、AI Networking、Claude、Div0 的费用；部分活动语言未知。AI Tinkerers Luma 报名页日期沿用 12-03，而主办方另一页面正文有 12-16，已添加注意事项。工程侧此前核实的日期未因本轮文本抓取缺时间栏而改写。

### 3. 未收录候选及原因

| 日期线索 | 活动 | 线索链接 | 类别及原因 |
|---|---|---|---|
| 12-01 | Open Weight AI Models | https://luma.com/oldmvewn | 已核实，不符合：正文月份与日期线索冲突；无法确定开始时间 |
| 12-01 | Paper Club | https://luma.com/4l1jvkqn | 未完成核实：官方页已打开，当前抓取无时间栏 |
| 12-01 | NVIDIA training | https://www.sginnovate.com/events | 已核实，不符合：官方活动在吉隆坡 |
| 12-01 | CyberSG 活动 | https://www.sginnovate.com/events | 已核实，不符合：官方议程以网络安全为主，AI 非核心 |
| 12-03 | Ads & AI | https://luma.com/4eur90um | 未完成核实：官方页已打开，正文可读，抓取缺日期栏 |
| 12-03 | TestingMind summit | https://www.testingmind.com/ | 已核实，不符合：官方宣布延期，未定新日期 |
| 12-03 | Morning Pitch | https://www.sginnovate.com/events | 已核实，不符合：泛融资路演，AI 仅为部分内容 |
| 12-05 | AumOS retrieval workflow | https://www.meetup.com/aumos-singapore-ai-builders-open-source/events/317480811/ | 未完成核实：在线活动开始时间显示为浏览器时区，尚未独立确认新加坡时区 |
| 12-08 | AI & Robotics Demo Night | https://luma.com/iue679ne | 未完成核实：旧官方链接无法打开（404） |
| 12-08 | Qoder Beyond Coding AI Hackathon | https://luma.com/Qoderhack | 未完成核实：官方议程有时间但无可读开始日期 |
| 12-09 | Voice AI for banking | https://luma.com/voy16yle | 未完成核实：活动链接返回404 |
| 12-14 | Div0 EOY | https://www.meetup.com/div0_sg/ | 已核实，不符合：议题主要为 OT/网络安全，非 AI 核心 |
| 12-16–23 | The AI-Augmented Leader | https://www.eventbrite.hk/e/the-ai-augmented-leader-tickets-2004807058881 | 未完成核实：日期跨度及实际授课日程待确认 |
| 12-17 | AI Tech & Startup Night Singapore | https://www.eventbrite.sg/ | 已核实，不符合：Eventbrite 标题与正文地点（Dubai）不一致，另一个页面的日期亦不同 |
| 12-18 | Vibe Coders Christmas Jam | https://luma.com/xmasbase44 | 未完成核实：官方页面正文可读，抓取无日期栏 |

上期候选中已由工程侧补入的活动不重复创建；11月27日至29日活动已经超出本期范围；12月31日倒数派对也超出本轮30天范围。Practical AI 同页提及12月12日、19日课程，未获得单场独立报名信息，暂不重复建档。其余平台和社群日历未穷尽。已打开但抓取关键字段不全者仍归为未完成核实，非不符合标准。尝试利用 Luma HTML __NEXT_DATA__ / 日历 API：本地网络解析失败，网页读取未返回原始 script；未声称已解析 UTC 元数据。下一轮先补上述候选。

### 4. 交付物
- 活动 Markdown 新建5、既有更新16，已提交 main。
- issue.md 1 份，已提交 draft；精选4组 card 字段，沿用活动数据。
- PNG 11 张，生成并 ZIP 交付；仓库正式图尚未上传（0/11）。按工程侧约定，不再反复测试跨工具二进制传输，直接由工程侧下载 ZIP 并提交。
- ZIP 含 issue.md、11张独立 PNG、field-audit.json，完整性测试通过。个人报告仅在任务回复中交付。

### 5. GitHub 提交结果
| 文件/操作 | commit |
|---|---|
| AI Power Users 复访 | bdf840a4cc35c14c5da78d731bec8dc65b4e13d5 |
| Conscious Builder | b0e2bd4f334d9caf1f0d180224545fbd0f329b04 |
| Devin | 80e287e6f4c9dfdcf215c4eb38d48457731b274a |
| Knowing When Not to Use AI | a6a8c86503b553d588a79ff3b5b51ff895f42a8e |
| Safety Symposium | 74b07f1fa44927dc6c0d4639bbb54489c65f5878 |
| AI Tinkerers | 442b34d2e258e103ca742b6b1d817d786dd6ce14 |
| Grok | 004b9f682405f8de02f42c8693ef6894fbcfe16e |
| B71 | 8acbc5790118b1f724f45b008850f9f9fe449fb4 |
| Side Quest | ebe937a75369ca0b4c40cc462b71be8a3c970ed0 |
| Lovable | 83e0c42bf6891e3b729917bedde82496a75ee01c |
| JustBuildLah | 443b3b81bfbfa833405ba43d1cd9f20c3a3b330a |
| AI Salon | 69183e7dfdee53a03375e27ddcfb5c5390e843b5 |
| NUS Governance | aa21ef989b7e9d13a401103d3495fc3803e5da6d |
| Women who AI | 184952c9e817300b5c9b392068861d09d59c64da |
| Hermes | 6eed931ed7c68ba8a2ddfd958b8b7d1cddad11fa |
| Daytona | 7f6721d3f7c4393574a5d77b03610c39571d3527 |
| AI On The Line 新建 | 627e0af8713d0b82ae7d9296bc1308324990ddc5 |
| AI Networking 新建 | f2804f19b18aeb2b1d6bbf0db6a77bc3a7e906a9 |
| Claude workshop 新建 | d59325b23ca162c110afe29086b6e0be32f8408c |
| Div0 AISQ 新建 | 26006011a8ce5a1b8cfc7a3c2aed9f7ae4e84670 |
| Practical AI 新建 | ab810356d18e747d83ecfde157b85e24d4c6d11e |
| Power Users 短标签 | e4a2d0d7cf9ea2fe4646f1ad40beb35eeca026a4 |
| Devin 备注及标签 | 60f42c47ed32876bc48fac1faa6701953d48c04e |
| Tinkerers 日期说明 | f0de5d2be00f44cb6da5964c0bdf426a3470bb8f |
| Grok 去冗余时间字段 | 93ae453e3a6d8664a6dc512b4039f230479cd801 |
| Women who AI 备注 | b89f8c81efdaef4b8f606c7e2a5476f46ba09f8a |
| Div0 官方标题 | b88b7569aa1339b0a3529621559baf2264b8b59a |
| 期刊 draft | 8fb8540d3c87f29078336b0671e63b938afc23ca |

### 6. 图片生成与自查
- 程序几何背景，无 AI 生图；Pillow 以思源黑体程序排版；数据从提交后读回的活动字段转为本地 JSON 再渲染，非让生图模型写文字。
- 逐字段映射：组织方 organizer.name → 组织方（building-2）；日期 start → 日期/星期（calendar-days）；时间 start/end → 时间（clock）；venue.name/address/tba → 地点两行或报名通过后公布（map-pin）；price.type/note → 费用（banknote）；registration.note/status → 报名（ticket）；card.audience/theme/highlights → 正文三栏；labels → 列表短标签。SVG 使用六类对应线条图形。
- 11张图均为独立1080×1440 PNG、sRGB；序号连续，ZIP 与 issue.images 完全一致。技术列表6+3、创业列表5+4（长主办方需要额外空间）。所有18场恰好各列一次。4张详情卡对应 featured 顺序。
- 程序生成54条字段核对记录（18条列表、24条详情信息、12条正文），与读回数据比对；已检查页面边界、卡片高度、PNG 可读性、ZIP 完整性，查看全部11张缩略预览。无明显重叠、乱码或截断；仍需工程侧逐张原尺寸核查。AI Salon 费用显示待核实，Grok 地点显示报名通过后公布。未使用个人评分、虚构人物、主办方海报、Logo。
- 事实字段从 JSON 取值，星期/分类数量/排序计算；日期范围按 issue 固定14天。最低字号22，安全边距56。未使用 AI 背景是对推荐混合生成方式的简化，不影响事实核对。

### 7. 异常与规范偏差
- Luma 原始 HTML 和日历接口未能成功获取；本轮部分既有活动仅复核可读正文及报名状态，保留工程侧先前确认的开始/结束日期，并不宣称本轮独立重新解析所有时间栏。
- GitHub 图片传输已知限制，本次按约定走 ZIP，未调用正式 PNG 上传接口，无新的接口错误原文。期刊不发布。
- 小红书固定主页本轮未能读取，不推断无更新。搜索覆盖多个来源但未完成所有日历逐页穷尽。

### 8. 工程侧待办
1. 下载 ZIP，核对字段、日期及状态，尤其 AI Tinkerers 两页日期不一致；如有修改，重新同步图片及期刊。
2. 上传 11 张 PNG 至 issues/2026-11-30/images/，自动检查与视觉验收通过后决定发布。
3. 协助处理 Luma 缺时间栏的未核实候选；费用与语言按官方页补足。
4. 群消息使用 https://radar.aiyosg.com/ 。

### 9. 隐私检查
未向公开仓库提交个人报告、个人相关度评分、私人行程、私人联系方式、密钥或主办方原海报。


## 第 2 次执行

- 数据基准：main，包含 b612e30；20 场（技术 10、创业社群 10），新增 Paper Club、Ads & AI 已由工程侧提交。本轮不修改活动文件或 issue.md，不重新采集。
- 图片：基于已验收的原版图片及字段记录更新全部 11 张交付文件；封面数量改为 20，移除主题区域横线；概览改为 10+10；列表重新排版，文字垂直居中，优先非空 display_title；AI Tinkerers 为 12 月 3 日；AI Salon 费用改为免费。长组织方使用加高卡片保留完整名称。未变化的详情及重点页保留原版内容。
- 自查：11 张 PNG 均为 1080×1440，文件名与 issue.md images 清单一致，ZIP 完整性测试通过；字段记录随 ZIP 提供。尚未完成本轮全部页面的原尺寸视觉验收，交工程侧复核。
- 交付：sg-ai-radar-2026-11-30-v2.zip，图片由工程侧上传；期刊状态 draft 不变。未提交个人报告或私人信息。
