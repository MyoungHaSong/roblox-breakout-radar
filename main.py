import json, math, os

for name in os.listdir('/input'):
    scores = {}
    drifts = [0]
    for game in json.load(open('/input/' + name))['games']:
        v = game['visits']
        f = game['favorites']
        t = game['days_since_release']
        l = [math.log(x + 1) for x in game['daily_visits'][-t:]]
        h = len(l) // 2
        A = sum(l[-h:])
        B = sum(l[:h])
        if t > 60:
            drifts.append(A - B)
        if v < 25000 and t > 4 and max(b - a for a, b in zip(l, l[1:])) < 1:
            scores[game['id']] = math.log((1e5 - v) ** 2 * (v + 1) / (f + 1)) - (A * 7 - B * 5) / h
    d = sorted(drifts)[len(drifts) // 2]
    n = (d > -.686) * (2 + 4 * (d > -.077) + 4 * (d > .721))
    json.dump(sorted(scores, key=scores.get)[:n], open('/output/' + name[:-2] + 'out', 'w'))
