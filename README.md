# The World in One Day — Thursday 26 November 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b54-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b54-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**,
for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126).

## What is in the image

- **Layout V52** — three hero columns side by side on top (art box,
  headline, deck, WHY IT MATTERS, stat strip), 10 cards in 2 columns
  x 5 rows, a full-width world-map strip with 12 pins, ALSO in
  3 columns, a timeline, and a footer. The map draws real continent
  outlines (longitude equirectangular, latitude Mercator) with each
  pin at its story's true location, and its header carries the legend
  "RED DOT = STORY SITE". The footer carries the tag legend
  "[C] CONFIRMED · [R] REPORTED · [CL] CLAIM / 25 NOV EVENT".
- **50 stories** (3 heroes + 10 cards + 37 ALSO items) across 10+
  regions: the United States, the Gulf, Gaza/Israel, Ukraine, Russia,
  Indonesia, the United Kingdom, Germany, Thailand, North Korea,
  Malaysia, Kenya, Belarus, Estonia, Saudi Arabia and China.
- **Hero trio:** the 100th Macy's Thanksgiving Parade postponed by
  weather for the first time; the IRGC claim that two tankers were
  hit by mines off Hormuz (one supertanker carrying over 2M barrels);
  global markets rebounding on Trump's tariff salvo.
- **DATE CHECK** in the masthead: only events of 26 Nov 2026 are shown
  as that day's news. COP31 failing (22 Nov), Shenzhou-24 (25 Nov)
  and the Cairo tanker explosion, 31 dead (25 Nov) are explicitly
  excluded.
- Every card and ALSO item carries a literal **[C]**, **[R]** or
  **[CL]** tag (confirmed / reported / claim or 25 Nov event).

## How it is built

- `gen.py` renders `entry.png` at build time with Pillow
  (1024x1024, under 1 MiB). All text is measured with PIL font
  metrics; nothing is truncated and no ellipsis is used.
- `main.py` is standard-library only: it copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR` byte for byte.

## Verification

- `entry.png` sha256:
  `f81b3ebe7a471d0aa46cd3baa975b1da0739afdcfd7a26d04ceda53a1f4dbeb6`
- `entry.png` size: 172150 bytes, 1024x1024 px.
- `gen.py` internal asserts pass (date divider clear of the date text,
  map label boxes pairwise disjoint, dots >=9 px from label boxes,
  dot-dot >=18 px, zero red pixels inside label boxes, 50 stories).
- Stdlib-venv simulation: run `main.py` in a venv without Pillow,
  from a different working directory, into an empty output dir, with
  a read-only copy of the repo; exit 0 and the output sha256 matches
  the one above. **Sim run 27 Nov 12:39 WIB: PASS, exit 0,
  sha256 `f81b3ebe7a471d0aa46cd3baa975b1da0739afdcfd7a26d04ceda53a1f4dbeb6`.**
  (Ronde 2: hanya 2 tag ALSO diubah — Nvidia [CL]→[C], Indonesia [R]→[C];
  sim sebelumnya 12:33 WIB juga PASS pada sha ronde 1.)

## License

MIT — see `LICENSE`.
