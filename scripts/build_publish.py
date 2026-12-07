#!/usr/bin/env python3
"""Build the ready-to-post package for one issue.

Usage:  python3 scripts/build_publish.py 2026-11-30

Writes issues/<date>/publish/:
  xhs-title.txt       Xiaohongshu title
  xhs-body.txt        Xiaohongshu body, 【活动列表】 replaced by the event list
  group-message.txt   group message, 【活动列表】 replaced by the event list
Images are posted straight from issues/<date>/images/ in file-name order.
Nothing is written, and the exit code is 1, when a check fails.
"""
from __future__ import annotations

import re
import struct
import sys

import build_site as site

PLACEHOLDER = "【活动列表】"
SIZE = (1080, 1440)
TITLE_MAX = 20
BODY_MAX = 1000


def png_size(path):
    with path.open("rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def day(ev) -> str:
    return f"{ev.start.month}.{ev.start.day:02d}（{site.WEEKDAYS[ev.start.weekday()]}）"


def xhs_line(ev) -> str:
    return day(ev) + ev.display_title


def group_line(ev) -> str:
    if ev.fm.get("format") == "online":
        area = "线上"
    else:
        area = str(ev.venue.get("area") or "").strip()
    parts = [day(ev) + ev.display_title, area, ev.price_label()]
    if ev.status not in ("open", "unknown"):
        parts.append(site.STATUS[ev.status])
    return "｜".join(p for p in parts if p)


def evaluate(folder) -> dict:
    """Check one issue. Data problems and image problems are kept apart, so the
    website can show an issue before its images arrive."""
    fm, body = site.split_front_matter((folder / "issue.md").read_text(encoding="utf-8"))
    by_id = {e.id: e for e in site.load_events()}
    errors: list[str] = []
    for e in site.load_events(include_unconfirmed=True):
        if e.id in [str(i) for i in fm.get("events") or []] and "start" in (e.fm.get("unverified") or []):
            errors.append(f"开始时间还没核实：{e.id}")

    ids = [str(i) for i in fm.get("events") or []]
    if not ids:
        errors.append("events 为空")
    errors += [f"活动文件不存在：{i}" for i in ids if i not in by_id]
    errors += [f"精选活动不在本期列表中：{i}" for i in fm.get("featured") or [] if i not in ids]
    events = sorted((by_id[i] for i in ids if i in by_id), key=lambda e: (e.start, e.id))
    start, end = site.to_date(fm.get("period_start")), site.to_date(fm.get("period_end"))
    if not start or not end:
        errors.append("period_start 或 period_end 缺失")
    for e in events:
        if start and end and not start <= e.start.date() <= end:
            errors.append(f"活动日期不在本期范围内：{e.id}")
        if e.status in ("cancelled", "postponed"):
            errors.append(f"活动已取消或延期：{e.id}")
        if len(e.title) > 40 and e.display_title == e.title:
            errors.append(f"标题超过 40 个字符，需要填 display_title：{e.id}")

    image_errors: list[str] = []
    images = [str(i) for i in fm.get("images") or []]
    img_dir = folder / "images"
    on_disk = sorted(p.name for p in img_dir.glob("*.png")) if img_dir.is_dir() else []
    if not on_disk:
        image_errors.append("还没有图片")
    elif images != on_disk:
        image_errors.append(f"images 列表与文件夹不一致：{sorted(set(images) ^ set(on_disk)) or '顺序不同'}")
    for name in on_disk:
        if png_size(img_dir / name) != SIZE:
            image_errors.append(f"图片尺寸不是 1080×1440：{name}")

    sections = {}
    for m in re.finditer(r"^## +(.+?)\s*\n(.*?)(?=^## |\Z)", body, re.S | re.M):
        sections[m.group(1)] = m.group(2).strip()
    texts = {}
    for heading, line in (("小红书正文", xhs_line), ("群消息", group_line)):
        text = sections.get(heading, "")
        if not text:
            errors.append(f"缺少“{heading}”")
        texts[heading] = text.replace(PLACEHOLDER, "\n".join(line(e) for e in events))
        for n in re.findall(r"(\d+)\s*场", text):
            if int(n) != len(events):
                errors.append(f"“{heading}”写的是 {n} 场，本期实际 {len(events)} 场")

    title = str(fm.get("xhs_title") or "").strip()
    if not title or len(title) > TITLE_MAX:
        errors.append(f"标题为空或超过 {TITLE_MAX} 字：{title}")
    if len(texts["小红书正文"]) > BODY_MAX:
        errors.append(f"小红书正文 {len(texts['小红书正文'])} 字，超过 {BODY_MAX} 字")
    if re.search(r"https?://", texts["小红书正文"]):
        errors.append("小红书正文里不能放链接")
    if len(re.findall(r"https?://", texts["群消息"])) != 1:
        errors.append("群消息里应该只有一个网址")
    return {"fm": fm, "errors": errors, "image_errors": image_errors, "events": events,
            "images": on_disk, "files": {"xhs-title.txt": title,
                                         "xhs-body.txt": texts["小红书正文"],
                                         "group-message.txt": texts["群消息"]}}


def write_package(folder, result) -> bool:
    """Write the package; return True when a file changed."""
    out = folder / "publish"
    out.mkdir(exist_ok=True)
    changed = False
    for name, text in result["files"].items():
        path = out / name
        if not path.exists() or path.read_text(encoding="utf-8") != text + "\n":
            path.write_text(text + "\n", encoding="utf-8")
            changed = True
    return changed


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", sys.argv[1]):
        print(__doc__)
        return 2
    folder = site.ROOT / "issues" / sys.argv[1]
    result = evaluate(folder)
    errors = result["errors"] + result["image_errors"]
    if errors:
        print("检查未通过，没有生成素材包：")
        for e in errors:
            print(f"  - {e}")
        return 1
    write_package(folder, result)
    print(f"已生成 {(folder / 'publish').relative_to(site.ROOT)}：{len(result['events'])} 场活动，"
          f"{len(result['images'])} 张图片，正文 {len(result['files']['xhs-body.txt'])} 字")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
