#!/usr/bin/env python3
"""
vibe_check.py — Find high-engagement content about tech job market metrics.

No paid APIs. Sources:
  • HackerNews   — Algolia API, zero auth, zero cost
  • Reddit       — Public JSON endpoints, zero auth needed
  • Google News  — RSS feed, zero auth
  • YouTube      — Data API v3 (optional; FREE quota 10k units/day)
                   Get a free key: https://console.cloud.google.com
                   Set env var: export YOUTUBE_API_KEY=your_key_here
                   Or pass: python vibe_check.py --yt-key YOUR_KEY

Usage:
    python vibe_check.py
    python vibe_check.py --query "software developer jobs 2025"
    python vibe_check.py --top 20
"""

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

# ── helpers ──────────────────────────────────────────────────────────────────

def _get(url, label="request", timeout=15):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "vibecheck/1.0 (content research; non-commercial)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        print(f"  [warn] {label}: HTTP {e.code}", file=sys.stderr)
    except urllib.error.URLError as e:
        print(f"  [warn] {label}: {e.reason}", file=sys.stderr)
    except Exception as e:
        print(f"  [warn] {label}: {e}", file=sys.stderr)
    return None


def _fmt_num(n):
    if n is None:
        return "?"
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n/1_000:.1f}k"
    return str(n)


def _trunc(s, n=90):
    s = s.strip().replace("\n", " ")
    return s[:n] + "…" if len(s) > n else s


# ── HackerNews (Algolia) ──────────────────────────────────────────────────────

def hn_search(query, n=15):
    """Search HN stories/comments via Algolia. Returns list of result dicts."""
    q = urllib.parse.quote(query)
    url = (
        f"https://hn.algolia.com/api/v1/search"
        f"?query={q}&tags=story&hitsPerPage={n}"
        f"&numericFilters=created_at_i%3E{int(datetime(2023,1,1,tzinfo=timezone.utc).timestamp())}"
    )
    raw = _get(url, "HN Algolia")
    if not raw:
        return []
    data = json.loads(raw)
    results = []
    for h in data.get("hits", []):
        results.append({
            "source": "HackerNews",
            "title": h.get("title", "(no title)"),
            "url": h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}",
            "score": h.get("points", 0),
            "comments": h.get("num_comments", 0),
            "date": (h.get("created_at") or "")[:10],
            "engagement": (h.get("points") or 0) + (h.get("num_comments") or 0) * 2,
        })
    return results


# ── Reddit ─────────────────────────────────────────────────────────────────────

REDDIT_SUBS = [
    "cscareerquestions",
    "programming",
    "dataisbeautiful",
    "MachineLearning",
    "ExperiencedDevs",
    "webdev",
]

def reddit_search(query, subreddit=None, n=10):
    """Search Reddit posts via public JSON (no API key)."""
    q = urllib.parse.quote(query)
    if subreddit:
        url = f"https://www.reddit.com/r/{subreddit}/search.json?q={q}&sort=top&t=year&limit={n}&restrict_sr=1"
    else:
        url = f"https://www.reddit.com/search.json?q={q}&sort=top&t=year&limit={n}"
    raw = _get(url, f"Reddit/{subreddit or 'all'}")
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return []
    results = []
    for post in data.get("data", {}).get("children", []):
        d = post.get("data", {})
        results.append({
            "source": f"Reddit/r/{d.get('subreddit', '?')}",
            "title": d.get("title", "(no title)"),
            "url": "https://reddit.com" + d.get("permalink", ""),
            "score": d.get("score", 0),
            "comments": d.get("num_comments", 0),
            "date": datetime.fromtimestamp(d.get("created_utc", 0), tz=timezone.utc).strftime("%Y-%m-%d"),
            "engagement": (d.get("score") or 0) + (d.get("num_comments") or 0) * 3,
        })
    return results


def reddit_multi(query, n_per_sub=5):
    results = []
    for sub in REDDIT_SUBS:
        results.extend(reddit_search(query, subreddit=sub, n=n_per_sub))
    return results


# ── Google News RSS ────────────────────────────────────────────────────────────

def gnews_search(query, n=10):
    """Fetch Google News RSS. No key needed. Engagement = recency proxy only."""
    q = urllib.parse.quote(query)
    url = f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"
    raw = _get(url, "GNews RSS")
    if not raw:
        return []
    try:
        root = ET.fromstring(raw)
    except ET.ParseError:
        return []
    results = []
    for item in root.iter("item"):
        title = item.findtext("title", "").strip()
        link = item.findtext("link", "").strip()
        pub = item.findtext("pubDate", "")[:16]
        source_el = item.find("{http://purl.org/rss/1.0/modules/content/}encoded")
        src_name = ""
        src_el = item.find("source")
        if src_el is not None:
            src_name = src_el.text or ""
        results.append({
            "source": f"News/{src_name}" if src_name else "Google News",
            "title": title,
            "url": link,
            "score": None,
            "comments": None,
            "date": pub,
            "engagement": None,  # RSS gives no engagement data
        })
        if len(results) >= n:
            break
    return results


# ── YouTube (optional, free API key) ──────────────────────────────────────────

def youtube_search(query, api_key, n=10):
    """Search YouTube for videos. Requires free Google Cloud API key."""
    q = urllib.parse.quote(query)
    search_url = (
        f"https://www.googleapis.com/youtube/v3/search"
        f"?part=snippet&q={q}&type=video&maxResults={n}"
        f"&relevanceLanguage=en&order=viewCount&key={api_key}"
    )
    raw = _get(search_url, "YouTube search")
    if not raw:
        return []
    data = json.loads(raw)
    if "error" in data:
        print(f"  [warn] YouTube API: {data['error'].get('message','unknown error')}", file=sys.stderr)
        return []
    video_ids = [item["id"]["videoId"] for item in data.get("items", []) if item.get("id", {}).get("videoId")]
    if not video_ids:
        return []
    # Fetch stats for all video IDs in one call (1 unit)
    stats_url = (
        f"https://www.googleapis.com/youtube/v3/videos"
        f"?part=snippet,statistics&id={','.join(video_ids)}&key={api_key}"
    )
    raw2 = _get(stats_url, "YouTube stats")
    if not raw2:
        return []
    data2 = json.loads(raw2)
    results = []
    for v in data2.get("items", []):
        snip = v.get("snippet", {})
        stats = v.get("statistics", {})
        views = int(stats.get("viewCount", 0))
        likes = int(stats.get("likeCount", 0))
        comms = int(stats.get("commentCount", 0))
        results.append({
            "source": "YouTube",
            "title": snip.get("title", "(no title)"),
            "url": f"https://youtube.com/watch?v={v['id']}",
            "score": views,
            "comments": comms,
            "date": snip.get("publishedAt", "")[:10],
            "engagement": views + likes * 10 + comms * 20,
            "channel": snip.get("channelTitle", ""),
        })
    return results


# ── display ────────────────────────────────────────────────────────────────────

def print_results(results, top_n=15, label=""):
    ranked = sorted([r for r in results if r.get("engagement") is not None],
                    key=lambda r: r["engagement"], reverse=True)
    no_score = [r for r in results if r.get("engagement") is None]

    if label:
        print(f"\n{'='*70}")
        print(f"  {label}")
        print(f"{'='*70}")

    if not ranked and not no_score:
        print("  (no results)")
        return

    shown = 0
    for r in ranked[:top_n]:
        score_str = f"score:{_fmt_num(r['score'])}  comments:{_fmt_num(r['comments'])}"
        channel = f"  [{r.get('channel','')}]" if r.get("channel") else ""
        print(f"\n  [{r['source']}] {r['date']}{channel}")
        print(f"  {r['title']}")
        print(f"  {r['url']}")
        print(f"  {score_str}")
        shown += 1

    if no_score:
        print(f"\n  — Recent news (no engagement data) —")
        for r in no_score[:5]:
            print(f"  [{r['date']}] {_trunc(r['title'], 80)}")
            print(f"  {r['url']}")


# ── main ───────────────────────────────────────────────────────────────────────

QUERIES = [
    "software developer jobs decline 2024 2025",
    "tech layoffs interest rates data",
    "AI replacing software engineers data",
    "software engineer job market metrics",
    "tech hiring freeze recovery 2025",
]

def main():
    parser = argparse.ArgumentParser(description="Vibe-check: find high-engagement content on tech job metrics.")
    parser.add_argument("--query", "-q", default=None, help="Single custom query instead of defaults")
    parser.add_argument("--top", "-t", type=int, default=10, help="Top N results per source (default 10)")
    parser.add_argument("--yt-key", default=os.environ.get("YOUTUBE_API_KEY", ""), help="YouTube Data API v3 key (free)")
    parser.add_argument("--no-reddit", action="store_true")
    parser.add_argument("--no-hn", action="store_true")
    parser.add_argument("--no-news", action="store_true")
    args = parser.parse_args()

    queries = [args.query] if args.query else QUERIES

    all_hn = []
    all_reddit = []
    all_news = []
    all_yt = []

    for q in queries:
        print(f"\n>> Searching: \"{q}\"")
        if not args.no_hn:
            print("  -> HackerNews...")
            all_hn.extend(hn_search(q, n=args.top))
        if not args.no_reddit:
            print("  -> Reddit...")
            all_reddit.extend(reddit_multi(q, n_per_sub=3))
        if not args.no_news:
            print("  -> Google News RSS...")
            all_news.extend(gnews_search(q, n=5))
        if args.yt_key:
            print("  -> YouTube...")
            all_yt.extend(youtube_search(q, args.yt_key, n=args.top))

    # Deduplicate by URL
    def dedupe(items):
        seen = set()
        out = []
        for r in items:
            if r["url"] not in seen:
                seen.add(r["url"])
                out.append(r)
        return out

    all_hn = dedupe(all_hn)
    all_reddit = dedupe(all_reddit)
    all_news = dedupe(all_news)
    all_yt = dedupe(all_yt)

    print_results(all_hn,    top_n=args.top, label="HACKER NEWS -- Top by engagement (points + comments*2)")
    print_results(all_reddit, top_n=args.top, label="REDDIT -- Top by engagement (score + comments*3)")
    if all_yt:
        print_results(all_yt, top_n=args.top, label="YOUTUBE -- Top by engagement (views + likes*10 + comments*20)")
    print_results(all_news,  top_n=args.top, label="GOOGLE NEWS -- Recent articles (no engagement score)")

    # Summary vibe
    total = len(all_hn) + len(all_reddit) + len(all_yt)
    print(f"\n{'='*70}")
    print(f"  VIBE CHECK SUMMARY")
    print(f"{'='*70}")
    print(f"  HN results:     {len(all_hn)}")
    print(f"  Reddit results: {len(all_reddit)}")
    print(f"  News results:   {len(all_news)}")
    print(f"  YouTube:        {len(all_yt)}  {'(add --yt-key to enable)' if not args.yt_key else ''}")
    if total > 0:
        all_scored = sorted(
            [r for r in all_hn + all_reddit + all_yt if r.get("engagement")],
            key=lambda r: r["engagement"], reverse=True
        )
        if all_scored:
            print(f"\n  TOP POST OVERALL:")
            top = all_scored[0]
            print(f"     [{top['source']}] {top['title']}")
            print(f"     {top['url']}")
    print()


if __name__ == "__main__":
    main()
