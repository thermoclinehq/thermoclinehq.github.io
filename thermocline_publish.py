#!/usr/bin/env python3
"""Thermocline — announce a published report.

Telegram: posts the radar chart (caption = title + link), then the thread as one message, via the Bot API.
X and Farcaster: automated posting is paid (X API since 2026; Farcaster needs a Neynar plan and an on-chain signer),
   so this only prints "open in X" / "open in Farcaster" links for manual posting
   (to the GitHub Actions run summary when GITHUB_STEP_SUMMARY is set).

Usage: python3 thermocline_publish.py DATE [--dry-run] [--force]
Env:   TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID (channel username like @thermoclinehq, or numeric id)
       Without them Telegram is skipped with a warning (not an error), so CI works before the bot exists.
Every post is recorded in log/published.json: a re-run never posts twice unless --force.
A report still carrying the editor placeholder is refused.
"""
import datetime as dt
import json
import os
import subprocess
import sys

from thermocline_report import LOG, REPORTS, SITE_URL, farcaster_cast, x_intent

PUBLISHED = os.path.join(LOG, "published.json")
TG_TEXT_LIMIT, TG_CAPTION_LIMIT = 4096, 1024


def telegram(method, token, fields, files=None):
    # curl, not urllib: same approach as the fetcher (no Python SSL certificate issues on macOS)
    cmd = ["curl", "-sS", "--max-time", "60", f"https://api.telegram.org/bot{token}/{method}"]
    for k, v in fields.items():
        cmd += ["--form-string", f"{k}={v}"]
    for k, path in (files or {}).items():
        cmd += ["-F", f"{k}=@{path}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try:
        resp = json.loads(r.stdout)
    except json.JSONDecodeError:
        sys.exit(f"telegram {method}: no JSON response (curl exit {r.returncode}: {r.stderr.strip()[:200]})")
    if not resp.get("ok"):
        sys.exit(f"telegram {method}: {resp.get('description', 'unknown error')}")
    return resp["result"]


def summary(lines):
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a") as f:
            f.write("\n".join(lines) + "\n")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    date, dry, force = args[0], "--dry-run" in sys.argv, "--force" in sys.argv

    report = os.path.join(REPORTS, f"{date}-thermocline-report.md")
    with open(report) as f:
        md = f.read()
    if "<!-- EDITOR:" in md:
        sys.exit(f"{os.path.basename(report)} has no editor's take: not publishing.")
    with open(os.path.join(REPORTS, f"{date}-thread.txt")) as f:
        posts = [p.strip() for p in f.read().split("\n\n---\n\n") if p.strip()]
    png = os.path.join(REPORTS, f"{date}-radar.png")
    title = md.split("\n", 1)[0].lstrip("# ").strip()
    url = f"{SITE_URL}/reports/{date}-thermocline-report.html"
    caption = f"{title}\n{url}"
    text = "\n\n".join(posts)
    if len(text) > TG_TEXT_LIMIT or len(caption) > TG_CAPTION_LIMIT:
        sys.exit(f"Telegram limits exceeded: text {len(text)}/{TG_TEXT_LIMIT}, caption {len(caption)}/{TG_CAPTION_LIMIT}")

    # X: links for manual posting
    x_lines = [f"## Post {title} on X", "", "Post 1/ first, then each next one as a reply to the previous.", ""]
    x_lines += [f"{i}. [open in X]({x_intent(p)}) — {p.splitlines()[0][:80]}…" for i, p in enumerate(posts, 1)]
    cast, cast_link = farcaster_cast(posts, date)
    x_lines += ["", "## Post on Farcaster", "", f"One cast with the report (and its chart) attached: [open in Farcaster]({cast_link})"]
    summary(x_lines)

    published = {}
    if os.path.exists(PUBLISHED):
        with open(PUBLISHED) as f:
            published = json.load(f)
    if published.get(date, {}).get("telegram") and not force:
        print(f"Telegram: {date} already posted on {published[date]['telegram']['posted_at']}; use --force to repost.")
        return 0
    if dry:
        print(f"[dry run] photo: {os.path.basename(png) if os.path.exists(png) else '-'}\n[dry run] caption:\n{caption}\n"
              f"[dry run] message ({len(text)} chars):\n{text}")
        return 0
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print("::warning::TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set: Telegram skipped.")
        summary(["", "**Telegram skipped:** bot secrets not set."])
        return 0

    ids = []
    if os.path.exists(png):
        ids.append(telegram("sendPhoto", token, {"chat_id": chat, "caption": caption}, {"photo": png})["message_id"])
    ids.append(telegram("sendMessage", token, {"chat_id": chat, "text": text,
                                               "link_preview_options": '{"is_disabled": true}'})["message_id"])
    published.setdefault(date, {})["telegram"] = {"posted_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                                  "chat": chat, "message_ids": ids}
    os.makedirs(LOG, exist_ok=True)
    with open(PUBLISHED, "w") as f:
        json.dump(published, f, indent=1)
    print(f"Telegram: posted {date} to {chat} (messages {ids}).")
    summary(["", f"**Telegram:** posted to {chat}."])
    return 0


if __name__ == "__main__":
    sys.exit(main())
