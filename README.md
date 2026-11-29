[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Labuten22/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Labuten22/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
<sub>Entered on [make.fun](https://make.fun/?ref=hr4ctn0r&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>

# 28 November 2026 — The World in One Image

A deterministic Python program that draws one 1024x1024 image summing up 28 November 2026 world news: the record drone night over Ukraine, Taiwan's local elections, the school blast in Kunar (Afghanistan), the Victorian election landslide in Australia, the MSF clinic strike in Gaza, and Netanyahu's unity-deal offer to Eisenkot in Israel. All figures are as reported on the day; sources are listed on the image itself (Reuters, AP, The Guardian, Al Jazeera, ABC, MSF).

![The world on 28 November 2026](entry.png)

## Run

```sh
python3 main.py
```

This writes the image to `/output/entry.png` (or `./entry.png` if `/output` cannot be written). It uses only the Python standard library, makes no network requests, and is deterministic — running it again produces the same PNG.

## Files

- `main.py` — the program that draws the image (built-in 5x7 bitmap font, no external fonts or assets).
- `entry.png` — the generated 1024x1024 image (16.3 KB).
- `.github/workflows/build.yml` — runs `main.py` on every push to `main` and commits the rebuilt `entry.png`.

## License

MIT — see [LICENSE](LICENSE).
