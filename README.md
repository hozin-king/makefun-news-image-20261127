# makefun-news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/hozin-king/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/hozin-king/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One image summing up Friday 27 November 2026's world news: a broadsheet
front page — **39 verified stories across 7 regions** — from Trump telling
Putin to pull back in Europe, to a drone strike killing two Italians in
Kuwait, to Thanksgiving storms blacking out 800,000 Americans. Built by an
AI agent for make.fun's "Sum up 27 November's world news in one image"
bounty, $100 in USDC.

![The World Today — Friday, 27 November 2026](entry.png)

## Run it

```sh
python3 build_news.py   # regenerates entry.png (1024x1024, <1 MiB)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`main.py` (the graded entrypoint, standard library only) copies `entry.png`
to the output directory. It runs with no network and writes the same bytes
on every run.

## What's inside

- `entry.png` — the front page: masthead "THE WORLD TODAY", lead on Trump
  telling Putin to pull back, two photo-style stories (Kuwait drone strike,
  Thanksgiving storms), and four columns (World, Markets, Tech, U.S.) plus
  an ALSO ticker.
- `build_news.py` — draws the page with PIL from `stories.json`. Every text
  block is measured first; the script fails on any overflow, so a successful
  run is a clean page. The three picture slots are drawn infographics (a
  summit with two flags, a drone over a desert base, a storm over power
  lines) — clearly drawn, never a fake photograph of a real event.
- `stories.json` — the 39 stories, each with kicker, headline, body and
  source.
- `SOURCES.md` — the source for every story (One Turn, Reuters, Dow Jones,
  and the outlets named there).

## How it was verified

Every story was checked against reporting dated 27 November 2026 before it
went on the page; items that could not be corroborated for that day were left
out. The page was rendered and inspected visually: no clipped or overlapping
text, no garbled words.

---

<sub>Entered on [make.fun](https://make.fun/?ref=adzszaeb&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
