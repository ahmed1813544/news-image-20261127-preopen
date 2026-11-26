[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/ahmed1813544/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/ahmed1813544/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

# The World in One Day — 27 November 2026

A [make.fun](https://make.fun/bounty/news-image-20261127) entry: a program that draws
one 1024×1024 image summing up the world news of **Friday 27 November 2026** —
a newspaper front page with six illustrated stories, drawn entirely in code
with the Python standard library (no third-party packages, no network, no
copied images).

## The day's six stories

1. **Storm stops Macy's parade (USA)** — the 100th Macy's Thanksgiving Day
   Parade postponed for the first time ever as a Thanksgiving storm battered
   the US East Coast; 550,000+ homes and businesses lost power, with coastal
   flooding from Virginia to New Jersey. *(AP, Reuters, WSJ, CNN)*
2. **Ukraine grid warning (Ukraine)** — President Zelenskyy warned Russia was
   completing preparations for a new mass strike on Ukraine's power grid and
   other critical services, as crews raced to restore power in six regions.
   *(AP, Kyiv Independent)*
3. **Bangkok refinery blast (Thailand)** — an explosion and fire at the
   Bangchak oil refinery in Bangkok injured 9 people, three critically, and
   forced nearby residents to evacuate; all production was halted. *(CNN, Al
   Jazeera)*
4. **Cairo tanker fire (Egypt)** — a fuel tanker overturned and burst into
   flames on Cairo's ring road, killing 31 people and injuring 21; the driver
   was detained. *(AP, Reuters)*
5. **Black Friday (USA / world)** — Black Friday, 27 November: 126 million
   Americans expected to shop, with a record $12.9 billion in US online
   spending forecast. *(NRF, Adobe Analytics)*
6. **UK migration at a 30-year low (UK)** — net migration fell to 77,000 in
   the year to June, the lowest since 1997 outside the pandemic, down about
   90% from the 2023 peak. *(ONS via Reuters)*

Also in the news that day: EU leaders split over a €45 billion loan to
Ukraine; the Pittsburgh Steelers released quarterback Aaron Rodgers.

## How to run

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

The program draws the page with a hand-rolled rasterizer and a built-in 5×7
bitmap font, then encodes the PNG itself (stdlib `zlib`/`struct` only). It is
fully deterministic: two runs write byte-identical files (verified —
23,236 bytes, 1024×1024, ≤ 1 MiB).

## License

MIT — see [LICENSE](LICENSE).
