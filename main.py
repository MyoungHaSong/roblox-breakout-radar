import json, math, os

L = math.log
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
    # platform drift: median 7-day change of the established games
    r = sorted(L((sum(g['daily_visits'][7:]) + 1) / (sum(g['daily_visits'][:7]) + 1))
               for g in games if g['visits'] >= 25000 and g['days_since_release'] > 60)
    d = r and (r[len(r) // 2] + r[~len(r) // 2]) / 2 or 0
    top = []
    for g in games:
        v = g['visits']
        if v < 25000:
            n = min(len(g['daily_visits']), g['days_since_release'])
            a = g['daily_visits'][-n:]
            l = [L(x + 1) for x in a]
            c = L(sum(a[-3:]) / len(a[-3:]) + 1)
            e = L(sum(a[-7:]) / len(a[-7:]) + 1)
            f = [c, e, slope(l[-4:]), slope(l[-7:]), slope(l), g['favorites'] / (v or 1), g['avg_session_min'],
                 L((max(a) + 1) / (sorted(a)[n // 2] + 1)), L(1e5 - v) - c, l[-1] - c, c - e, L(v + 1) - c]
            # predicted log 30-day visits over what the game still needs to reach 100,000
            top.append((f[8] - M['b'] - sum(tree(t, f) for t in M['t']), g['id']))
    top.sort()
    # kind of week from the drift: nothing breaks out / quiet (2-4) / normal (4-8) / viral (11-18)
    c = sum(s < .5 for s, _ in top)
    k = d > -.115 and (d < -.012 and min(3, max(2, c)) or d > .1 and 10 or min(10, max(4, c)))
    json.dump([i for _, i in top[:k]], open('/output/' + name[:-3] + '.out', 'w'))
