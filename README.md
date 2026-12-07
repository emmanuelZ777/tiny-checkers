# tiny-checkers bot — make.fun entry

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/emmanuelZ777/tiny-checkers/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/emmanuelZ777/tiny-checkers/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

An English-draughts engine in one 3,167-byte Python file (cap 4,096), entered in
[make.fun](https://make.fun)'s
[The strongest checkers engine in 4 KB of Python](https://make.fun/bounty/tiny-checkers-01-run-20261201)
bounty.

`main.py` is the whole entry: standard library only. It talks to the env at
`MAKEFUN_ENV_URL`, asking for the game in play and answering with the squares its
piece stands on in turn.

- 32 squares in one flat list; precomputed step and jump tables, capture chains
  followed to the end, a man landing on the king row ending the chain there.
- Principal-variation search with a transposition table keyed on board, side and
  plies since capture; a static capture search below the horizon; a one-ply
  extension where a side has a single legal move.
- A fixed 24,000-node budget, not a clock: the same position always gets the same
  move, so a trial replays exactly, and the budget sits well inside the 10 s a move.
- Evaluation on the house ladder's own terms: man 100, king 130, centre, back row
  and edge.

Local gauntlet, 24 games a trial: 4-13-5-2 and 6-13-5, Elo 1124 to 1207 on the
house scale, against depth-8 (1235) and 32,000 nodes (1285) rungs.

MIT, see [LICENSE](LICENSE).
