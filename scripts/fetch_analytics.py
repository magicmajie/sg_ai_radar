#!/usr/bin/env python3
"""Fetch daily page views and visits from Cloudflare Web Analytics.

Usage:
    python3 scripts/fetch_analytics.py            # last 7 days, including today
    python3 scripts/fetch_analytics.py --days 30

Days are Singapore days (00:00-24:00, UTC+8). Bots are excluded, as in the
Cloudflare dashboard. Results are printed and merged into analytics/daily.csv.

Everything private stays on this computer:
- analytics/ is ignored by git. analytics/config.json holds
  {"account_id": "...", "site_tag": "...", "start_date": "YYYY-MM-DD"}.
- The API token (permission: Account > Account Analytics > Read) is read from the
  macOS Keychain item below, or from the CLOUDFLARE_API_TOKEN variable.

Cloudflare keeps full data for 7 days, then about 10% of it, so later numbers are
estimates. A day saved as final is therefore never overwritten. Run this at least
once a week.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "analytics"
CONFIG = DATA_DIR / "config.json"
HISTORY = DATA_DIR / "daily.csv"
API = "https://api.cloudflare.com/client/v4/graphql"
KEYCHAIN_ITEM = "sg-ai-radar-cloudflare"
SGT = dt.timezone(dt.timedelta(hours=8))
FINAL_AFTER = dt.timedelta(hours=2)  # wait for late data before a day is final
MAX_DAYS = 180  # Cloudflare offers the previous six months
BATCH = 7  # days per request
FIELDS = ["date", "page_views", "visits", "sample_interval", "final", "fetched_at"]


def read_token() -> str:
    token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    if token:
        return token
    try:
        found = subprocess.run(
            ["security", "find-generic-password", "-s", KEYCHAIN_ITEM, "-w"],
            capture_output=True, text=True)
    except FileNotFoundError:
        found = None
    if found and found.returncode == 0 and found.stdout.strip():
        return found.stdout.strip()
    sys.exit(f"没有找到 API 令牌。请先存入钥匙串（名称：{KEYCHAIN_ITEM}）。")


def read_config() -> dict:
    try:
        config = json.loads(CONFIG.read_text(encoding="utf-8"))
        dt.date.fromisoformat(config["start_date"])
        if not config["account_id"] or not config["site_tag"]:
            raise ValueError("account_id 或 site_tag 为空")
        return config
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(f"无法读取 {CONFIG}：{e!r}")


def utc(moment: dt.datetime) -> str:
    return moment.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def day_start(day: dt.date) -> dt.datetime:
    return dt.datetime.combine(day, dt.time(), SGT)


def build_query(days: list[dt.date]) -> str:
    """One aliased group per Singapore day, because API dates are UTC."""
    parts = []
    for i, day in enumerate(days):
        start = day_start(day)
        end = start + dt.timedelta(days=1, seconds=-1)
        parts.append(
            f'd{i}: rumPageloadEventsAdaptiveGroups(limit: 1, filter: {{'
            f'siteTag: $site, bot: 0, '
            f'datetime_geq: "{utc(start)}", datetime_leq: "{utc(end)}"}}) '
            f'{{ count avg {{ sampleInterval }} sum {{ visits }} }}')
    return ("query ($account: string!, $site: string!) { viewer { "
            "accounts(filter: {accountTag: $account}) { "
            + " ".join(parts) + " } } }")


def fetch(days: list[dt.date], config: dict, token: str) -> dict[str, dict]:
    body = json.dumps({
        "query": build_query(days),
        "variables": {"account": config["account_id"], "site": config["site_tag"]},
    }).encode()
    request = urllib.request.Request(API, data=body, headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
    except urllib.error.HTTPError as e:
        sys.exit(f"Cloudflare 返回 HTTP {e.code}：{e.read().decode(errors='replace')[:500]}")
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        sys.exit(f"请求失败：{e}")
    if result.get("errors"):
        sys.exit("查询出错：" + "；".join(str(e.get("message")) for e in result["errors"]))
    accounts = ((result.get("data") or {}).get("viewer") or {}).get("accounts") or []
    if not accounts:
        sys.exit("查询没有返回账号数据，请检查 account_id 和令牌权限。")

    now = dt.datetime.now(SGT)
    rows = {}
    for i, day in enumerate(days):
        groups = accounts[0][f"d{i}"]
        group = groups[0] if groups else {}
        ended = day_start(day) + dt.timedelta(days=1)
        rows[day.isoformat()] = {
            "date": day.isoformat(),
            "page_views": str(group.get("count", 0)),
            "visits": str((group.get("sum") or {}).get("visits", 0)),
            "sample_interval": str((group.get("avg") or {}).get("sampleInterval", "")),
            "final": "yes" if now >= ended + FINAL_AFTER else "no",
            "fetched_at": now.isoformat(timespec="seconds"),
        }
    return rows


def load_history() -> dict[str, dict]:
    if not HISTORY.exists():
        return {}
    with HISTORY.open(encoding="utf-8", newline="") as f:
        return {row["date"]: row for row in csv.DictReader(f)}


def save_history(history: dict[str, dict]) -> None:
    temp = HISTORY.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(history[day] for day in sorted(history))
    temp.replace(HISTORY)


def main() -> None:
    parser = argparse.ArgumentParser(description="按天拉取网站访问量")
    parser.add_argument("--days", type=int, default=7, help="最近多少天，包括今天（默认 7）")
    args = parser.parse_args()
    if not 1 <= args.days <= MAX_DAYS:
        parser.error(f"--days 必须在 1 到 {MAX_DAYS} 之间")

    config = read_config()
    today = dt.datetime.now(SGT).date()
    first = max(today - dt.timedelta(days=args.days - 1),
                dt.date.fromisoformat(config["start_date"]))
    days = [first + dt.timedelta(days=i) for i in range((today - first).days + 1)]
    if not days:
        sys.exit("start_date 晚于今天，没有可拉取的日期。")

    history = load_history()
    needed = [d for d in days if history.get(d.isoformat(), {}).get("final") != "yes"]
    if needed:
        token = read_token()
        for i in range(0, len(needed), BATCH):
            history.update(fetch(needed[i:i + BATCH], config, token))
        save_history(history)

    print("日期（新加坡时间）  浏览量  访问次数")
    for day in days:
        row = history[day.isoformat()]
        notes = []
        if row["final"] != "yes":
            notes.append("未满一天或数据未稳定")
        if row["sample_interval"] and float(row["sample_interval"]) > 1:
            notes.append(f"抽样估算，间隔 {row['sample_interval']}")
        suffix = f"  （{'；'.join(notes)}）" if notes else ""
        print(f"{row['date']}  {row['page_views']:>6}  {row['visits']:>6}{suffix}")


if __name__ == "__main__":
    main()
