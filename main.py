import json, math, os
# score = log((1e5-v)^2 (v+1)/(f+1)) - (7*recent - 5*early)/half, lower first;
# list size from the median half-difference of games older than 60 days
for name in os.listdir('/input'):
    scores = {}
    drifts = [0]
    for g in json.load(open('/input/' + name))['games']:
        v, f, t = g['visits'], g['favorites'], g['days_since_release']
        l = [math.log(x + 1) for x in g['daily_visits'][-t:]]
        h = len(l) // 2
        A = sum(l[-h:])
        B = sum(l[:h])
        if t > 60:
            drifts.append(A - B)
        if v < 25e3 and t > 4 and max(b - a for a, b in zip(l, l[1:])) < 1:
            scores[g['id']] = math.log((1e5 - v) ** 2 * (v + 1) / (f + 1)) - (A * 7 - B * 5) / h
    d = sorted(drifts)[len(drifts) // 2]
    size = 2 * (d > -.686) + 4 * (d > -.077) + 4 * (d > .721)
    json.dump(sorted(scores, key=scores.get)[:size], open('/output/' + name[:-2] + 'out', 'w'))
