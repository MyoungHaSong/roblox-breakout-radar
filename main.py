import json
import math
from pathlib import Path

INPUT = Path('/input')
OUTPUT = Path('/output')
VISIT_LIMIT = 25000
TARGET_VISITS = 1e5
MINIMUM_AGE = 4
ESTABLISHED_AGE = 60
SPIKE_LIMIT = 1
DRIFT_THRESHOLDS = ((-0.686, 2), (-0.077, 4), (0.721, 4))

for path in INPUT.glob('*.in'):
    snapshot = json.loads(path.read_text())
    scores = {}
    drifts = [0]
    for game in snapshot['games']:
        age = game['days_since_release']
        history = [math.log(count + 1) for count in game['daily_visits'][-age:]]
        half = len(history) // 2
        late = sum(history[-half:])
        early = sum(history[:half])
        # Established games estimate the platform's background growth.
        if age > ESTABLISHED_AGE:
            drifts.append(late - early)
        visits = game['visits']
        if visits >= VISIT_LIMIT or age <= MINIMUM_AGE:
            continue
        if any(right - left >= SPIKE_LIMIT for left, right in zip(history, history[1:])):
            continue
        favorites = game['favorites']
        scores[game['id']] = math.log((TARGET_VISITS - visits) ** 2 * (visits + 1) / (favorites + 1)) - (7 * late - 5 * early) / half
    # Upper median and stable score ordering preserve the input tie order.
    drift = sorted(drifts)[len(drifts) // 2]
    count = sum(size for threshold, size in DRIFT_THRESHOLDS if drift > threshold)
    picks = sorted(scores, key=scores.get)[:count]
    (OUTPUT / (path.stem + '.out')).write_text(json.dumps(picks))
