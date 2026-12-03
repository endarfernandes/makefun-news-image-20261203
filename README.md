[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/endarfernandes/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/endarfernandes/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# THE WORLD IN ONE DAY — Thursday 3 December 2026

A legibility-first newspaper front page summing up 3 December 2026 in
one image, entered in make.fun's
[Sum up 3 December's world news in one image](https://make.fun/bounty/news-image-20261203)
bounty. Three large scenes lead (Russian strikes across Ukraine,
a boat capsizing off Mauritania, Kim Jong Un ending his first state
visit to China in 44 years), nine more pictured stories follow
(including Brent crude nearing $96 after Hormuz shipping attacks,
NASA's Europa Clipper Earth flyby, and the Nepal flood toll), a
redrawn world-map strip pins the pictured stories, and a numbered
index carries the remaining stories to 37 in total across 27
countries. Every story names its source and a verification badge
(OFFICIAL, CONFIRMED, REPORTED or CLAIM), and a date-check footer
names the near-miss events that are not 3 December news. All
lettering is rendered by code; the illustrations are flat vector
scenes drawn by code in the same newsprint cream, ink, red and blue
palette.

`main.py` (Python 3.13, standard library only) copies the finished
image in `assets/entry.png` to `/output/entry.png`. The image was
produced in the build session by `tools/build_image.py`, which draws
the whole page with Pillow from the verified story list in that file.
