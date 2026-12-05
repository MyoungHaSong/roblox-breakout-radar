# roblox-breakout-radar

[![make.fun bounty](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/MyoungHaSong/roblox-breakout-radar/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/MyoungHaSong/roblox-breakout-radar/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Entry for the make.fun bounty [Undervisited Radar: rank the next breakout](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4).

## What it does

`main.py` uses only the Python standard library. It reads every week snapshot `/input/<id>.in`, which holds a list of games with their daily visit history. For each snapshot it writes `/output/<id>.out`: a JSON list of the game ids it expects to break out next, best first.

## How it ranks

1. **Candidates.** Only games with fewer than 25,000 visits are scored.
2. **Features.** It builds 12 features from each game's last 14 days (fewer for new games):
   - the 3-day and 7-day log levels
   - the log-visit slopes over 4, 7 and 14 days
   - favorites per visit and session length
   - spike size: the log of the max day minus the log of the median day
   - headroom: log(100,000 - visits) minus the 3-day level
   - the last day and the 3-day level minus the 7-day level
   - log total visits minus the 3-day level
3. **Mean model.** 24 boosted regression trees (depth up to 3, integer leaves in tenths) predict how far the game falls short of the headroom estimate.
4. **Spread model.** 5 depth-2 trees (leaves in hundredths) predict the size of that error for this game.
5. **Score.** Each game is ranked by `(10 * headroom - mean - 32.65) / spread`. This is a z-score: the lowest values are the games most likely to reach 100k first.
6. **Quiet-week cut.** Site drift is the median growth from the first week to the second for games older than 60 days. The drift sets the list length:

   | Drift | Games listed |
   | --- | --- |
   | -0.104 or less (falling market) | none |
   | above -0.104 and below -0.01 (quiet week) | only clear candidates with key < 0.075, which means z above about -0.75; between 2 and 3 games |
   | from -0.01 up to 0.103 | 6 |
   | above 0.103 (viral week) | 10 |

The trees are stored as nested lists `[feature, threshold, left, right]`. The model goes right when `feature >= threshold`. A recursive one-line lambda walks each tree.

## Checks

- On the 13 public practice snapshots, the entry scores 100/100 with the kit checker logic.
- On those snapshots plus 200 fuzzed snapshots, outputs are byte-identical to the previous release, r17.
- A smaller spread model with only the first 3 trees was tested. It changed 54 of 213 outputs, though the practice score stayed at 100/100. In the earlier simulation, a 3-tree spread model scored 86.75 / 86.71 on the synthetic sets, compared with 86.73 / 86.85 for 5 trees. It saved 73 bytes but was not better, so the 5-tree spread model stays.

## License

MIT, see [LICENSE](LICENSE).
