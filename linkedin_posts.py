"""Search public LinkedIn posts by keyword from Python and export them to CSV.

Usage
-----
    export APIFY_TOKEN=...            # Windows PowerShell: $env:APIFY_TOKEN="..."
    python linkedin_posts.py "product launch" "we are hiring"
    python linkedin_posts.py "looking for a web designer" --window week --min-likes 5
    python linkedin_posts.py --author https://www.linkedin.com/company/microsoft --max-posts 10

For each public post: author, author type (person or company), followers, reactions,
comments, post type, headline, hashtags and the search phrase that found it. Prints a
per-phrase summary and the most engaged posts, and writes one row per post to a CSV.
No LinkedIn login is used; only what LinkedIn shows to logged-out visitors.
"""
import argparse
import csv
import os
import sys
from statistics import mean

from apify_client import ApifyClient

ACTOR_ID = "transparent_meteorite/linkedin-posts-search"
CSV_FIELDS = [
    "publishedAt", "postUrl", "authorName", "authorType", "authorFollowers", "likes",
    "comments", "reposts", "mediaType", "headline", "hashtags", "sourceInput",
]


def run_actor(token: str, run_input: dict) -> list[dict]:
    """Start the actor, wait for it to finish, return the dataset rows.

    Works with apify-client 1.x/2.x (call() returns a dict) and 3.x (returns a model).
    """
    client = ApifyClient(token)
    run = client.actor(ACTOR_ID).call(run_input=run_input)
    if run is None:
        sys.exit("The actor run did not start.")
    if isinstance(run, dict):
        status, dataset_id = run.get("status"), run.get("defaultDatasetId")
    else:
        status, dataset_id = run.status, run.default_dataset_id
    status = str(getattr(status, "value", status))
    if status != "SUCCEEDED":
        sys.exit(f"The actor run ended with status {status}.")
    return list(client.dataset(dataset_id).iterate_items())


def flat(value):
    """Lists become 'a | b' so they fit in one CSV cell."""
    if isinstance(value, list):
        return " | ".join(str(v) for v in value)
    return value


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("queries", nargs="*", help="search phrases; use quotes inside for an exact phrase")
    p.add_argument("--author", nargs="*", default=[], help="company or profile URLs whose posts to read")
    p.add_argument("--window", default="month", choices=["any", "24h", "week", "month", "year"], help="only posts from this window")
    p.add_argument("--max-posts", type=int, default=20, help="posts per phrase or author")
    p.add_argument("--type", dest="content_type", default="any",
                   choices=["any", "text", "image", "video", "document", "article", "reshare"], help="keep only this post type")
    p.add_argument("--min-likes", type=int, default=0, help="skip posts with fewer reactions (skipped posts are not charged)")
    p.add_argument("--no-comments", action="store_true", help="do not collect the public comments on each post")
    p.add_argument("--max", type=int, default=200, help="hard stop for the whole run (you pay per post)")
    p.add_argument("--csv", default="linkedin_posts.csv")
    a = p.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # emoji in post text on a Windows console

    token = os.getenv("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify console > Settings > API & Integrations).")
    if not a.queries and not a.author:
        sys.exit("Give at least one search phrase or --author URL.")

    run_input = {
        "postedLimit": a.window,
        "maxPosts": a.max_posts,
        "contentType": a.content_type,
        "minLikes": a.min_likes,
        "scrapeComments": not a.no_comments,
        "maxPostsTotal": a.max,
    }
    if a.queries:
        run_input["searchQueries"] = a.queries
    if a.author:
        run_input["authorUrls"] = a.author

    posts = run_actor(token, run_input)

    with open(a.csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for row in posts:
            w.writerow({k: flat(row.get(k)) for k in CSV_FIELDS})
    print(f"{len(posts)} posts -> {a.csv}\n")

    by_source = {}
    for r in posts:
        by_source.setdefault(r.get("sourceInput") or "-", []).append(r)
    print(f"  {'search / source':<28}{'posts':>6}{'avg likes':>11}{'company':>9}{'person':>8}")
    for src, rows in by_source.items():
        likes = [r.get("likes") or 0 for r in rows]
        company = sum(1 for r in rows if r.get("authorType") == "company")
        print(f"  {str(src)[:27]:<28}{len(rows):>6}{mean(likes):>11.1f}{company:>9}{len(rows) - company:>8}")

    print("\nMost engaged posts (reactions + comments):")
    print(f"  {'likes':>6}{'comments':>9}  {'author':<8}{'followers':>10}  headline")
    ranked = sorted(posts, key=lambda r: (r.get("likes") or 0) + (r.get("comments") or 0), reverse=True)
    for r in ranked[:5]:
        followers = r.get("authorFollowers")
        followers = f"{followers:,}" if isinstance(followers, int) else "-"
        print(f"  {(r.get('likes') or 0):>6}{(r.get('comments') or 0):>9}  {str(r.get('authorType')):<8}{followers:>10}  {str(r.get('headline'))[:52]}")


if __name__ == "__main__":
    main()
