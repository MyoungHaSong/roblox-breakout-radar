"""Undervisited radar: rank the games most likely to break out next week.

Each /input/<week>.in is a JSON snapshot {"snapshot_date", "games": [...]}.
For every snapshot we write /output/<week>.out: a JSON list of game ids,
best candidate first.  The list may be empty; its length is chosen from how
the whole market is moving this week.
"""
import json
import math
import os

IN_DIR = '/input'
OUT_DIR = '/output'

BREAKOUT_VISITS = 1e5        # the visit count a breakout game has to reach
MAX_VISITS = 25e3            # games already this big are not "undervisited"
MIN_AGE = 4                  # brand-new games (age <= 4 days) are too noisy
MATURE_AGE = 60              # games older than this describe the market drift
MAX_LOG_JUMP = 1             # a day-over-day jump of 1 in log1p(visits) = spike, not growth
RECENT_WEIGHT = 7            # weight of the recent half of the daily history
EARLY_WEIGHT = 5             # weight of the early half (subtracted)

# (drift threshold, ids added once the weekly drift is above it)
LIST_STEPS = ((-.686, 2), (-.077, 4), (.721, 4))


def half_sums(game):
    """log1p of the daily visits over the game's lifetime window, split in halves.

    Returns (recent half sum, early half sum, half length, logs)."""
    logs = [math.log(x + 1) for x in game['daily_visits'][-game['days_since_release']:]]
    half = len(logs) // 2
    return sum(logs[-half:]), sum(logs[:half]), half, logs


def has_spike(logs):
    """True when some day jumps by MAX_LOG_JUMP or more over the day before."""
    return max(later - earlier for earlier, later in zip(logs, logs[1:])) >= MAX_LOG_JUMP


def score(game, recent, early, half):
    """Lower is better.

    Room left to the breakout line (squared) times visits per favourite, in
    log space, minus a weighted growth term: a game far from the line with few
    favourites per visit and a rising daily curve ranks first."""
    visits = game['visits']
    room = (BREAKOUT_VISITS - visits) ** 2 * (visits + 1) / (game['favorites'] + 1)
    growth = (recent * RECENT_WEIGHT - early * EARLY_WEIGHT) / half
    return math.log(room) - growth


def rank_week(games):
    scores = {}
    drifts = [0]                     # seeded with 0 so the median always exists
    for game in games:
        recent, early, half, logs = half_sums(game)
        age = game['days_since_release']
        if age > MATURE_AGE:
            drifts.append(recent - early)
        if game['visits'] < MAX_VISITS and age > MIN_AGE and not has_spike(logs):
            scores[game['id']] = score(game, recent, early, half)

    drift = sorted(drifts)[len(drifts) // 2]
    size = sum(step for cut, step in LIST_STEPS if drift > cut)
    return sorted(scores, key=scores.get)[:size]


for name in os.listdir(IN_DIR):
    with open(os.path.join(IN_DIR, name)) as f:
        week = json.load(f)
    with open(os.path.join(OUT_DIR, name[:-2] + 'out'), 'w') as f:
        json.dump(rank_week(week['games']), f)
