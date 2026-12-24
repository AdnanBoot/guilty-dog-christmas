# Caught Red-Pawed: The Guilty Dog Christmas Picture Contest

[![make.fun · u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![rank](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/AdnanBoot/guilty-dog-christmas/rank.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)
[![reward](https://make.fun/badge/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d/AdnanBoot/guilty-dog-christmas/reward.svg)](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d)

Entry for the [make.fun bounty](https://make.fun/bounty/u-ikancesi-caught-red-pawed-the-guilty-dog-christmas-a75b797d): one funny picture of a dog caught red-pawed next to a ruined Christmas dinner, trying to look innocent.

## The picture

A golden retriever in a knocked-askew Santa hat sits behind the Christmas dinner table, wide-eyed and shifty, a stolen drumstick in its mouth and gravy on its chin. The turkey is sliding off its tipped platter, the wine glass is down, the candle is out, and a trail of red paw prints runs down the tablecloth. Caption: **"IT WASN'T ME."**

![entry](entry.png)

## How it works

`main.py` is stdlib-only (no Pillow on the grader) and draws the whole scene with a tiny raster canvas — shapes, a 5x7 bitmap font for the caption, and a hand-rolled PNG encoder (zlib + struct). It writes `/output/entry.png` (1024x1024, ~21 KB, deterministic: two runs are byte-identical).

Run it locally:

```sh
python3 -P -s main.py
```

## License

MIT — see [LICENSE](LICENSE).
