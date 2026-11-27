# THE WORLD TODAY — Friday 27 November 2026

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/news-image-20261127)
[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/release/python-3130/)
[![entry.png](https://img.shields.io/badge/entry.png-1024x1024-green.svg)](https://make.fun/bounty/news-image-20261127)

A one-page newspaper front page summing up the world's news of
**Friday 27 November 2026**, built for the
[make.fun bounty](https://make.fun/bounty/news-image-20261127)
"Sum up 27 November's world news in one image".

## The day in one image

- **Lead 1 — Kuwait drone strike kills 2 Italians.** Iran denies it
  launched the drone that hit Kuwait; Kuwait calls it an attack on
  its soil. (NYT, BBC, NDTV)
- **Lead 2 — Trump to Putin: pull back.** Trump urges Putin to end
  the war in Europe; he also seeks a probe into "fake" GDP figures.
- **Lead 3 — New Zealand decides.** Final count due today, with
  ~400,000 special votes; the coalition holds a slim 67 of 131 seats.
- **The day in numbers:** 2 killed in Kuwait, 45bn euro Ukraine loan,
  67 of 131 NZ seats, 400K special votes, 100th Macy's parade,
  12K Ebola cases.
- **Grid:** Gaza response, Black Friday after the storm, EU split on
  the 45bn loan, Jazan refinery attack, Depardieu to stand trial,
  Musk's two SpaceX shares per US child.
- **Also + map:** Vietnam trade race, BBC appeal, Batumi halt,
  Steelers v Broncos, Mecca alliance, Ramaphosa, Sooryavanshi 204\*,
  Ebola, Ibiza tanker, chess Game 3 — with a world map and numbered pins.
- **Date check + left out:** every story above was first reported
  Friday 27 November 2026; older news (Bangkok fire, Hormuz hits,
  Gaza stall, Cairo fire, Shenzhou-24) is listed as left out, not used.

## How it works

`main.py` (Python 3.13, standard library only — no PIL on the grader)
draws the whole front page: a 5x7 bitmap font, rectangles, lines,
polygons and a starburst for the illustrations, then encodes a PNG
from scratch with `zlib`. It writes one image to
`$MAKEFUN_OUTPUT_DIR/entry.png` (1024x1024, under 1 MiB).
Deterministic — no time, no randomness, no network — so two runs are
byte-identical.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Entry

- Program: `main.py` at the repository root
- Output: `/output/entry.png` (1024x1024 PNG, <= 1 MiB)
- License: MIT
