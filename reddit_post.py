#!/usr/bin/env python3
"""Read one public Reddit post (title, body, media link, top comments) by URL.

Read-only. Uses Reddit's OAuth application-only flow (client_credentials),
so it never acts as a user: no posting, voting or messaging.

Usage:
    REDDIT_CLIENT_ID=... REDDIT_CLIENT_SECRET=... REDDIT_USERNAME=... \
        python3 reddit_post.py https://www.reddit.com/r/<sub>/comments/<id>/...

Options:
    --comments N   number of top-level comments to print (default 10)
    --json         print the fields as JSON instead of text

Nothing is stored: output goes to stdout only.
"""
import argparse
import base64
import json
import os
import re
import sys
import urllib.parse
import urllib.request

VERSION = "0.1.0"
TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
API = "https://oauth.reddit.com"


def user_agent() -> str:
    user = os.environ.get("REDDIT_USERNAME", "unknown")
    return f"script:reddit-post-reader:v{VERSION} (by /u/{user})"


def post_id(url: str) -> str:
    """Extract the base36 post id from a Reddit post URL or a bare id."""
    m = re.search(r"/comments/([a-z0-9]+)", url) or re.fullmatch(r"(?:t3_)?([a-z0-9]+)", url.strip())
    if not m:
        sys.exit(f"Not a Reddit post URL: {url}")
    return m.group(1)


def token() -> str:
    cid = os.environ.get("REDDIT_CLIENT_ID")
    secret = os.environ.get("REDDIT_CLIENT_SECRET")
    if not cid or not secret:
        sys.exit("Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET.")
    auth = base64.b64encode(f"{cid}:{secret}".encode()).decode()
    req = urllib.request.Request(
        TOKEN_URL,
        data=urllib.parse.urlencode({"grant_type": "client_credentials"}).encode(),
        headers={"Authorization": f"Basic {auth}", "User-Agent": user_agent()},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)["access_token"]


def fetch(pid: str, limit: int) -> list:
    req = urllib.request.Request(
        f"{API}/comments/{pid}?limit={limit}&depth=1&raw_json=1",
        headers={"Authorization": f"Bearer {token()}", "User-Agent": user_agent()},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def media_url(p: dict) -> str | None:
    video = (p.get("secure_media") or p.get("media") or {}).get("reddit_video") or {}
    return video.get("fallback_url") or p.get("url_overridden_by_dest") or None


def parse(listing: list, limit: int) -> dict:
    p = listing[0]["data"]["children"][0]["data"]
    comments = [
        {"author": c["data"].get("author"), "score": c["data"].get("score"), "body": c["data"].get("body", "")}
        for c in listing[1]["data"]["children"]
        if c.get("kind") == "t1"
    ][:limit]
    return {
        "title": p.get("title"),
        "author": p.get("author"),
        "subreddit": p.get("subreddit_name_prefixed"),
        "created_utc": p.get("created_utc"),
        "permalink": "https://www.reddit.com" + p.get("permalink", ""),
        "body": p.get("selftext", ""),
        "media": media_url(p),
        "domain": p.get("domain"),
        "score": p.get("score"),
        "num_comments": p.get("num_comments"),
        "comments": comments,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("url")
    ap.add_argument("--comments", type=int, default=10)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    post = parse(fetch(post_id(a.url), a.comments), a.comments)
    if a.json:
        print(json.dumps(post, ensure_ascii=False, indent=2))
        return
    print(f"{post['title']}\n{post['subreddit']} · u/{post['author']} · {post['score']} points")
    print(post["permalink"])
    if post["media"]:
        print(f"media: {post['media']} ({post['domain']})")
    if post["body"]:
        print(f"\n{post['body']}")
    print(f"\n--- top comments ({post['num_comments']} total) ---")
    for c in post["comments"]:
        print(f"\nu/{c['author']} ({c['score']}):\n{c['body']}")


if __name__ == "__main__":
    main()
