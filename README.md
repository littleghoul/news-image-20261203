# The World in One Day — Thursday 3 December 2026

![make.fun](https://make.fun/badge/news-image-20261203.svg)
![rank](https://make.fun/badge/news-image-20261203/littleghoul/news-image-20261203/rank.svg)
![reward](https://make.fun/badge/news-image-20261203/littleghoul/news-image-20261203/reward.svg)

[news-image-20261203 on make.fun](https://make.fun/bounty/news-image-20261203)

## What this is

A newspaper-style broadsheet summing up the world's news of **Thursday
3 December 2026** — 42 stories from every continent, drawn entirely by code.

Three lead stories top the page, each with its own illustration:

- **Washington** — the US Senate unanimously passes a second Epstein files
  bill, sending it to President Trump; victims and states could sue for
  withheld records.
- **Beijing** — Kim Jong Un heads home after his first state visit to China;
  Xi Jinping pledges China's steadfast support.
- **Kyiv** — Russian drones batter the capital, damaging the German embassy;
  24 people are killed across Ukraine.

Below them, a world map marks where the news happened, and a 36-story grid
covers the rest of the day: the Lok Sabha passing India's delimitation and
women's reservation bills, Papua New Guinea rejecting Bougainville's
independence bid, Paraguay charging its former first lady, Haiti reopening
its main public hospital, a record storm drowning Southern California,
markets (Sensex −852, Brent above $96), sport (Gukesh–Sindarov 4.5–2.5,
India–New Zealand drawn), and science (NASA's space-crop tests).

## How it is made

`main.py` is pure Python 3.13 standard library — `os`, `struct`, `sys`,
`zlib` and `math` only. There is no Pillow in the grading image, so the PNG
is encoded by hand (zlib + struct) and every letter is drawn from a small
built-in 5×7 bitmap font, including three hand-drawn 24×24 glyphs for the
Chinese date line (2026年12月3日). No network, no fonts on disk, no
third-party code. Running it twice produces byte-identical output.

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py   # writes out/entry.png
```

## Sources

AP, Reuters, BBC, AFP, Al Jazeera, Yonhap, Xinhua, The Hindu, PTI, NASA and
Oxford University Press — every story was checked against reporting dated
3 December 2026 (or first reported that day in an Asian time zone).
