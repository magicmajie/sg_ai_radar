#!/usr/bin/env python3
"""Put the latest issue on the website and build its package when its checks pass.

Usage:  python3 scripts/auto_issue.py [--events-json checks.json]

Runs in GitHub Actions after scripts/check_events.py (.github/workflows/check.yml).
For the latest issue (the newest issues/<date>/ whose date is not in the future):
  - data checks pass and status is draft -> status: published (shown on the site)
  - data and image checks pass           -> issues/<date>/publish/ is (re)built
Then it writes checks/report.md: the current problems, for ChatGPT and the owner.
Posting to Xiaohongshu stays a person's decision; this only concerns the website.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

import build_publish as publish
import build_site as site
from check_events import FrontMatter

REPORT = site.ROOT / "checks" / "report.md"


def latest_issue(today: dt.date) -> Path | None:
    folders = [p.parent for p in (site.ROOT / "issues").glob("*/issue.md")
               if site.to_date(p.parent.name) and site.to_date(p.parent.name) <= today]
    return max(folders, key=lambda p: p.name) if folders else None


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--events-json", type=Path, help="check_events.py --json 的输出")
    parser.add_argument("--render-log", type=Path,
                        help="render_images.py 失败时的错误输出（成功时文件为空或不存在）")
    args = parser.parse_args()
    today = dt.datetime.now(site.SGT).date()
    events = {"fixed": [], "problems": []}
    if args.events_json and args.events_json.exists():
        events = json.loads(args.events_json.read_text(encoding="utf-8"))

    lines = ["# 自动检查报告", "",
             "> 由 GitHub Actions 在每次推送后和每天早上自动生成（`scripts/check_events.py`、"
             "`scripts/auto_issue.py`），请勿手动修改。只列出当前仍存在的问题；"
             "自动修正过的内容见提交记录。", ""]

    folder = latest_issue(today)
    lines.append("## 最新一期")
    lines.append("")
    if folder is None:
        lines.append("还没有期刊。")
    else:
        issue_path = folder / "issue.md"
        result = publish.evaluate(folder)
        if args.render_log and args.render_log.exists():
            lines = args.render_log.read_text(encoding="utf-8").splitlines()
            failed = [ln.strip().removeprefix("- ") for ln in lines
                      if ln.strip() and not ln.startswith("::warning")]
            if failed:
                result["image_errors"] = failed + ["（图片保持上一次成功生成的版本）"] \
                    + result["image_errors"]
        status = result["fm"].get("status")
        if not result["errors"] and status != "published":
            doc = FrontMatter(issue_path.read_text(encoding="utf-8"))
            doc.set("status", "published")
            issue_path.write_text(doc.text(), encoding="utf-8")
            status = "published"
            print(f"published {folder.name}")
        if not result["errors"] and not result["image_errors"]:
            if publish.write_package(folder, result):
                print(f"package written for {folder.name}")
        lines.append(f"- 期刊：`{folder.name}`，{len(result['events'])} 场活动，"
                     f"{len(result['images'])} 张图片")
        lines.append(f"- 网站：{'已上线' if status == 'published' else '未上线（数据检查未通过）'}")
        package = (folder / "publish" / "xhs-body.txt").exists() and not result["errors"] \
            and not result["image_errors"]
        lines.append(f"- 小红书素材包：{'已生成，见 publish/' if package else '未生成'}")
        if result["errors"]:
            lines += ["", "数据问题（解决后网站和素材包会自动更新）："]
            lines += [f"- {e}" for e in result["errors"]]
        if result["image_errors"]:
            lines += ["", "图片问题（不影响网站上线，影响素材包）："]
            lines += [f"- {e}" for e in result["image_errors"]]
    lines.append("")

    lines.append("## 即将举行的活动")
    lines.append("")
    if events["problems"]:
        lines.append("需要处理的问题：")
        lines += [f"- `{eid}`：{msg}" for eid, msg in events["problems"]]
    else:
        lines.append("没有需要处理的问题。")
    lines.append("")

    REPORT.parent.mkdir(exist_ok=True)
    text = "\n".join(lines)
    if not REPORT.exists() or REPORT.read_text(encoding="utf-8") != text:
        REPORT.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
