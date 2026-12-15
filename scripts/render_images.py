#!/usr/bin/env python3
"""Render an issue's 1080x1440 Xiaohongshu images from the data files.

Usage:
  python3 scripts/render_images.py [DATE] [--check] [--force]

  DATE     issue folder name, e.g. 2026-12-07; default: the latest issue
           (the newest issues/<date>/ whose date is not in the future)
  --check  only say whether the images are out of date (no browser needed);
           in GitHub Actions also writes `render=true|false` to $GITHUB_OUTPUT
  --force  render even when the data has not changed (the guard below still applies)
  --out D  render into folder D only; the issue, its images and issue.md are untouched
  --allow-past DATE  lift the publish-date guard for issue DATE, when it has not
           been posted yet (Actions: run check.yml by hand with `rerender`)

Every fact on the images (dates, weekdays, times, organizers, venues, prices,
registration status, counts) comes from events/ and issue.md; the short Chinese
summaries come from `image_text` in issue.md (see docs/IMAGE_SPEC.md) and fall
back to text derived from the data. Pages are HTML/CSS rendered by headless
Chromium (Playwright). The result is written to issues/<date>/images/, the
`images` list in issue.md is rewritten to match, and PNGs no longer in the list
are removed. images/.render-hash records a hash of the page data and of each
PNG, so the images are only re-rendered when the data or this script changes.

Guard: an issue's images are never touched after its publish date, and never
when images/ already holds PNGs this script did not write (or that were changed
after it wrote them) -- those were posted or fixed by a person.
Use --out DIR to render anywhere else, e.g. to compare, without that guard.

Fonts: Noto Sans CJK SC / Noto Sans SC must be installed (Actions installs
fonts-noto-cjk), or set RADAR_FONT_DIR to a folder holding
NotoSansCJKsc-{Regular,Medium,Bold}.otf.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import json
import math
import os
import re
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path

import build_site as site

W, H = 1080, 1440
PER_PAGE = 8
HASH_FILE = ".render-hash"
COLOR = {"tech": "#5148C8", "community": "#167D92"}
COLOR_BG = {"tech": "#EEEDFC", "community": "#E9F5F7"}
CATEGORY_EN = {"tech": "TECH & BUILDERS", "community": "FOUNDERS & COMMUNITY"}
LIST_KIND = {"tech": "list-tech", "community": "list-community"}
TOPIC_ZH = {
    "llm": "大模型", "agents": "Agent", "rag": "RAG 检索增强", "open-models": "开源模型",
    "genai": "生成式 AI", "ml": "机器学习", "data": "数据工程", "cv": "计算机视觉",
    "robotics": "机器人", "ai-coding": "AI 编程", "ai-product": "AI 产品",
    "ai-startup": "AI 创业", "ai-business": "企业 AI 应用", "ai-policy": "AI 治理",
    "ai-career": "AI 职业发展", "community": "社区交流",
}


# ------------------------------------------------------------------ data

def latest_issue(today: dt.date) -> Path | None:
    folders = [p.parent for p in (site.ROOT / "issues").glob("*/issue.md")
               if site.to_date(p.parent.name) and site.to_date(p.parent.name) <= today]
    return max(folders, key=lambda p: p.name) if folders else None


def text_list(value, limit: int) -> list[str]:
    if not isinstance(value, list):
        return []
    return [str(v).strip() for v in value if str(v).strip()][:limit]


def top_topics(events, limit: int) -> list[str]:
    count = Counter(t for e in events for t in (e.fm.get("topics") or []) if t in TOPIC_ZH)
    return [TOPIC_ZH[t] for t, _ in count.most_common(limit)]


def default_organizers(events, limit: int = 4) -> list[str]:
    count, first = Counter(), {}
    for i, e in enumerate(events):
        name = str(e.organizer.get("name") or "").strip()
        if name and not e.unv("organizer", "organizer.name"):
            count[name] += 1
            first.setdefault(name, i)
    return sorted(count, key=lambda n: (-count[n], first[n]))[:limit]


def default_tips(events) -> list[str]:
    tips = []
    if any(e.reg.get("requires_approval") for e in events):
        tips.append("部分活动需要主办方审核")
    if any(e.status == "waitlist" for e in events):
        tips.append("候补不代表报名成功")
    if any(e.fm.get("event_type") in ("workshop", "hackathon") for e in events):
        tips.append("动手活动建议携带电脑")
    if any(e.venue.get("tba") for e in events):
        tips.append("部分地址报名通过后公布")
    tips.append("出发前确认活动时间及地址")
    return tips[:4]


def md(d) -> str:
    return f"{d.month:02d}.{d.day:02d}"


def status_tag(e) -> str:
    if e.unv("status") or e.status == "unknown":
        return "状态待核实"
    return "" if e.status == "open" else site.STATUS[e.status]


def registration_text(e) -> str:
    parts = [status_tag(e)]
    if e.unv("registration"):
        parts.append("待核实")
    else:
        note = str(e.reg.get("note") or "").strip()
        parts.append(note or ("需报名并通过审核" if e.reg.get("requires_approval") else ""))
        deadline = site.to_date(e.reg.get("deadline"))
        if deadline:
            parts.append(f"截止 {deadline.month}月{deadline.day}日")
    return " · ".join(p for p in parts if p) or "可报名"


def time_text(e) -> str:
    s = e.start.strftime("%H:%M")
    if e.unv("end"):
        s += " – 待核实"
    elif e.end and e.end.date() == e.start.date():
        s += " – " + e.end.strftime("%H:%M")
    elif e.end:
        s += f" – {e.end.month}月{e.end.day}日 {e.end.strftime('%H:%M')}"
    if e.unv("doors_open"):
        s += "（入场时间待核实）"
    elif e.doors_open:
        s += f"（{e.doors_open.strftime('%H:%M')} 入场）"
    return s


def build_model(folder: Path) -> dict:
    """Everything the pages show, as plain strings. Its hash decides re-rendering."""
    fm, _ = site.split_front_matter((folder / "issue.md").read_text(encoding="utf-8"))
    by_id = {e.id: e for e in site.load_events()}
    ids = [str(i) for i in fm.get("events") or []]
    events = sorted((by_id[i] for i in ids if i in by_id and by_id[i].status != "cancelled"),
                    key=lambda e: (e.start, e.id))
    shown = {e.id for e in events}
    featured = [by_id[str(i)] for i in fm.get("featured") or [] if str(i) in shown]
    start, end = site.to_date(fm.get("period_start")), site.to_date(fm.get("period_end"))
    if not start or not end:
        raise SystemExit(f"{folder.name}: period_start / period_end 缺失")
    text = fm.get("image_text") if isinstance(fm.get("image_text"), dict) else {}
    cats = {c: [e for e in events if e.category == c] for c in ("tech", "community")}

    def row(e) -> dict:
        return {"day": f"{md(e.start)}（{site.WEEKDAYS[e.start.weekday()]}）",
                "time": e.start.strftime("%H:%M"), "title": e.display_title,
                "organizer": e.organizer_label(), "labels": e.labels, "tag": status_tag(e)}

    def card(e) -> dict:
        d = e.start
        venue, address = e.venue_label()
        return {"id": e.id, "category": e.category, "title": e.display_title,
                "subtitle": str(e.fm.get("subtitle") or "").strip(),
                "organizer": e.organizer_label(),
                "date": f"{d.month}月{d.day}日（星期{site.WEEKDAYS[d.weekday()]}）",
                "time": time_text(e), "venue": venue, "address": address,
                "price": e.price_label(), "registration": registration_text(e),
                "audience": str(e.card.get("audience") or "").strip(),
                "theme": str(e.card.get("theme") or "").strip(),
                "highlights": str(e.card.get("highlights") or "").strip()}

    return {
        "issue": folder.name,
        "range": f"{md(start)}–{md(end)}",
        "days": (end - start).days + 1,
        "period": f"{start.month}月{start.day}日 – {end.month}月{end.day}日",
        "total": len(events),
        "cover": text_list(text.get("cover"), 4) or top_topics(events, 3),
        "overview": {c: text_list(text.get(f"overview_{c}"), 5) or top_topics(cats[c], 4)
                     for c in cats},
        "counts": {c: len(v) for c, v in cats.items()},
        "lists": {c: [row(e) for e in v] for c, v in cats.items()},
        "featured": [card(e) for e in featured],
        "focus": {
            "directions": text_list(text.get("focus_directions"), 6)
            or top_topics(cats["tech"] or events, 5),
            "organizers": text_list(text.get("focus_organizers"), 6) or default_organizers(events),
            "tips": text_list(text.get("focus_tips"), 4) or default_tips(events),
        },
    }


def model_hash(model: dict) -> str:
    h = hashlib.sha256(Path(__file__).read_bytes())
    h.update(json.dumps(model, ensure_ascii=False, sort_keys=True).encode())
    return h.hexdigest()


# ------------------------------------------------------------------ HTML

def t(text: str) -> str:
    """Escape, keep each Latin word on one line (wrap only at spaces), and grey
    out 待核实."""
    out = html.escape(str(text))
    out = re.sub(r"[^\s⺀-鿿　-〿＀-￯]{2,}",
                 lambda m: f'<span class="nw">{m.group(0)}</span>', out)
    return out.replace("待核实", '<span class="unv">待核实</span>')


def svg_icon(name: str) -> str:
    return (f'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round">{site.ICONS[name]}</svg>')


def font_css() -> str:
    folder = os.environ.get("RADAR_FONT_DIR")
    if not folder:
        return ""
    rules = []
    for weight, name in ((400, "Regular"), (500, "Medium"), (700, "Bold")):
        path = Path(folder) / f"NotoSansCJKsc-{name}.otf"
        if path.exists():
            rules.append(f'@font-face{{font-family:"Radar Sans";font-weight:{weight};'
                         f'src:url("{path.resolve().as_uri()}");}}')
    return "".join(rules)


CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1440px;overflow:hidden}
body{font-family:"Radar Sans","Noto Sans SC","Noto Sans CJK SC","Source Han Sans SC",sans-serif;
  color:#17213A;background:#F4F6FC;-webkit-font-smoothing:antialiased;
  word-break:normal;overflow-wrap:normal;line-break:strict}
.nw{white-space:nowrap}
.unv{color:#697386}
.page{position:relative;width:1080px;height:1440px;padding:56px 56px 48px;display:flex;flex-direction:column}
.brand{font-size:26px;font-weight:700;letter-spacing:.02em;color:#536079;line-height:1}
main{flex:1;min-height:0;display:flex;flex-direction:column;overflow:hidden;margin-bottom:32px}
footer{height:40px;flex:none;display:flex;justify-content:space-between;align-items:center;
  font-size:23px;color:#536079}
footer .dot{margin:0 14px}
h1{font-size:58px;font-weight:700;line-height:1.2;margin-top:36px}
.sub{font-size:28px;color:#536079;margin-top:8px}
.card{background:#fff;border-radius:22px}
ul.dots{list-style:none}
ul.dots li{position:relative;padding-left:48px}
ul.dots li::before{content:"·";position:absolute;left:12px;font-weight:700}

/* cover */
.cover{background:#101A35;color:#fff}
.cover .brand{color:#AAB4E6}
.cover footer{color:#AAB4E6}
.deco{position:absolute;right:48px;top:128px;width:400px;height:620px}
.cover h1{font-size:100px;line-height:1.18;margin-top:140px;letter-spacing:-.01em}
.cover .zh{font-size:64px;font-weight:700;margin-top:24px;line-height:1.2}
.cover .en{font-size:30px;color:#AAB4E6;margin-top:24px}
.cover .days{font-size:34px;color:#AAB4E6;margin-top:64px}
.cover .period{font-size:48px;font-weight:700;margin-top:8px}
.cover .total{font-size:88px;font-weight:700;margin-top:40px;line-height:1.1}
.cover ul{margin-top:40px;font-size:36px;line-height:1.5}
.cover ul li{margin-bottom:22px}
.cover ul li::before{color:#AAB4E6}

/* overview */
.ov-meta{font-size:40px;font-weight:700;margin-top:24px}
.ov{padding:40px 40px 36px;margin-top:40px}
.ov+.ov{margin-top:32px}
.ov-head{display:flex;justify-content:space-between;align-items:flex-start}
.ov-head b{font-size:48px;line-height:1.2}
.ov-head .n{font-size:48px;font-weight:700;line-height:1.2}
.ov-en{font-size:24px;color:#536079;margin-top:8px;letter-spacing:.02em}
.ov ul{margin-top:24px;font-size:32px;line-height:1.55}
.ov ul li{margin-bottom:8px}

/* list */
.list{margin-top:20px;display:flex;flex-direction:column;gap:12px}
.row{display:grid;grid-template-columns:156px 1fr 156px;column-gap:20px;padding:18px 28px;align-items:start}
.row .day{font-size:28px;font-weight:700;line-height:1.3;white-space:nowrap}
.row .time{font-size:34px;font-weight:700;line-height:1.3;margin-top:4px}
.row .title{font-size:34px;font-weight:700;line-height:1.2}
.row .org{font-size:26px;color:#536079;line-height:1.3;margin-top:6px}
.tags{display:flex;flex-direction:column;align-items:flex-start;gap:4px;min-width:0}
.tags .lb{font-size:27px;font-weight:700;line-height:1.3;white-space:nowrap}
.tags .st{font-size:24px;line-height:1;padding:7px 14px;border-radius:999px;margin-top:2px;
  white-space:nowrap;color:#9A5B00;background:#FFF3DF;font-weight:500}
.tags .st.grey{color:#697386;background:#EEF0F5}

/* featured */
.badge{font-size:30px;font-weight:700;margin-top:40px}
.ft{font-size:64px;font-weight:700;line-height:1.18;margin-top:16px}
.fsub{font-size:32px;color:#536079;margin-top:12px;line-height:1.3}
.info{padding:12px 32px;margin-top:32px}
.info .r{display:grid;grid-template-columns:44px 140px 1fr;align-items:start;padding:20px 0;
  border-top:2px solid #DDE3EF}
.info .r:first-child{border-top:0}
.info .ic{width:34px;height:34px;margin-top:2px}
.info .k{font-size:29px;font-weight:700;line-height:1.3;padding-left:6px}
.info .v{font-size:30px;line-height:1.35}
.info .v .addr{display:block;font-size:26px;color:#536079;margin-top:4px}
.sec{margin-top:28px;padding:0 4px}
.sec+.sec{margin-top:20px}
.sec h3{font-size:29px;font-weight:700;line-height:1.4}
.sec p{font-size:31px;line-height:1.45;margin-top:4px}
.compact .ft{font-size:56px}
.compact .info .r{padding:14px 0}
.compact .sec{margin-top:20px}
.compact .sec+.sec{margin-top:12px}

/* focus */
.fc{padding:32px 36px 28px;margin-top:28px}
.fc:first-of-type{margin-top:36px}
.fc h2{font-size:38px;font-weight:700;line-height:1.3}
.chips{display:flex;flex-wrap:wrap;gap:14px;margin-top:20px}
.chip{font-size:28px;font-weight:500;padding:8px 20px;border-radius:999px;line-height:1.35}
.fc ul{margin-top:14px;font-size:31px;line-height:1.5}
.fc ul li{margin-top:6px}
"""

LIST_PAGE_JS = """
() => {
  const main = document.querySelector('main');
  const list = document.querySelector('.list');
  const capacity = main.getBoundingClientRect().bottom - list.getBoundingClientRect().top;
  return {capacity, rows: [...document.querySelectorAll('.row')].map(r => r.getBoundingClientRect().height),
          gap: parseFloat(getComputedStyle(list).rowGap) || 0};
}
"""

FIT_JS = """
() => {
  const problems = [];
  const main = document.querySelector('main');
  if (main.scrollHeight > main.clientHeight + 1) problems.push('内容超出页面高度');
  for (const el of document.querySelectorAll('.page *')) {
    if (el.closest('.deco')) continue;
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    if (r.left < 47 || r.right > 1033 || r.bottom > 1400)
      problems.push('超出安全边距：' + (el.textContent || el.tagName).trim().slice(0, 40));
  }
  for (const row of document.querySelectorAll('.row, .info .r')) {
    const box = row.getBoundingClientRect();
    for (const el of row.querySelectorAll('*')) {
      const r = el.getBoundingClientRect();
      if (r.width && (r.right > box.right + 0.5 || r.bottom > box.bottom + 0.5))
        problems.push('文字超出卡片：' + el.textContent.trim().slice(0, 40));
    }
  }
  return [...new Set(problems)];
}
"""


def shell(model: dict, num: int, body: str, cls: str = "") -> str:
    return (f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            f'<style>{font_css()}{CSS}</style></head><body>'
            f'<div class="page {cls}"><div class="brand">SINGAPORE AI RADAR</div>'
            f'<main>{body}</main>'
            f'<footer><span>Singapore AI Radar<span class="dot">·</span>{model["range"]}</span>'
            f'<span>{num:02d}</span></footer></div></body></html>')


def deco_svg() -> str:
    lines = "".join(f'<path d="M{i * 36} 0 Q {300 + i * 4} {260 + i * 6} {380 - i * 3} {600 - i * 12}"/>'
                    for i in range(11))
    return ('<svg class="deco" viewBox="0 0 400 620" fill="none" stroke="#3A4B7A" stroke-width="1.6" '
            f'opacity=".8">{lines}</svg>')


def page_cover(m: dict, num: int) -> str:
    points = "".join(f"<li>{t(p)}</li>" for p in m["cover"])
    body = (f'{deco_svg()}<h1>Singapore<br>AI Radar</h1>'
            f'<div class="zh">新加坡 AI 活动指南</div><div class="en">Singapore AI Events Guide</div>'
            f'<div class="days">未来 {m["days"]} 天活动</div><div class="period">{t(m["period"])}</div>'
            f'<div class="total">{m["total"]} 场活动</div><ul class="dots">{points}</ul>')
    return shell(m, num, body, "cover")


def page_overview(m: dict, num: int) -> str:
    cards = ""
    for c in ("tech", "community"):
        items = m["overview"][c] if m["counts"][c] else ["本期暂无活动"]
        cards += (f'<div class="card ov"><div class="ov-head"><b style="color:{COLOR[c]}">'
                  f'{site.CATEGORY[c]}</b><span class="n" style="color:{COLOR[c]}">'
                  f'{m["counts"][c]} 场</span></div><div class="ov-en">{CATEGORY_EN[c]}</div>'
                  f'<ul class="dots">{"".join(f"<li>{t(i)}</li>" for i in items)}</ul></div>')
    body = (f'<h1>本期概览</h1><div class="ov-meta">{m["total"]} 场活动<span class="dot" '
            f'style="margin:0 20px">·</span>未来 {m["days"]} 天</div>{cards}')
    return shell(m, num, body)


def page_list(m: dict, num: int, c: str, rows: list[dict], part: int, parts: int) -> str:
    color = COLOR[c]
    items = ""
    for r in rows:
        tags = "".join(f'<span class="lb" style="color:{color}">{t(lb)}</span>' for lb in r["labels"])
        if r["tag"]:
            grey = " grey" if "待核实" in r["tag"] else ""
            tags += f'<span class="st{grey}">{html.escape(r["tag"])}</span>'
        items += (f'<div class="card row"><div><div class="day" style="color:{color}">{r["day"]}</div>'
                  f'<div class="time">{r["time"]}</div></div>'
                  f'<div><div class="title">{t(r["title"])}</div>'
                  f'<div class="org">组织方：{t(r["organizer"])}</div></div>'
                  f'<div class="tags">{tags}</div></div>')
    body = (f'<h1>{site.CATEGORY[c]}活动一览</h1>'
            f'<div class="sub">{m["counts"][c]} 场<span class="dot" style="margin:0 14px">·</span>'
            f'{part}/{parts}</div><div class="list">{items}</div>')
    return shell(m, num, body)


def page_featured(m: dict, num: int, f: dict, compact: bool = False) -> str:
    color = COLOR[f["category"]]
    venue = t(f["venue"]) + (f'<span class="addr">{t(f["address"])}</span>' if f["address"] else "")
    rows = [("building", "组织方", t(f["organizer"])), ("calendar", "日期", t(f["date"])),
            ("clock", "时间", t(f["time"])), ("pin", "地点", venue),
            ("banknote", "费用", t(f["price"])), ("ticket", "报名", t(f["registration"]))]
    info = "".join(f'<div class="r"><span style="color:{color}">{svg_icon(i)}</span>'
                   f'<span class="k" style="color:{color}">{k}</span><span class="v">{v}</span></div>'
                   for i, k, v in rows)
    secs = "".join(f'<div class="sec"><h3 style="color:{color}">{k}</h3><p>{t(v or "待核实")}</p></div>'
                   for k, v in (("目标参与人群", f["audience"]), ("主要交流主题", f["theme"]),
                                ("活动形式与亮点", f["highlights"])))
    sub = f'<div class="fsub">{t(f["subtitle"])}</div>' if f["subtitle"] else ""
    body = (f'<div class="badge" style="color:{color}">{site.CATEGORY[f["category"]]}</div>'
            f'<div class="ft">{t(f["title"])}</div>{sub}<div class="card info">{info}</div>{secs}')
    return shell(m, num, body, "compact" if compact else "")


def page_focus(m: dict, num: int) -> str:
    fo = m["focus"]
    chips = "".join(f'<span class="chip" style="color:{COLOR["tech"]};background:{COLOR_BG["tech"]}">'
                    f'{t(d)}</span>' for d in fo["directions"])
    orgs = "".join(f'<span class="chip" style="color:{COLOR["community"]};'
                   f'background:{COLOR_BG["community"]}">{t(o)}</span>' for o in fo["organizers"])
    tips = "".join(f"<li>{t(x)}</li>" for x in fo["tips"])
    body = (f'<h1>本期重点关注</h1>'
            f'<div class="card fc"><h2 style="color:{COLOR["tech"]}">值得关注的技术方向</h2>'
            f'<div class="chips">{chips}</div></div>'
            f'<div class="card fc"><h2 style="color:{COLOR["community"]}">活跃的社区与组织</h2>'
            f'<div class="chips">{orgs}</div></div>'
            f'<div class="card fc"><h2>报名及参与小贴士</h2><ul class="dots">{tips}</ul></div>')
    return shell(m, num, body)


# ------------------------------------------------------------------ rendering

def paginate(sizes: list[float], gap: float, capacity: float) -> list[int]:
    """Split rows (in order) into the fewest pages of <= PER_PAGE rows that fit,
    as evenly as possible. Returns the number of rows on each page."""
    n = len(sizes)
    for k in range(max(1, math.ceil(n / PER_PAGE)), n + 1):
        counts = [n // k + (1 if i < n % k else 0) for i in range(k)]
        pos, ok = 0, True
        for c in counts:
            if sum(sizes[pos:pos + c]) + gap * (c - 1) > capacity:
                ok = False
                break
            pos += c
        if ok:
            return counts
    raise SystemExit("单个活动行超出页面高度")


def write_images_list(issue_path: Path, names: list[str]) -> bool:
    text = issue_path.read_text(encoding="utf-8")
    end = text.index("\n---", 3)
    head, rest = text[:end] + "\n", text[end:]
    block = "images:\n" + "".join(f"  - {n}\n" for n in names)
    new, count = re.subn(r"^images:.*\n(?:[ \t]+- .*\n)*", lambda _: block, head, flags=re.M)
    if not count:
        new = head + block
    new = new.rstrip("\n") + rest
    if new != text:
        issue_path.write_text(new, encoding="utf-8")
        return True
    return False


def plan_pages(model: dict, measure) -> list[tuple[str, object]]:
    """(file kind, page builder taking the page number) in publishing order."""
    pages = [("cover", lambda n: page_cover(model, n)),
             ("overview", lambda n: page_overview(model, n))]
    for c in ("tech", "community"):
        rows = model["lists"][c]
        if not rows:
            continue
        counts = paginate(*measure(page_list(model, 0, c, rows, 1, 1)))
        pos = 0
        for part, cnt in enumerate(counts, 1):
            chunk = rows[pos:pos + cnt]
            kind = LIST_KIND[c] + (f"-{part}" if part > 1 else "")
            pages.append((kind, lambda n, c=c, chunk=chunk, part=part, k=len(counts):
                          page_list(model, n, c, chunk, part, k)))
            pos += cnt
    for f in model["featured"]:
        pages.append((f"featured-{f['id']}", lambda n, f=f, compact=False:
                      page_featured(model, n, f, compact)))
    pages.append(("focus", lambda n: page_focus(model, n)))
    return pages


def render(folder: Path, model: dict, dest: Path | None = None) -> list[str]:
    from playwright.sync_api import sync_playwright

    problems, names = [], []
    with sync_playwright() as p, tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "out"
        out.mkdir()
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        tmp_html = Path(tmp) / "page.html"

        def load(doc: str) -> None:
            tmp_html.write_text(doc, encoding="utf-8")
            page.goto(tmp_html.as_uri())
            page.evaluate("document.fonts.ready")

        def measure(doc: str):
            load(doc)
            box = page.evaluate(LIST_PAGE_JS)
            return box["rows"], box["gap"], box["capacity"]

        for num, (kind, build) in enumerate(plan_pages(model, measure), 1):
            name = f"{num:02d}-{kind}.png"
            load(build(num))
            issues = page.evaluate(FIT_JS)
            if issues and kind.startswith("featured-"):
                load(build(num, compact=True))
                issues = page.evaluate(FIT_JS)
            problems += [f"{name}：{x}" for x in issues]
            page.screenshot(path=str(out / name), clip={"x": 0, "y": 0, "width": W, "height": H})
            names.append(name)
        browser.close()
        if problems:
            # Keep the previous images; the report tells ChatGPT what to fix.
            print("图片生成失败，排版检查未通过：", *problems, sep="\n- ", file=sys.stderr)
            raise SystemExit(1)
        dest = dest or folder / "images"
        dest.mkdir(parents=True, exist_ok=True)
        for old in dest.glob("*.png"):
            if old.name not in names:
                old.unlink()
        for name in names:
            shutil.copyfile(out / name, dest / name)
    return names


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stamp(path: Path) -> tuple[str, dict[str, str]] | None:
    """(data hash, {png name: png hash}) recorded at the last render, or None."""
    if not path.exists():
        return None
    first, *files = path.read_text().splitlines()
    return first.strip(), dict(reversed(ln.split("  ", 1)) for ln in files if "  " in ln)


def frozen(folder: Path, today: dt.date, allow_past: str = "") -> str:
    """Why this issue's images must not be touched, or "" when they may be.

    Images are only (re)generated up to and including the publish date, and only
    when images/ is empty or holds exactly the PNGs this script wrote last time.
    PNGs from anyone else (e.g. ChatGPT before v2.0, or a hand fix) are kept."""
    fm, _ = site.split_front_matter((folder / "issue.md").read_text(encoding="utf-8"))
    publish = site.to_date(fm.get("publish_date")) or site.to_date(folder.name)
    if publish and publish < today and allow_past != folder.name:
        return f"发布日期 {publish} 已过，图片不再改动"
    on_disk = {p.name: p for p in (folder / "images").glob("*.png")}
    if not on_disk:
        return ""
    rec = stamp(folder / "images" / HASH_FILE)
    if rec is None or set(rec[1]) != set(on_disk) or any(
            file_hash(on_disk[n]) != h for n, h in rec[1].items()):
        return "images/ 里已有不是本程序生成（或生成后被改过）的图片，不覆盖"
    return ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("date", nargs="?")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--force", action="store_true",
                        help="render even when the data has not changed (the guard still applies)")
    parser.add_argument("--allow-past", default="", metavar="DATE",
                        help="re-render issue DATE even after its publish date "
                             "(only for an issue not posted yet)")
    parser.add_argument("--out", type=Path,
                        help="write the PNGs to this folder instead, touching nothing in the issue")
    args = parser.parse_args()
    today = dt.datetime.now(site.SGT).date()
    if args.date:
        folder = site.ROOT / "issues" / args.date
        if not (folder / "issue.md").exists():
            print(f"没有 issues/{args.date}/issue.md", file=sys.stderr)
            return 2
    else:
        folder = latest_issue(today)
        if folder is None:
            print("还没有期刊。")
            return 0
    model = build_model(folder)
    if args.out:
        names = render(folder, model, args.out)
        print(f"{folder.name}: rendered {len(names)} images into {args.out}")
        return 0
    reason = frozen(folder, today, args.allow_past)
    digest = model_hash(model)
    rec = stamp(folder / "images" / HASH_FILE)
    up_to_date = bool(reason) or (not args.force and rec is not None and rec[0] == digest)
    if args.check:
        state = f"kept ({reason})" if reason else "up to date" if up_to_date else "need rendering"
        print(f"{folder.name}: images {state}")
        if os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                f.write(f"render={'false' if up_to_date else 'true'}\n")
        return 0
    if reason:
        print(f"{folder.name}: {reason}")
        return 0
    if up_to_date:
        print(f"{folder.name}: images up to date")
        return 0
    names = render(folder, model)
    write_images_list(folder / "issue.md", names)
    (folder / "images" / HASH_FILE).write_text(digest + "\n" + "".join(
        f"{file_hash(folder / 'images' / n)}  {n}\n" for n in names))
    print(f"{folder.name}: rendered {len(names)} images")
    for n in names:
        print(f"  {n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
