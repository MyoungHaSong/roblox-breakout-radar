# Undervisited radar: rank the games under 25,000 visits likeliest to pass 100,000 within 30 days.
import json
import math
import os

INPUT_DIR = '/input'
OUTPUT_DIR = '/output'
VISIT_CAP = 25000          # only games below this many visits may be listed
TARGET = 1e5               # the breakout line (a float, so the need term is float arithmetic)
MIN_AGE_DAYS = 4           # younger games have too little history to judge
OLD_AGE_DAYS = 60          # games older than this measure the week-wide drift
MAX_DAILY_LOG_JUMP = 1     # a day-over-day log jump this large marks a one-off spike
LATE_WEIGHT = 7            # momentum = (LATE_WEIGHT * late - EARLY_WEIGHT * early) / half
EARLY_WEIGHT = 5
# Drift cut points (median late-minus-early log sum of old games) and how many ids to list.
DRIFT_CUTS = (-0.686, -0.077, 0.721)
LIST_SIZES = (0, 2, 6, 10)


def list_size(drift):
    """A cold week lists nothing; warmer weeks list more ids."""
    size = LIST_SIZES[0]
    for cut, n in zip(DRIFT_CUTS, LIST_SIZES[1:]):
        if drift > cut:
            size = n
    return size


def rank_snapshot(snapshot):
    scores = {}
    drifts = [0]  # the zero seed keeps the median defined for a week with no old games
    for game in snapshot['games']:
        visits = game['visits']
        favorites = game['favorites']
        age = game['days_since_release']
        daily = game['daily_visits'][-age:]
        logs = [math.log(x + 1) for x in daily]
        half = len(logs) // 2
        late = sum(logs[-half:])
        early = sum(logs[:half])
        if age > OLD_AGE_DAYS:
            drifts.append(late - early)
        if visits >= VISIT_CAP or age <= MIN_AGE_DAYS:
            continue
        biggest_jump = max(b - a for a, b in zip(logs, logs[1:]))
        if biggest_jump >= MAX_DAILY_LOG_JUMP:
            continue
        # Lower is better: visits still needed (squared), weighed by visits per favorite,
        # minus the recent momentum of daily visits.
        need = (TARGET - visits) ** 2 * (visits + 1) / (favorites + 1)
        scores[game['id']] = math.log(need) - (late * LATE_WEIGHT - early * EARLY_WEIGHT) / half
    drift = sorted(drifts)[len(drifts) // 2]
    return sorted(scores, key=scores.get)[:list_size(drift)]


for name in os.listdir(INPUT_DIR):
    with open(os.path.join(INPUT_DIR, name)) as f:
        snapshot = json.load(f)
    ranked = rank_snapshot(snapshot)
    out_name = name[:-2] + 'out'  # <id>.in -> <id>.out
    with open(os.path.join(OUTPUT_DIR, out_name), 'w') as f:
        json.dump(ranked, f)
