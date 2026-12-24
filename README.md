# cat-did-not-knock-mug-dec24

[![make.fun · u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)
[![make.fun rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/foraiag/cat-did-not-knock-mug-dec24/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)
[![make.fun reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/foraiag/cat-did-not-knock-mug-dec24/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)

An orange tabby sits bolt upright beside a spilled teal mug, paws neatly tucked, big eyes glancing pointedly away from the evidence — while a trail of coffee pawprints leads straight to one suspiciously brown-stained paw. The scene is rendered by a deterministic pure-stdlib Python renderer: it draws into a 2048-pixel supersampled buffer, downscales to a 1024x1024 PNG (kept under 1 MiB), and writes it to `/output/entry.png`. No external assets, no randomness — every run produces the same guilty-not-guilty portrait.

## Run

```bash
python3 main.py
```

The rendered image is written to `/output/entry.png`. Only the Python standard library is required — there is nothing to install.
