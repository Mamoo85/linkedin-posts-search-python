# Search LinkedIn posts by keyword in Python

Search public LinkedIn posts by keyword, company or author from Python: post text, author and author type, followers, reactions, comments, post type, hashtags and the phrase that found each post. Exports one row per post to CSV and prints a per-phrase summary. No LinkedIn login.

```
$ python linkedin_posts.py "product launch" "we are hiring"
54 posts -> linkedin_posts.csv

  search / source              posts  avg likes  company  person
  product launch                  24       50.8        5      19
  we are hiring                   30       32.4       10      20

Most engaged posts (reactions + comments):
   likes comments  author   followers  headline
     397      180  person       6,267  FORKOFF now plans every product launch strategy for 
     262       61  person      20,686  Today, we’re introducing Open Sidekick.
     177       14  person     141,146  A product launch shouldn’t need a full video product
     153       23  person      20,718  We're hiring Product Managers at Outset.
     105        8  person       1,406  We are hiring and I am the Hiring Manager!
```
(Real actor rows from a run on 13 November 2026, replayed through this script by the offline test in `tests/`. The rows are in [`examples/sample_rows.json`](examples/sample_rows.json). Commenter names are removed and email addresses in post text are masked. Numbers change over time; yours will differ.)

> **Disclosure:** I build and maintain the Apify actor this script calls, [LinkedIn Posts Search](https://apify.com/transparent_meteorite/linkedin-posts-search?fpr=rnmakg). It is a paid, pay-per-result actor (check the Pricing tab for the current rate), and links to Apify in this README carry my referral code. The script itself is MIT licensed. Drafted with AI assistance; the code was checked against the saved rows, not a live run.

## Is there a free way?

For a handful of phrases, use LinkedIn's own search with the Posts filter while logged in and copy the results. LinkedIn's official APIs are built for managing your own pages and posts and for approved partners, not for keyword search over other people's posts.

The actor fills the gap when you need many phrases, repeated runs or the data in a table. It reads only public posts.

Typical uses: market and competitor research, finding people who post about a topic, and tracking launches or hiring announcements.

## Quick start

1. Create a free Apify account ([apify.com](https://apify.com/?fpr=rnmakg)). The free plan includes monthly platform credit.
2. Copy your API token from **Console > Settings > API & Integrations**.
3. Run:

```bash
git clone https://github.com/Mamoo85/linkedin-posts-search-python
cd linkedin-posts-search-python
pip install -r requirements.txt
export APIFY_TOKEN=your_token          # PowerShell: $env:APIFY_TOKEN="your_token"
python linkedin_posts.py "product launch" "we are hiring"
```

## Options

| Flag | Meaning | Default |
|---|---|---|
| `queries` | Search phrases (quote the phrase) | |
| `--author` | Company or profile URLs whose posts to read | |
| `--window` | `any`, `24h`, `week`, `month` or `year` | `month` |
| `--max-posts` | Posts per phrase or author | `20` |
| `--type` | `any`, `text`, `image`, `video`, `document`, `article` or `reshare` | `any` |
| `--min-likes` | Skip posts with fewer reactions (skipped posts are not charged) | `0` |
| `--no-comments` | Do not collect public comments | off |
| `--max` | Hard stop for the whole run | `200` |
| `--csv` | Output path | `linkedin_posts.csv` |

The flags map to the actor's `searchQueries`, `authorUrls`, `postedLimit`, `maxPosts`, `contentType`, `minLikes`, `scrapeComments` and `maxPostsTotal` inputs.

## Output columns

`publishedAt, postUrl, authorName, authorType, authorFollowers, likes, comments, reposts, mediaType, headline, hashtags, sourceInput`

List fields are joined with ` | `. The actor returns more, including the full post text, the author URL, a video transcript when there is one, and the comments; add field names to `CSV_FIELDS` if you need them.

## Limits

- Only public posts that a logged-out visitor can see.
- Keyword search returns what LinkedIn surfaces for the phrase, not every post.
- Many results are from sellers and recruiters, not buyers; filter with `--type` and `--min-likes`.
- Likes and comments are counts at scrape time.
- Posts and comments are by people. Check the privacy rules that apply before you store or contact them.

## Cost

The actor is pay-per-result. See the actor's Pricing tab for the current rate. The `--max` style caps in this script exist so a typo cannot start a large run.

## Tests

`python -m unittest discover -s tests -v` runs the script against a fake Apify client that returns the real rows in `examples/sample_rows.json`. It checks both the apify-client 1.x/2.x and 3.x return types and that every input field sent exists in the actor's input schema. It does not call Apify.

## Related

- [LinkedIn Posts Search on Apify](https://apify.com/transparent_meteorite/linkedin-posts-search?fpr=rnmakg)
- Tutorial: [Search LinkedIn posts by keyword from Python](https://mamoo85.github.io/open-data-actors/articles/search-linkedin-posts-python.html)

Questions or a field you need? Open an issue here.
