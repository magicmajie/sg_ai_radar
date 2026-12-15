# 2026-12-14 完成报告

## 1. 基本信息
覆盖 12-14 至 12-27；执行状态 partial；最后读回期刊 draft；DATA_SPEC v1.6、PERSONAL_REPORT_SPEC v1.0。图片由自动化生成。

## 2. 采集结果
本期收录9场（技术6、创业社群3），复用6、新建3、更新6，另修正2个新文件；无合并删除。已复访6个官方 Luma 页面，Muse、Hermes、Div0 候补，Vibe 停止报名，Daytona 与 Physical AI 可申请；Physical AI 截止改为12-16。65labs 的开始时间与费用经自动化确认，地址仍待核实。没有未确认开始时间的活动进入本期。

## 3. 未收录候选
- 12-16 MLSG NeurIPS Review https://www.meetup.com/machine-learning-singapore/events/317767507/ ：官方带参数页面可读，尚未完成地点、费用及状态核对。
- 12-18 AI BOT MEETUP https://www.eventbrite.sg/e/ai-bot-meetup-build-your-ai-team-before-2027-tickets-2003234479253 ：官方页显示12-18，但聚合目录显示12-17；尚未完成登记状态及收录判定。
- 12-16–23 The AI-Augmented Leader https://www.eventbrite.hk/e/the-ai-augmented-leader-tickets-2004807058881 ：官方页无法访问。
- METIS https://luma.com/nsm9gavz ：官方正文可读，活动目录显示2027-01-29，超出30天范围（日期未独立确认）。
- 12-31 AI Builders Countdown https://luma.com/aibuilders2027 ：官方正文已读，目录时间21:00，尚未建档。
- 2027-01-06 Agent Trajectories and Evaluation Design、01-07 Embodied AI Hub：https://www.aisea.builders/en/events ：仅目录线索，未逐场打开官方页。
- 2027-01-12 Menlo Demo Night https://luma.com/jgu55wen ：官方页已读，日期来自目录，尚未建档。
- 12-15 Cloud Native & AI Meetup、12-16 AI Tech & Startup Night：目录发现，未完成官方页核实。其他来源未穷尽。

## 4. 交付物
活动文件和期刊已提交，精选4场，image_text 已写。个人报告仅对话交付。

## 5. GitHub 提交
已有活动：6f3991e、2b21d9a、e4bb4a8、53d1f36、bc85c95、c1255b33。
新增：eda0f29、4a0f6e2、9c93efa。
修正：2a162ab、5583676。
期刊：c3773ca。
GitHub 读写在本次补跑正常；初次定时执行失败原因未获得底层日志。

## 6. 图片
最后读取 checks/report.md 时仍显示12-07期，12-14期图片尚未确认生成。未手工生成或上传图片。

## 7. 异常与偏差
未完成所有渠道与30天候选建档；小红书公开主页访问失败，不推断无更新。未手动发布。

## 8. 工程侧待办
核对新一期自动检查及图片状态；补齐上述候选、65labs 地址等未核实字段。

## 9. 隐私检查
无个人评分、私人行程、联系方式或密钥。


## 第 2 次执行（2026-12-15 补核实）

- DATA_SPEC v1.6；期刊 published；执行状态 partial（自动检查最终刷新尚未确认）。本轮限定4场，无新增其他候选。
- MLSG：官方原始链接读取失败，带参数的同一 Meetup 活动页可读，确认12-16 18:45–20:45，Google Developers Space，80 Pasir Panjang Road。正文约21:00结束，与信息栏有差异；费用、报名状态及语言未确认。保留正文差异说明，并补 display_title。官方来源见活动文件。
- AI BOT MEETUP：Eventbrite 确认12-18 14:00–16:00，免费门票但需有效 Grok Bot 订阅，SG Innovation，71 Ayer Rajah Crescent #04-01。AI 为核心且有动手练习，不属于纯推销 webinar。语言待核实。
- 两场按报名链接、标题及日期查重（仓库目录与代码搜索无匹配）；新建2个文件并加入本期 events，无合并删除。期刊11场，原9张图片保持冻结；featured、image_text、images 均未修改。按检查报告将标题、正文及群消息数量从9改为11。
- 65labs：Luma 确认地点 SQ Collective，场地方官网 https://www.sq-collective.com/about 确认 65 Mohamed Sultan Road, Level 4, Singapore 239003；移除 venue 待核实。
- Vibe Coders：Luma https://luma.com/xmasbase44 明确 Registration Closed，正文亦确认容量原因停止报名。改 status: closed，与 registration.note 一致；自动化曾重新写为 waitlist，已再次修正。需工程侧检查自动状态映射，避免下一次覆盖。
- 提交：65labs 24322c5；Vibe a64fce5、c1a5164；MLSG 2ac1a23、14b282b；AI BOT 2b4ba0b；期刊 6dc4140、fcb2062。AI BOT 首次创建遇到 GitHub 409（main 已移动至 2d5e2d2），刷新后成功。
- 最后读取 main：Vibe waitlist；MLSG [status, price, language]。检查报告读回如下（可能尚未反映最后修正）：

> # 自动检查报告
> 
> > 由 GitHub Actions 在每次推送后和每天早上自动生成（`scripts/check_events.py`、`scripts/auto_issue.py`），请勿手动修改。只列出当前仍存在的问题；自动修正过的内容见提交记录。
> 
> ## 最新一期
> 
> - 期刊：`2026-12-14`，11 场活动，9 张图片
> - 网站：已上线
> - 小红书素材包：未生成
> 
> 数据问题（解决后网站和素材包会自动更新）：
> - “小红书正文”写的是 9 场，本期实际 11 场
> - “群消息”写的是 9 场，本期实际 11 场
> 
> ## 即将举行的活动
> 
> 没有需要处理的问题。
> 

- 未生成、上传或修改任何图片；未修改 checks/report.md 或自动化；未提交个人报告或私人信息。
