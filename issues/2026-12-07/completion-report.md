# 2026-12-07 完成报告

## 1. 基本信息
- 覆盖：2026-12-07 至 2026-12-20
- 执行状态：partial（图片以 ZIP 交付，候选采集未穷尽）
- 期刊状态：published（自动化上线，非人工改状态）
- DATA_SPEC v1.5 / IMAGE_SPEC v1.0

## 2. 采集结果
- 期刊 18 场，技术 11、创业社群 7。复用 9 场，新建 9 场；已有活动 3 个文件补 display_title（含 12-22 的 Div0）。
- 新建 Reliable Agents、LLM Inference、Claude Code 101、Tokenomics、Supabase、Replit、Robotic Foundation Models、Muse SG、Physical AI Hackathon。
- 自动检查已消除新活动 start 待核实标记，并更新费用、结束时间、报名审核信息。未合并或删除活动。
- 既有活动并未全部重新人工复核，部分 verified_at 保持原值。

## 3. 未收录候选
| 日期 | 活动 | 线索 | 原因 |
|---|---|---|---|
| 12-08 | AI & Robotics Demo Night | https://luma.com/iue679ne | 未完成核实：两种 Luma 域名均无法读取官方页 |
| 12-08 | Qoder Beyond Coding AI Hackathon | https://luma.com/Qoderhack | 未完成核实：本次未复访上期线索 |
| 12-09 | Voice AI for banking | https://luma.com/voy16yle | 未完成核实：本次未复访上期线索 |
| 12-16–23 | The AI-Augmented Leader | https://www.eventbrite.hk/e/the-ai-augmented-leader-tickets-2004807058881 | 未完成核实：本次未复访上期线索 |
| 日期待核实 | METIS: Ready-to-Integrate Agentic Evals | https://luma.com/nsm9gavz | 官方正文可读，未获得日期 |
| 12-10 | Octen After Hours: AI Builders Drinks | https://moments.community/events/singapore/venue/singapore | 未完成核实：未追踪官方页 |
| 12-11 | QwenWork × Hashmeta OPC Demo Day | https://moments.community/events/singapore/venue/singapore | 未完成核实：未追踪官方页 |
| 12-15 | AI Discovery Clinic | https://moments.community/events/singapore/venue/singapore | 未完成核实：未追踪官方页 |

其他来源及未来30天未穷尽；未收录不等于不符合标准。

## 4. 交付物
- 9 个新活动、3 个标题更新、issue.md 已提交。
- 精选4场，复用既有 card 字段。
- 10 张独立 PNG 已通过 sg-ai-radar-2026-12-07.zip 交付，仓库尚无图片。
- checks/report.md 最新一期为 2026-12-07，网站已上线，素材包未生成；即将举行的活动无待处理问题。

## 5. GitHub 提交结果
- Hermes: 862427b1e573c11a62ecd72b47d43bdb0bb91cef
- Daytona: c4215cc62affbed64db6242f90115cdd252d270c
- Div0: ded8f73747933d43999458dd566f690dfee34f8e
- Reliable Agents: c52752f9c5c11f2193f746c22f8bbfe9d6f017a0
- LLM Inference: 261a745891be55421af384409db04c232ea97008
- Claude Code: 073547712b59da6253a2042f3f04ce4a7f0f6695
- Tokenomics: 7d927e70c84a13d7687725f8b0ea5fd7ea3080b9
- Supabase: b889a7cecb64d7db1bb48378359779513d8a513a
- Replit: deb113e4168de2eecbe6a06fbd24f8e016424f65
- Robotic Models: 378e9118e9ab59b18013aeb93d00552975ab898a
- Muse: 720bd706215b5fe8ca19b42f89ebd478b91d239c
- Physical AI: 8bf64876ca6a0b51c178b2ea88e46a9891fb70c6
- issue draft: 9d739e0c35f41e869330fd191b1140d6609bed51

## 6. 图片与自查
Pillow 程序排版、几何背景、思源黑体；由自动修正后的 main 字段人工转录为程序数据，非直接读取 YAML（环境 git clone 失败：Could not resolve host: github.com）。星期、数量和分类由程序计算。10 张 1080×1440 PNG，序号与 issue.images 一致，ZIP 完整性检查通过，已看全部缩略图；技术列表 6+5，社群 7 场。使用自绘线条图标而非原始 Lucide SVG，版式按规范重建，非上期源码复用。未完成逐字段自动比对和原尺寸逐张验收，需工程侧复核。最低字号22，无个人评分、虚构人物或原海报。

## 7. 异常与偏差
图片按既有 ZIP 交付方式处理，未调用二进制上传接口。仍有语言、部分报名和费用待核实字段，未擅自填值。未完整复访全部既有活动和上期候选，未重新采集所有渠道；本次按项目负责人要求不重复个人报告。小红书未在本次补跑重查。

## 8. 工程侧待办
下载 ZIP、逐张核对并提交至 issues/2026-12-07/images/；待自动生成素材包。继续核实未收录候选。

## 9. 隐私检查
无个人报告、私人评分、行程、私人联系方式或密钥。

---

## 第 2 次执行（图片 v2）

- 按工程侧反馈生成 v2 图片包 `sg-ai-radar-2026-12-07-v2.zip`，修改 03、04、05 三张列表页和 09 号详情卡：
  - 英文标题和组织方只在空格处换行，不再从单词中间断开；
  - 列表页右侧的“候补”状态移回卡片内，相应卡片加高；
  - `2026-12-10-ai-governance-liability-conference` 只显示主办方 NUS Law TRAIL。
- 其余 6 张与第 1 次执行相同；`issue.md` 未修改；10 张 PNG 的文件名与 `images` 一致。
- 本次执行环境没有 GitHub 写入能力，以下由工程侧代为提交：10 张图片、该活动 `organizer.name` 改为 NUS Law TRAIL 并把其余 6 家机构移到 `partners`（`role: community`）、本节记录。
