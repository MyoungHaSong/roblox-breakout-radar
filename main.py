import json, os
from math import log, log1p
from statistics import *

M, S = json.load(open(__file__[:-7] + 'model.json'))


def w(T):
    s = 0
    for t in T:
        while type(t) == list:
            t = t[2 + (f[t[0]] >= t[1])]
        s += t
    return s


for name in os.listdir('/input'):
    games = json.load(open('/input/' + name, 'rb'))['games']
    d = median([log1p(sum(g['daily_visits'][7:])) - log1p(sum(g['daily_visits'][:7]))
                for g in games if g['days_since_release'] > 60] or [0])
    top = []
    for g in games:
        v = g['visits']
        if v < 25000:
            n = min(14, g['days_since_release'])
            a = g['daily_visits'][-n:]
            l = [*map(log1p, a)]
            s = lambda y: n > 2 and linear_regression(range(len(y)), y)[0]
            c = log1p(mean(a[-3:]))
            e = log1p(mean(a[-7:]))
            f = [c, e, s(l[-4:]), s(l[-7:]), s(l), g['favorites'] / (v or 1), g['avg_session_min'],
                 log1p(max(a)) - log1p(median_high(a)), log(1e5 - v) - c, l[-1] - c, c - e, log1p(v) - c]
            top.append(((f[8] * 10 - w(M) - 32.65) / w(S), g['id']))
    top.sort()
    c = sum(s < .0625 for s, _ in top)
    k = d > -.104 and (d < -.01 and min(3, max(2, c)) or d > .103 and 10 or 6)
    json.dump([i for _, i in top[:k]], open('/output/' + name[:-3] + '.out', 'w'))
