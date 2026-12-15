#!/usr/bin/env python3
"""Check upcoming events against their official pages, and fix what is wrong.

Usage:
    python3 scripts/check_events.py          # report only
    python3 scripts/check_events.py --fix    # also correct the event files

Runs in GitHub Actions after every push and once a day (.github/workflows/check.yml),
because ChatGPT cannot read Luma's structured data from its sandbox.

For upcoming events registered on Luma, Meetup or Eventbrite it reads the page's
structured data and corrects, where the page is clear:
  start / end                    all three platforms
  status                         Luma registration_availability: waitlist -> waitlist,
                                 sold-out -> full (closed is kept); reopened -> open;
                                 cancelled / postponed (Meetup, Eventbrite)
  price.type / price.note        Luma and Eventbrite
  registration.requires_approval Luma
Confirmed fields are removed from `unverified`, and `verified_at` is set to today
on files that change. Other problems are listed in the report for ChatGPT.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import yaml

import build_site as site

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
SG_ZONES = {"Asia/Singapore", "Singapore"}
TITLE_MAX = 40


# ------------------------------------------------------------------ fetching

class FetchError(Exception):
    pass


def fetch(url: str) -> str:
    last = None
    for attempt in range(3):
        request = urllib.request.Request(url, headers={
            "User-Agent": UA, "Accept-Language": "en-SG,en;q=0.9"})
        try:
            with urllib.request.urlopen(request, timeout=30) as r:
                return r.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                raise FetchError(f"官方页面打不开（HTTP {e.code}）")
            last = f"HTTP {e.code}"
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            last = str(getattr(e, "reason", e))
        time.sleep(2 * (attempt + 1))
    raise FetchError(f"读取失败：{last}")


def sgt(value: str) -> dt.datetime:
    t = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("no time zone")
    return t.astimezone(site.SGT).replace(microsecond=0)


def money(cents_list: list[int], currency: str) -> str:
    cur = (currency or "SGD").upper()
    values = sorted(set(cents_list))
    fmt = lambda c: f"{c / 100:.2f}".rstrip("0").rstrip(".")
    if len(values) == 1:
        return f"{cur} {fmt(values[0])}"
    return f"{cur} {fmt(values[0])}–{fmt(values[-1])}"


def read_luma(page: str) -> dict:
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)
    if not m:
        raise FetchError("页面里没有结构化数据")
    try:
        d = json.loads(m.group(1))["props"]["pageProps"]["initialData"]["data"]
        ev = d["event"]
    except (KeyError, TypeError, ValueError):
        raise FetchError("结构化数据格式变了")
    zone = ev.get("timezone") or ""
    if zone not in SG_ZONES:
        raise FetchError(f"活动时区是 {zone or '未知'}，不是新加坡")
    out = {"start": sgt(ev["start_at"])}
    if ev.get("end_at"):
        out["end"] = sgt(ev["end_at"])
    info = d.get("ticket_info") or {}
    if "require_approval" in info:
        out["requires_approval"] = bool(info["require_approval"])
    types = [t for t in d.get("ticket_types") or [] if isinstance(t, dict) and not t.get("is_hidden")]
    paid = [t for t in types if t.get("cents")]
    has_free = any(t.get("type") == "free" or not t.get("cents") for t in types)
    if info.get("is_free") is True:
        out["price_type"] = "free"
    elif paid and has_free:
        # A free ticket next to paid or donation tickets: a person decides.
        out["price_mixed"] = money([t["cents"] for t in paid], paid[0].get("currency") or "")
    elif info.get("is_free") is False:
        out["price_type"] = "paid"
        if paid and not any(t.get("is_flexible") for t in paid):
            out["price_note"] = money([t["cents"] for t in paid], paid[0].get("currency") or "")
    # registration_availability is what the page's register button shows:
    # "open", "waitlist" (joinable) or "sold-out" ("Registration Closed").
    # waitlist_enabled is only a setting and does not mean the waitlist is open.
    avail = d.get("registration_availability")
    if avail == "waitlist" or (avail == "sold-out" and d.get("waitlist_active")):
        out["status"] = "waitlist"
    elif avail == "sold-out":
        out["status"] = "full"
    elif avail == "open":
        out["status"] = "open"
    elif avail is None and (info.get("is_sold_out") or d.get("sold_out")):
        out["status"] = "waitlist" if d.get("waitlist_active") else "full"
    return out


def json_ld_events(page: str):
    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page, re.S):
        try:
            data = json.loads(html.unescape(block.strip()))
        except ValueError:
            continue
        stack = data if isinstance(data, list) else [data]
        while stack:
            item = stack.pop()
            if isinstance(item, dict):
                if "@graph" in item:
                    stack.extend(item["@graph"])
                kind = item.get("@type")
                kinds = kind if isinstance(kind, list) else [kind]
                if any(isinstance(k, str) and k.endswith("Event") for k in kinds) and item.get("startDate"):
                    yield item


def read_json_ld(page: str, platform: str) -> dict:
    items = list(json_ld_events(page))
    if not items:
        raise FetchError("页面里没有结构化数据")
    item = items[0]
    out = {"start": sgt(item["startDate"])}
    if item.get("endDate"):
        out["end"] = sgt(item["endDate"])
    status = str(item.get("eventStatus") or "")
    if status.endswith("EventCancelled"):
        out["status"] = "cancelled"
    elif status.endswith("EventPostponed"):
        out["status"] = "postponed"
    offers = item.get("offers")
    offers = offers if isinstance(offers, list) else [offers] if isinstance(offers, dict) else []
    if offers and "status" not in out:
        if all(str(o.get("availability", "")).endswith("SoldOut") for o in offers):
            out["status"] = "full"
    if platform == "eventbrite" and offers:
        prices, currency = [], ""
        for o in offers:
            for key in ("price", "lowPrice", "highPrice"):
                try:
                    prices.append(round(float(o[key]) * 100))
                except (KeyError, TypeError, ValueError):
                    pass
            currency = currency or o.get("priceCurrency", "")
        if prices:
            if max(prices) == 0:
                out["price_type"] = "free"
            else:
                out["price_type"] = "paid"
                out["price_note"] = money([p for p in prices if p > 0], currency)
    return out


def read_official(url: str, platform: str) -> dict:
    page = fetch(url)
    if platform == "luma":
        return read_luma(page)
    return read_json_ld(page, platform)


# ------------------------------------------------------------- file editing

def fmt_time(t: dt.datetime) -> str:
    return t.isoformat()


def yaml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


class FrontMatter:
    """Edits single lines of a front matter block, keeping everything else as is."""

    def __init__(self, text: str):
        if not text.startswith("---"):
            raise ValueError("no front matter")
        end = text.index("\n---", 3)
        self.head = text[:end].split("\n")  # first line is '---'
        self.rest = text[end:]

    def text(self) -> str:
        return "\n".join(self.head) + self.rest

    def _find(self, key: str, parent: str | None):
        if parent is None:
            for i, line in enumerate(self.head):
                if re.match(rf"{re.escape(key)}:(\s|$)", line):
                    return i, None
            return None, None
        p = next((i for i, line in enumerate(self.head)
                  if re.match(rf"{re.escape(parent)}:\s*$", line)), None)
        if p is None:
            return None, None
        last = p
        for i in range(p + 1, len(self.head)):
            line = self.head[i]
            if not line.startswith((" ", "\t")):
                break
            last = i
            if re.match(rf"\s+{re.escape(key)}:(\s|$)", line):
                return i, p
        return None, last

    def set(self, key: str, value: str, parent: str | None = None, after: str | None = None) -> None:
        i, anchor = self._find(key, parent)
        if parent is None:
            line = f"{key}: {value}"
            if i is not None:
                self.head[i] = line
                return
            j, _ = self._find(after, None) if after else (None, None)
            self.head.insert((j + 1) if j is not None else len(self.head), line)
            return
        if anchor is None and i is None:
            self.head.append(f"{parent}:")
            anchor = len(self.head) - 1
        line = f"  {key}: {value}"
        if i is not None:
            self.head[i] = line
        else:
            self.head.insert(anchor + 1, line)


# ------------------------------------------------------------------ checking

def compare(fm: dict, official: dict) -> tuple[list[tuple], list[str]]:
    """Return the edits to make and the unverified fields this confirms."""
    edits, confirmed = [], []
    old_start = site.to_dt(fm.get("start"))
    if official["start"] != old_start:
        edits.append(("start", fmt_time(official["start"]), None, None,
                      f"开始时间 {old_start} → {official['start']}"))
    if "end" in official:
        confirmed.append("end")
        old_end = site.to_dt(fm.get("end")) if fm.get("end") else None
        if official["end"] != old_end:
            edits.append(("end", fmt_time(official["end"]), None, "start",
                          f"结束时间 {old_end or '空'} → {official['end']}"))
    status = official.get("status")
    if status:
        confirmed.append("status")
        old = fm.get("status")
        # Only reopen an event that the file says is full or on a waitlist, and
        # keep a person's "closed" when the page just says no more places.
        if status != old and (status != "open" or old in ("full", "waitlist", "unknown")) \
                and not (status == "full" and old == "closed"):
            edits.append(("status", status, None, None, f"报名状态 {old} → {status}"))
    price = fm.get("price") if isinstance(fm.get("price"), dict) else {}
    ptype = official.get("price_type")
    if ptype:
        old_type, old_note = price.get("type"), str(price.get("note") or "").strip()
        if ptype != old_type:
            edits.append(("type", ptype, "price", None, f"费用类型 {old_type} → {ptype}"))
        if ptype == "paid" and official.get("price_note") and (ptype != old_type or not old_note):
            edits.append(("note", yaml_str(official["price_note"]), "price", None,
                          f"费用 {old_note or '空'} → {official['price_note']}"))
        if ptype == "free" and old_type == "paid" and old_note:
            edits.append(("note", '""', "price", None, f"清空费用说明 {old_note}"))
        if official.get("price_note") or ptype == "free":
            confirmed.append("price")
    approval = official.get("requires_approval")
    reg = fm.get("registration") if isinstance(fm.get("registration"), dict) else {}
    if approval is not None and bool(reg.get("requires_approval")) != approval:
        edits.append(("requires_approval", "true" if approval else "false", "registration", None,
                      f"是否需审核 → {'是' if approval else '否'}"))
    return edits, confirmed


def upcoming(today: dt.date):
    for path in sorted((site.ROOT / "events").rglob("*.md")):
        try:
            fm, _ = site.split_front_matter(path.read_text(encoding="utf-8"))
        except (yaml.YAMLError, ValueError):
            continue
        if not isinstance(fm, dict):
            continue
        start = site.to_dt(fm.get("start"))
        if start and start.date() >= today:
            yield path, fm


def check(fix: bool, today: dt.date) -> dict:
    result = {"fixed": [], "problems": [], "checked": 0, "skipped": 0}
    for path, fm in upcoming(today):
        rel = path.relative_to(site.ROOT).as_posix()
        eid = fm.get("id") or path.stem
        title = str(fm.get("title") or "")
        if len(title) > TITLE_MAX and not str(fm.get("display_title") or "").strip():
            result["problems"].append((eid, f"标题超过 {TITLE_MAX} 个字符，需要填 display_title"))
        if fm.get("status") in ("cancelled", "postponed"):
            continue
        reg = fm.get("registration") if isinstance(fm.get("registration"), dict) else {}
        platform, url = reg.get("platform"), str(reg.get("url") or "")
        if platform not in ("luma", "meetup", "eventbrite") or not url.startswith("http"):
            result["skipped"] += 1
            continue
        result["checked"] += 1
        try:
            official = read_official(url, platform)
        except (FetchError, KeyError, ValueError) as e:
            result["problems"].append((eid, f"无法核实：{e}"))
            continue
        edits, confirmed = compare(fm, official)
        price = fm.get("price") if isinstance(fm.get("price"), dict) else {}
        if official.get("price_mixed") and price.get("type") not in ("free", "paid"):
            result["problems"].append((eid, f"官方同时有免费票和付费票（{official['price_mixed']}），"
                                            "请人工确认 price"))
        unverified = [str(u) for u in fm.get("unverified") or []]
        left = [u for u in unverified if u not in confirmed and not (u == "start")]
        if not edits and left == unverified:
            continue
        notes = [e[4] for e in edits]
        if left != unverified:
            notes.append("已确认 " + "、".join(u for u in unverified if u not in left))
        result["fixed"].append((eid, notes))
        if not fix:
            continue
        text = path.read_text(encoding="utf-8")
        doc = FrontMatter(text)
        for key, value, parent, after, _ in edits:
            doc.set(key, value, parent, after)
        if left != unverified:
            doc.set("unverified", "[" + ", ".join(left) + "]")
        doc.set("verified_at", today.isoformat())
        new = doc.text()
        try:
            check_fm, _ = site.split_front_matter(new)
            assert isinstance(check_fm, dict) and site.to_dt(check_fm["start"]) == official["start"]
        except Exception as e:  # never write a file we cannot read back
            result["fixed"].pop()
            result["problems"].append((eid, f"自动修正失败，文件未改：{e}"))
            continue
        path.write_text(new, encoding="utf-8")
        print(f"fixed {rel}: {'; '.join(notes)}")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="核实即将举行的活动并修正")
    parser.add_argument("--fix", action="store_true", help="把官方页面上的信息写回活动文件")
    parser.add_argument("--json", type=Path, help="把结果写成 JSON，供 auto_issue.py 生成报告")
    args = parser.parse_args()
    today = dt.datetime.now(site.SGT).date()
    result = check(args.fix, today)
    print(f"核实 {result['checked']} 场，修正 {len(result['fixed'])} 场，"
          f"问题 {len(result['problems'])} 条，无法自动核实的平台 {result['skipped']} 场")
    for eid, msg in result["problems"]:
        print(f"  ! {eid}: {msg}")
    if args.json:
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
