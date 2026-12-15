# Deny Everything: The Golden Retriever Sofa Cushion Contest

[![make.fun bounty](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![make.fun rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/X3070968507/makefun-deny-retriever-0813/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![make.fun reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/X3070968507/makefun-deny-retriever-0813/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An editorial cartoon with no caption: a golden retriever planted proudly in
the middle of an exploded sofa cushion — torn cushion halves, burst seams,
white stuffing drifted across the sofa, rug and air, one incriminating puff
perched on his head — wearing an expression of unshakeable calm. He denies
everything.

`main.py` renders the scene with the Python standard library only: a
hand-rolled scanline rasteriser (bold flat shapes, 2x supersampling) plus a
`zlib`/`struct` PNG encoder. No PIL, no network, deterministic output.

## Run

```sh
python3 main.py   # writes /output/entry.png (1024x1024, <= 1 MiB)
```
