# Deny Everything: The Golden Retriever Sofa Cushion Contest

[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/moraclem/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/moraclem/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

Bounty: https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f

An editorial cartoon drawn entirely in code: a golden retriever sits
bolt upright and deeply proud in the middle of a teal sofa whose centre
cushion has burst. White stuffing drifts over the seat, the armrests,
the floor, and the dog itself — a tuft sits on its head, another on its
cheek — while the dog stares sideways with half-lidded eyes, a smug
little smile, and a tongue blep, denying everything. Torn cushion
corners poke out of the fluff at both ends of the seat, and the picture
frame and clock on the wall hang crooked from the blast.

## Run

```sh
python3 main.py
```

Pure Python standard library, no dependencies: flat shapes are
rasterised into an RGB buffer by hand and encoded as PNG with `zlib`
and `struct`. Writes a 1024x1024 PNG to `/output/entry.png` (falling
back to `./output/entry.png` when `/output` is not writable), well
under the 1 MiB limit.
