# The World in One Picture — Friday 27 November 2026

[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/c/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/Erwinsays12/makefun-news-image-27-v2/rank.svg)](https://make.fun/c/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/Erwinsays12/makefun-news-image-27-v2/reward.svg)](https://make.fun/c/news-image-20261127)

Entry for the [news-image-20261127](https://make.fun/c/news-image-20261127)
competition on make.fun: one image summing up the world's news of
Friday 27 November 2026.

## The image

A newspaper front page, drawn from scratch in pure-stdlib Python:
masthead `THE WORLD IN ONE PICTURE / FRIDAY 27 NOVEMBER 2026` and six
story cards, each with a hand-drawn geometric icon, a headline and one
factual subline, plus a footer of two more stories of the day.

1. **New Zealand decides** — final election count due today; the
   coalition leads 67 of 131 seats.
2. **Black Friday** — US stores open 6am for the year's biggest
   shopping day.
3. **Storm hits Thanksgiving** — Macy's parade postponed; 800,000+
   without power.
4. **Islamabad talks** — Pakistan, Saudi Arabia and Turkey open a
   defence-pact meeting.
5. **Kim vows more nukes** — North Korea to build more nuclear weapons.
6. **Sport: cricket** — second Test, NZ v India, begins in Christchurch.

Also in the footer: Ramaphosa wins his court bid in South Africa, and
Sinner is out of the Australian Open 2027 with a knee injury. Every
story is drawn from reports published on 27 November 2026 (Newstalk ZB,
Reuters, BBC, NYT).

## How it runs

`main.py` (Python 3.13, standard library only, no network) draws the
1024×1024 PNG with its own rasteriser, its own 5×7 bitmap font and its
own PNG encoder, and writes it to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output/entry.png`). Two runs produce byte-identical output.

```
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see `LICENSE`.
