"""Put the house obstacle on the path the robot really drives (tracks of static drives)."""
import glob, json, math, re
from collections import deque
R = "results/real"
ROUTES = {"house_route_1": ((-6.3, -2.5), (-3.0, 3.0)), "house_route_2": ((3.5, 2.5), (6.2, -3.0))}
RES, ORIGIN = 0.05, (-10.0, -7.0)
with open(R + "/params/house.pgm", "rb") as f:
    assert f.readline().strip() == b"P5"
    W, H = map(int, f.readline().split())
    f.readline()
    px = f.read()
WALL = [(i, H - 1 - k) for k in range(H) for i in range(W) if px[k * W + i] == 0]
WALLSET = set(WALL)


def blocked_cells(extra=None, clearance=0.18):
    r = int(math.ceil(clearance / RES))
    disc = [(a, b) for a in range(-r, r + 1) for b in range(-r, r + 1) if a * a + b * b <= r * r]
    out = {(i + a, j + b) for i, j in WALL for a, b in disc}
    if extra:
        rr = int(math.ceil((0.1 + clearance) / RES))
        ci, cj = cell(extra)
        out |= {(ci + a, cj + b) for a in range(-rr, rr + 1) for b in range(-rr, rr + 1) if a * a + b * b <= rr * rr}
    return out


def passage(point):
    """Exactly the check run_real.py makes: a 5 x 5 cell obstacle, then 0.18 m clearance."""
    walls = set(WALLSET)
    ci, cj = cell(point)
    walls |= {(ci + a, cj + b) for a in range(-2, 3) for b in range(-2, 3)}
    disc = [(a, b) for a in range(-4, 5) for b in range(-4, 5) if a * a + b * b <= 16]
    return {(i + a, j + b) for i, j in walls for a, b in disc}


def cell(p):
    return int((p[0] - ORIGIN[0]) / RES), int((p[1] - ORIGIN[1]) / RES)


def length(blocked, start, goal):
    s, g = cell(start), cell(goal)
    dist, q = {s: 0}, deque([s])
    while q:
        c = q.popleft()
        if c == g:
            return dist[c] * RES
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + d[0], c[1] + d[1])
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in dist and n not in blocked:
                dist[n] = dist[c] + 1
                q.append(n)
    return None


chosen = {}
base = blocked_cells()
for route, (start, goal) in ROUTES.items():
    tracks = []
    for path in glob.glob(f"{R}/logs/static_*_{route}_1_2.log"):
        for line in open(path, errors="replace"):
            if line.startswith("TRACK "):
                pts = [(x, y) for _, x, y in json.loads(line[6:])]
                if math.hypot(*pts[0]) < 0.3:
                    pts = [(x + start[0], y + start[1]) for x, y in pts]
                tracks.append(pts)
    assert len(tracks) >= 6, (route, len(tracks))
    free = length(base, start, goal)
    cands = []
    for t in tracks:
        for p in t[len(t) // 4: 3 * len(t) // 4: 2]:
            if math.dist(p, start) < 1.2 or math.dist(p, goal) < 1.2:
                continue
            d = [min(math.dist(p, q) for q in other) for other in tracks]
            ci, cj = cell(p)
            room = min(math.hypot((i - ci) * RES, (j - cj) * RES) for i, j in WALL if abs(i - ci) < 30 and abs(j - cj) < 30) \
                if any(abs(i - ci) < 30 and abs(j - cj) < 30 for i, j in WALL) else 1.5
            if room >= 0.45:
                cands.append((-sum(x < 0.2 for x in d), max(d), -room, p, d))
    assert cands, route
    for _, worst, room, p, d in sorted(cands):
        point = (round(p[0], 2), round(p[1], 2))
        detour = length(passage(point), start, goal)
        if detour is not None and detour < free + 6:
            chosen[route] = point
            print(route, "obstacle", point, "tracks within 0.2 m:", sum(x < 0.2 for x in d), "of", len(d),
                  "max", round(max(d), 2), "room", round(-room, 2), "detour", round(detour - free, 2))
            break
    assert route in chosen, route
src = open("run_real.py").read()
src = re.sub(r'"house": \(-?[\d.]+, -?[\d.]+\)\}', '"house": %s}' % (chosen["house_route_1"],), src, count=1)
src = re.sub(r'OBSTACLE_BY_ROUTE = \{"house_route_2": \(-?[\d.]+, -?[\d.]+\)\}',
             'OBSTACLE_BY_ROUTE = {"house_route_2": %s}' % (chosen["house_route_2"],), src, count=1)
open("run_real.py", "w").write(src)
json.dump(chosen, open(R + "/params/house_obstacle.json", "w"))
