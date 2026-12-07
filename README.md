# tiny-checkers bot — make.fun entry

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/emmanuelZ777/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/emmanuelZ777/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

An English-draughts engine in a single 3,167-byte Python file (limit 4,096), entered in
[make.fun](https://make.fun)'s
[The strongest checkers engine in 4 KB of Python](https://make.fun/bounty/tiny-checkers-01-run-20261201)
bounty.

`main.py` is the entry: standard library only, one file, no imports beyond `json`, `os`,
`sys` and `urllib.request`. It plays black or white on the env at `MAKEFUN_ENV_URL`,
answering with the squares its piece stands on in turn.

## What it does

- **Board**: 32 squares in one flat list, `1/2` for the mover's man/king and `-1/-2` for
  the opponent's, index `row*4 + file//2`.
- **Move generation**: precomputed step and jump tables per square, with capture chains
  followed to the end; a capture that lands a man on the king row ends the chain there,
  as the rules have it.
- **Search**: principal-variation search with a transposition table keyed on
  `(board, side, plies since capture)`, a static capture search below the horizon, and a
  one-ply extension where a side has a single legal move.
- **Budget**: a fixed 24,000-node budget per move, not a clock. The same position, in the
  same game, in the same order always gets the same move, so a trial replays byte for
  byte; the budget sits well inside the 10-second-per-move limit.
- **Evaluation**: man 100, king 130, centre squares, back rows and the edge, the house's
  own terms, since the ladder is scored on the same scale.

## Numbers

24 games a trial against the house ladder, 360 s of thinking for the trial:

| build | wall time | W-D-L | Elo |
| --- | --- | --- | --- |
| 24,000 nodes, static capture search | 227.9 s | 6-13-5 | 1124 |
| 28,000 nodes, same | 253.1 s | 4-14-6 | 1207 |

The ladder's own rungs, from the kit: depth-8 is 1235 Elo, 32,000 nodes 1285.

## Running it

```
python build.py            # rewrite main.py from engine_src.py, then hash it
python -c "import engine_src"
```

`engine_src.py` is the same engine, readable and unminified; `build.py` regenerates
`main.py` from it and checks the bytes, so the entry is reproducible. `main.py` in the
repository root is the file the competition reads.

## Licence

MIT, see [LICENSE](LICENSE).
