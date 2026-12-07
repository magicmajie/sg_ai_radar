# Singapore AI Radar

新加坡 AI 活动信息雷达：每周收集新加坡的 AI Meetup、Workshop、黑客松和讲座，整理后发布到小红书和社群。

网站：https://radar.aiyosg.com/

## 目录

| 目录 | 内容 | 维护者 |
|---|---|---|
| `events/` | 活动数据，每个活动一个文件 | ChatGPT |
| `issues/` | 每期范围、文案、图片文字 `image_text` 和完成报告（图片由 `render_images.py` 自动生成） | ChatGPT |
| `assets/backgrounds/` | 可复用的背景图 | ChatGPT |
| `docs/` | 数据、生图、个人报告规范与示例 | Claude |
| `site/` | 网站样式和脚本 | Claude |
| `scripts/build_site.py` | 从 `events/`、`issues/` 生成网站 | Claude |
| `scripts/duplicates.py` | 查找重复的活动文件（构建时自动运行，也可单独运行） | Claude |
| `scripts/fetch_analytics.py` | 按天拉取网站访问量（Cloudflare Web Analytics），需要本机的配置和令牌，结果存在不进仓库的 `analytics/`：`python3 scripts/fetch_analytics.py` | Claude |
| `.github/workflows/` | `pages.yml`：构建和部署网站（推送后、每天 00:05 新加坡时间）；`check.yml`：推送后和每天 07:00 核实活动、生成最新一期图片、上线最新一期、生成素材包和检查报告 | Claude |
| `scripts/check_events.py` | 读取 Luma、Meetup、Eventbrite 官方页面，核实并修正即将举行的活动（时间、费用、报名状态、是否需审核） | Claude |
| `scripts/render_images.py` | 按修正后的数据生成最新一期的小红书图片（HTML/CSS + Chromium），数据变化时才重新生成，过了发布日期或已有非程序生成的图片时不覆盖；本地对比：`python3 scripts/render_images.py 2026-12-07 --out /tmp/radar-images` | Claude |
| `scripts/auto_issue.py` | 最新一期数据检查通过后自动在网站上线；图片齐全时生成素材包；写 `checks/report.md` | Claude |
| `checks/report.md` | 自动检查报告：当前还需要处理的问题（自动生成，不要手动改） | 自动 |
| `scripts/build_publish.py` | 检查一期的数据和图片，生成发布素材包：`python3 scripts/build_publish.py 2026-11-30` | Claude |
| `issues/*/publish/` | 发布素材包：小红书标题、正文和群消息（图片用同一期的 `images/`） | Claude |

**提交数据前请先阅读 [docs/DATA_SPEC.md](docs/DATA_SPEC.md)。**

> 本仓库是公开的。个人活动报告不存放在本仓库，见 [docs/PERSONAL_REPORT_SPEC.md](docs/PERSONAL_REPORT_SPEC.md)。

## 本地预览网站

```bash
pip install pyyaml
python3 scripts/build_site.py
python3 -m http.server 8765 --directory _site
```

构建时发现的数据问题（缺必填字段、YAML 写错等）会打印为警告，对应文件会被跳过，不影响整个网站。
