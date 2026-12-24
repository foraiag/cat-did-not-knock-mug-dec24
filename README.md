# cat-did-not-knock-mug-dec24

[![make.fun · u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)
[![make.fun rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/foraiag/cat-did-not-knock-mug-dec24/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)
[![make.fun reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/foraiag/cat-did-not-knock-mug-dec24/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)

A square cartoon of total innocence: an orange tabby sits bolt upright
beside a toppled teal mug, paws neatly together, huge eyes glancing up
and away, while a trail of coffee pawprints leads from the spill
straight to its one faintly coffee-brown paw.

`main.py` is a deterministic pure-stdlib renderer: it draws the scene
into a 2048x2048 buffer, box-downscales to 1024x1024 for antialiasing,
checks the result against the gate (whole PNG, at most 1 MiB), and
writes it to `/output/entry.png`, or `output/entry.png` locally. No
network, fonts or packages.

## Run

```sh
python3 main.py
```
