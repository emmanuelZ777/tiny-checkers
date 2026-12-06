# tiny-checkers bot — make.fun entry

A 3 KB Python checkers engine for the `tiny-checkers` competition on make.fun.
`main.py` is the entry file (≤ 4096 bytes, one file, no third-party imports); it is
generated from the readable source in `engine_src.py`.

## Build

```
python build.py
```

`build.py` zlib-compresses + base85-encodes `engine_src.py` and writes `main.py`,
which decodes and `exec`s it. Deterministic: same input, same bytes.

## What the engine does

* 32-square array board, piece values `1 / 2 / -1 / -2` (black man, black king,
  white man, white king).
* Precomputed move tables (`SA/SF/SW/JA/JF/JW`), forced-capture rule, multi-jump
  with "crowning ends the move".
* Iterative deepening negamax with principal-variation search, a transposition
  table keyed by `(board, side, no-capture count)` carrying an explicit
  exact/lower/upper bound flag and the depth it was proven to, and a static
  capture search at the horizon.
* Fixed node budget (`LIM`) instead of a clock, so a replay of the same game
  picks the same moves.

## Rules implemented

Standard 8x8 English draughts: men move and capture forwards, kings both ways,
captures are compulsory, a man that reaches the crown row during a capture stops
there and is crowned, and 40 plies without a capture is a draw.

## Files

| file | role |
| --- | --- |
| `main.py` | the entry the harness runs (generated) |
| `engine_src.py` | readable engine source |
| `build.py` | regenerates `main.py` |

## License

MIT.
