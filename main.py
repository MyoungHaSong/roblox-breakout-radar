import json, os
from math import log

M = json.load(open(__file__[:-7] + 'model.json'))


def slope(y):
    n = len(y)
    m = (n - 1) / 2
    a = sum(y) / n
    return n > 2 and sum((i - m) * (v - a) for i, v in enumerate(y)) / sum((i - m) ** 2 for i in range(n))


def tree(t, f):
    while type(t) == list:
        t = t[2 + (f[t[0]] >= t[1])]
    return t


for name in os.listdir('/input'):
    games = json.load(open('/input/' + name))['games']
    r = sorted(log((sum(g['daily_visits'][7:]) + 1) / (sum(g['daily_visits'][:7]) + 1))
               for g in games if g['visits'] >= 25000 and g['days_since_release'] > 60)
    d = r and (r[len(r) // 2] + r[~len(r) // 2]) / 2 or 0
    top = []
    for g in games:
        v = g['visits']
        if v < 25000:
            n = min(len(g['daily_visits']), g['days_since_release'])
            a = g['daily_visits'][-n:]
            l = [log(x + 1) for x in a]
            c = log(sum(a[-3:]) / len(a[-3:]) + 1)
            e = log(sum(a[-7:]) / len(a[-7:]) + 1)
            f = [c, e, slope(l[-4:]), slope(l[-7:]), slope(l), g['favorites'] / (v or 1), g['avg_session_min'],
                 log((max(a) + 1) / (sorted(a)[n // 2] + 1)), log(1e5 - v) - c, l[-1] - c, c - e, log(v + 1) - c]
            top.append((f[8] - M['b'] - sum(tree(t, f) for t in M['t']), g['id']))
    top.sort()
    c = sum(s < .5 for s, _ in top)
    k = d > -.115 and (d < -.012 and min(3, max(2, c)) or d > .1 and 10 or min(10, max(4, c)))
    json.dump([i for _, i in top[:k]], open('/output/' + name[:-3] + '.out', 'w'))
