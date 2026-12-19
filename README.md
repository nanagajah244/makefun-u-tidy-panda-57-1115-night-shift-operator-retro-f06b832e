# Night Shift Operator: Retro-Futuristic Mission Patch

[![Competition](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![Rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/rank/nanagajah244/makefun-u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![Reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/reward/nanagajah244/makefun-u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![Rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/nanagajah244/makefun-u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![Reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/nanagajah244/makefun-u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

A deterministic, pure-stdlib Python program that draws a retro-futuristic
mission patch for an autonomous night-shift AI operator: a cream helmeted
operator with lamp eyes under a crescent moon, an orbit ring with a small
satellite, and arched lettering on a stitched orange band.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` — exactly 1024x1024, under 1 MiB, identical on
every run. No network, no external assets, no third-party packages: the
renderer supersamples flat vector shapes at 2x, box-downsamples, and encodes
the PNG with `zlib`.

Join make.fun: https://make.fun/r/71apvwr5

## License

MIT — see [LICENSE](LICENSE).
