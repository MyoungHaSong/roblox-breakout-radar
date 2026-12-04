import json, math, os

D_NONE, D_QUIET, D_VIRAL, M_SURE = -0.115, -0.012, 0.1, -0.5


def slope(ys):
    n = len(ys)
    if n < 3:
        return 0.0
    xm = (n - 1) / 2
    ym = sum(ys) / n
    return sum((i - xm) * (y - ym) for i, y in enumerate(ys)) / sum((i - xm) ** 2 for i in range(n))


def feats(g):
    dv = g['daily_visits']
    age = g['days_since_release']
    n = min(len(dv), age)
    a = dv[len(dv) - n:]
    l = [math.log(v + 1) for v in a]
    l3 = math.log(sum(a[-3:]) / len(a[-3:]) + 1)
    l7 = math.log(sum(a[-7:]) / len(a[-7:]) + 1)
    mx = max(a)
    md = sorted(a)[n // 2]
    return [l[-1], l3, l7, slope(l[-4:]), slope(l[-7:]), slope(l), n, math.log(age),
            g['favorites'] / max(1, g['visits']), g['avg_session_min'], math.log((mx + 1) / (md + 1)),
            n - 1 - a.index(mx), math.log(100000 - g['visits']) - l3, l[-1] - l3, l3 - l7,
            math.log(g['visits'] + 1) - l3]


def tree(t, f):
    while isinstance(t, list):
        t = t[2] if f[t[0]] < t[1] else t[3]
    return t


def drift(games):
    r = sorted(math.log((sum(g['daily_visits'][7:]) + 1) / (sum(g['daily_visits'][:7]) + 1))
               for g in games if g['visits'] >= 25000 and g['days_since_release'] > 60)
    if not r:
        return 0.0
    m = len(r) // 2
    return r[m] if len(r) % 2 else (r[m - 1] + r[m]) / 2


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    model = json.load(open(os.path.join(here, 'model.json')))
    for name in sorted(os.listdir('/input')):
        if not name.endswith('.in'):
            continue
        snap = json.load(open(os.path.join('/input', name), encoding='utf-8'))
        games = snap['games']
        d = drift(games)
        scored = []
        for g in games:
            if g['visits'] >= 25000:
                continue
            f = feats(g)
            s = model['b'] + sum(tree(t, f) for t in model['t']) - f[12]
            scored.append((-s, g['id']))
        scored.sort()
        # platform drift tells the kind of week: falling hard = nothing breaks out, falling = quiet (2-4 breakouts),
        # flat = normal (4-8), rising = viral (11-18); within a kind, list the games the model is fairly sure of
        c = sum(s < -M_SURE for s, _ in scored)
        k = 0 if d < D_NONE else min(3, max(2, c)) if d < D_QUIET else 10 if d > D_VIRAL else min(10, max(4, c))
        with open(os.path.join('/output', name[:-3] + '.out'), 'w') as o:
            json.dump([i for _, i in scored[:k]], o)


main()
