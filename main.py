"""Undervisited radar: rank the games most likely to break out next week.

For every input week /input/<id>.in (JSON {"games": [...]}) write /output/<id>.out,
a JSON list of game ids, best first. Small games (< 25000 visits) are scored by
z = (headroom - predicted gap) / predicted spread, and the list length depends on
how the whole site moved this week (the "quiet-week cut").
"""
import json
import os
from math import log, log1p
from statistics import linear_regression, mean, median, median_high

# Boosted regression trees (depth <= 3). A node is [feature, threshold, left, right];
# go right when features[feature] >= threshold. A leaf is a plain number.
# MEAN_TREES predict 10 * gap(log need) in tenths; SPREAD_TREES predict its spread in hundredths.
MEAN_TREES = [
    [7,1.9,[4,.078,[4,-.049,[4,-.086,-3,-2],[4,-.01,0,1]],[4,.16,[6,12,2,5],[10,.25,4,8]]],[3,.15,[2,-.31,-3,-1],[3,.45,[9,-.26,-6,-5],-9]]],
    [7,2.3,[4,.083,[4,-.026,[4,-.078,-2,-1],[1,3.2,0,1]],[9,-.07,-1,[5,.042,2,4]]],[11,3.6,[3,.41,-3,-5],-1]],
    [7,1.8,[4,.1,[4,.014,[11,.33,1,0],[11,1.9,-1,1]],[10,.13,0,[4,.19,2,4]]],[3,.35,[3,-.22,0,[5,.043,-2,-1]],-3]],
    [9,-.48,[11,2.8,-3,-1],[4,.16,[6,13,[11,1.4,-2,0],[11,.69,3,0]],[7,1.6,[6,13,1,3],0]]],
    [1,7,[6,10,[7,2.6,[4,.03,-1,0],-2],[11,2.5,[9,-.23,-1,1],0]],[0,7.4,-1,-2]],
    [2,.42,[4,.0088,[11,1.7,[6,19,0,2],[4,-.11,-2,0]],[9,-.24,[4,.062,0,-1],[1,3.6,0,1]]],[6,14,-2,-1]],
    [1,2.4,[10,-.062,0,-1],[1,6.8,[5,.077,[4,.18,0,1],[2,-.0089,0,1]],[7,.18,-1,[9,-.2,-1,0]]]],
    [7,.12,[11,.67,1,[9,.12,[7,.043,-1,0],0]],[11,1.3,1,[4,-.067,[11,4.1,-1,0],[2,.42,0,-1]]]],
    [7,.31,[3,.041,[5,.11,[8,4.4,-1,0],-1],[6,14,-1,0]],[11,1.6,1,[9,-.17,0,[4,.17,0,1]]]],
    [5,.077,[7,.32,[2,.0041,0,[5,.063,0,-1]],0],[9,-.28,0,[4,.11,0,1]]],
    [9,-.66,-1,[6,6.8,[2,-.0048,0,[11,3.5,-1,0]],[11,5.3,0,[3,-.037,0,-1]]]],
    [2,.2,[10,.25,[5,.077,0,[11,1.3,1,0]],1],[9,.24,[5,.06,0,-1],0]],
    [7,.12,[11,1.2,[9,-.0038,-1,[6,14,0,1]],[6,12,0,-1]],[11,1.3,0,[11,1.6,1,0]]],
    [1,6.4,[2,-.047,[10,-.1,[11,2.7,-1,0],[11,4.1,1,0]],[4,.16,0,[6,14,0,1]]],[9,.17,[6,23,[6,15,0,-1],0],0]],
    [5,.014,[11,3.2,-1,0],[7,.79,[7,.36,[10,.1,0,-1],[4,.00044,0,1]],[4,.11,[0,4.4,0,-1],0]]],
    [2,-.04,[1,4.9,[4,.017,0,1],0],[6,6.8,[5,.037,0,-1],[4,.13,0,[2,.17,1,0]]]],
    [3,-.01,[6,18,[11,1.3,1,0],[11,2.5,-1,0]],[6,18,[4,.19,[11,1.7,-1,0],0],[11,1.1,1,0]]],
    [11,1.1,[5,.039,[5,.027,0,-1],[6,17,1,0]],[7,.15,[9,-.027,0,-1],[7,.17,1,0]]],
    [3,.0027,[6,28,[6,24,0,1],0],[10,.018,[3,.12,0,-1],[4,-.0054,[11,4.4,0,-1],0]]],
    [11,1.1,[9,-.074,-1,0],[11,1.6,[5,.054,1,0],[9,.22,0,[2,.23,-1,0]]]],
    [11,1.1,[2,.0036,[6,18,[5,.037,0,1],1],0],0],
    [9,.12,[2,.14,[10,.21,0,1],[9,.054,0,-1]],[11,1.3,1,[10,-.074,1,0]]],
    [7,.078,[7,.009,[6,18,[6,9.4,0,-1],1],-1],[7,.2,[9,.054,[6,14,0,1],0],[7,.22,-1,0]]],
    [6,21,[3,-.014,[3,-.022,0,1],0],[10,.001,[5,.09,[5,.06,0,-1],0],[1,4,0,[4,.033,1,0]]]],
]
SPREAD_TREES = [
    [11,1.4,[6,16,42,53],[4,-.029,30,36]],
    [11,1.7,[5,.044,1,9],[4,-.047,-5,0]],
    [11,2.1,[5,.089,2,10],[4,-.012,-2,0]],
    [1,3.8,[4,-.015,-1,-2],[4,-.018,-1,2]],
    [7,2.5,[4,.16,0,7],[4,.19,-3,-6]],
]

SMALL_GAME = 25000   # only games below this many visits can be picks
OFFSET = 32.65       # z = (10 * headroom - mean - OFFSET) / spread
WINDOW = 14          # days of history used per game


def walk(tree, features):
    """Follow one tree down to its leaf value."""
    while isinstance(tree, list):
        feature, threshold, left, right = tree
        tree = right if features[feature] >= threshold else left
    return tree


def slope(values, n):
    """Least-squares slope per day; 0 when the game has too little history."""
    if n <= 2:
        return 0
    return linear_regression(range(len(values)), values)[0]


def game_features(game):
    """The 12 model features of one game (indices used by the trees)."""
    visits = game['visits']
    n = min(WINDOW, game['days_since_release'])
    recent = game['daily_visits'][-n:]
    logs = [log1p(x) for x in recent]
    current = log1p(mean(recent[-3:]))  # level of the last 3 days
    week = log1p(mean(recent[-7:]))     # level of the last 7 days
    return [
        current,                                        # 0
        week,                                           # 1
        slope(logs[-4:], n),                            # 2 short trend
        slope(logs[-7:], n),                            # 3 week trend
        slope(logs, n),                                 # 4 two-week trend
        game['favorites'] / (visits or 1),              # 5 favorite rate
        game['avg_session_min'],                        # 6
        log1p(max(recent)) - log1p(median_high(recent)),  # 7 spikiness
        log(1e5 - visits) - current,                    # 8 log headroom to 100k
        logs[-1] - current,                             # 9 last day vs level
        current - week,                                 # 10 acceleration
        log1p(visits) - current,                        # 11 age in days of current level
    ]


def site_drift(games):
    """Median log change from first to second week over established games."""
    changes = [log1p(sum(g['daily_visits'][7:])) - log1p(sum(g['daily_visits'][:7]))
               for g in games if g['days_since_release'] > 60]
    return median(changes or [0])


def pick_count(drift, scored):
    """Quiet-week cut: how many of the ranked games to output."""
    if drift <= -.104:            # the site shrank: nothing breaks out
        return 0
    if drift < -.01:              # quiet week: only the clear candidates (z > -.75), 2..3
        clear = sum(key < .075 for key, _ in scored)
        return min(3, max(2, clear))
    if drift > .103:              # viral week
        return 10
    return 6


def rank_week(games):
    scored = []
    for game in games:
        if game['visits'] < SMALL_GAME:
            f = game_features(game)
            gap = sum(walk(t, f) for t in MEAN_TREES)
            spread = sum(walk(t, f) for t in SPREAD_TREES)
            # sort key = -z, so the most likely breakout comes first
            scored.append(((f[8] * 10 - gap - OFFSET) / spread, game['id']))
    scored.sort()
    return [game_id for _, game_id in scored[:pick_count(site_drift(games), scored)]]


for name in os.listdir('/input'):
    with open('/input/' + name, 'rb') as fh:
        games = json.load(fh)['games']
    with open('/output/' + name[:-2] + 'out', 'w') as fh:
        json.dump(rank_week(games), fh)
