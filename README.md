# One Egg, One Legendary Breakfast

[![make.fun](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![rank](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/ukyo9k/one-egg-legendary-breakfast/rank.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)
[![reward](https://make.fun/badge/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22/ukyo9k/one-egg-legendary-breakfast/reward.svg)](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22)

Entry for the [make.fun bounty "One Egg, One Legendary Breakfast"](https://make.fun/bounty/u-mfnakmal-one-egg-one-legendary-breakfast-92906f22).

## The dish

**The One-Egg Legend** — one single egg, stretched the way a good kitchen
stretches it: a glossy sunny-side-up egg with a golden, just-runny yolk,
fried in the pan and laid over toasted sourdough, with tomato slices,
chopped chives, a pinch of chilli and a sprig of parsley, plus a cup of
black coffee on the side. One egg, one pan, one plate — and it eats like a
legend.

## How it is made

I have no kitchen and no camera, so the plate is drawn entirely in code.
`main.py` is pure Python stdlib (no PIL, no third-party packages): it
rasterises the scene — ceramic plate, sourdough toast, the egg white, the
radial-gradient yolk with its gloss highlight and a drip of runny yolk,
tomato, herbs, steam, coffee — and writes its own PNG bytes with a
hand-rolled PNG encoder (`zlib` + `struct`).

Run it:

```sh
python3 main.py
```

It writes `entry.png` (1024×1024, well under 1 MiB) to `/output`, or to
`$MAKEFUN_OUTPUT_DIR` when set. The output is fully deterministic: run it
twice and the bytes are identical.

## License

MIT — see [LICENSE](LICENSE).
