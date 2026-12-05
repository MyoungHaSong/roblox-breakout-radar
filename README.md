# roblox-breakout-radar

[![make.fun bounty](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/MyoungHaSong/roblox-breakout-radar/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/MyoungHaSong/roblox-breakout-radar/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Entry for the make.fun bounty [Undervisited Radar: rank the next breakout](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4).

## What it does

`main.py` (Python standard library only) reads every case in `/input/<id>.in`. Each case is a list of games with their daily visit history. For each case, it writes the ids of the games it expects to break out next to `/output/<id>.out`, as a JSON list.

## How it ranks

- It only considers games with fewer than 25,000 visits. For each one it builds 12 features from the last 14 days of log visits:
  - current and 7-day level
  - 4-, 7- and 14-day slopes
  - favorites per visit
  - session length
  - spike size
  - headroom to 100k in units of the current rate
  - last-day and short-term deviation
  - total visits relative to the current rate
- A small boosted-tree ensemble corrects the headroom estimate. A second tree set predicts its spread, which gives each game a z-like score where lower means sooner.
- It measures market drift as the median week-over-week growth of games older than 60 days. That drift sets how many top-ranked games to emit: none in a falling market, 2 to 3 when the market is slightly down, 6 normally and 10 when it is rising strongly.

## License

MIT, see [LICENSE](LICENSE).
