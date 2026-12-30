"""Animations of recorded drives: figures/gif_<pair>.gif and figures/map_<map>.png.
Needs Pillow. Positions come from results/real/tracks.json (recorded /odom), not from a screen video."""
import json
import math
from PIL import Image, ImageDraw, ImageFont

R = "results/real"
tracks = json.load(open(R + "/tracks.json"))
ROUTES = {"world_route_1": ((-2.0, -0.5), (1.8, 0.8)), "world_route_2": ((1.8, 0.8), (-1.5, 1.2))}
OBST = (0.55, 0.55)
RES, ORIGIN = 0.05, (-10.0, -10.0)
SCALE, VIEW, SPEED, FPS = 75, 2.7, 3, 8     # pixels per metre, half-width in metres, playback speed
BLUE, RED, GREEN = (42, 120, 214), (227, 73, 72), (30, 130, 70)


def font(n):
    for name in ("segoeui.ttf", "DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, n)
        except OSError:
            pass
    return ImageFont.load_default()


def read_pgm(path):
    with open(path, "rb") as f:
        assert f.readline().strip() == b"P5"
        line = f.readline()
        while line.startswith(b"#"):
            line = f.readline()
        w, h = map(int, line.split())
        f.readline()
        return Image.frombytes("L", (w, h), f.read(w * h))


SIZE = int(2 * VIEW * SCALE)


def xy(p):
    return ((p[0] + VIEW) * SCALE, (VIEW - p[1]) * SCALE)


def background():
    pgm = read_pgm(R + "/params/world_map.pgm")
    cells = pgm.load()
    img = Image.new("RGB", (SIZE, SIZE), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for row in range(pgm.height):
        for col in range(pgm.width):
            if cells[col, row] < 100:     # occupied cell
                x, y = ORIGIN[0] + col * RES, ORIGIN[1] + (pgm.height - 1 - row) * RES
                if abs(x) < VIEW and abs(y) < VIEW:
                    a, b = xy((x, y + RES)), xy((x + RES, y))
                    d.rectangle([a, b], fill=(70, 70, 70))
    return img


def circle(d, p, r, **kw):
    x, y = xy(p)
    d.ellipse([x - r * SCALE, y - r * SCALE, x + r * SCALE, y + r * SCALE], **kw)


def world_points(track, route):
    start = ROUTES[route][0]
    pts = [(t, x, y) for t, x, y in track]
    if math.hypot(pts[0][1], pts[0][2]) < 0.3:     # odometry that starts at zero
        pts = [(t, x + start[0], y + start[1]) for t, x, y in pts]
    t0 = pts[0][0]
    return [(t - t0, x, y) for t, x, y in pts]


def panel(base, pts, route, t):
    img = base.copy()
    d = ImageDraw.Draw(img)
    start, goal = ROUTES[route]
    circle(d, OBST, 0.1, fill=RED)
    circle(d, start, 0.09, outline=BLUE, width=3)
    circle(d, goal, 0.12, outline=GREEN, width=4)
    seen = [p for p in pts if p[0] <= t] or pts[:1]
    if len(seen) > 1:
        d.line([xy((x, y)) for _, x, y in seen], fill=BLUE, width=3)
    circle(d, seen[-1][1:], 0.105, fill=BLUE)
    return img


def main():
    base = background()
    big, small = font(20), font(15)
    for pair in ("NavFn_DWB", "NavFn_RPP", "Smac2D_DWB", "Smac2D_RPP"):
        runs = []
        for route in ("world_route_1", "world_route_2"):
            run = tracks[f"{pair}_default_{route}"]
            runs.append((route, world_points(run["track"], route), run))
        end = max(p[-1][0] for _, p, _ in runs)
        frames = []
        for k in range(int(end / SPEED * FPS) + 2):
            t = k * SPEED / FPS
            frame = Image.new("RGB", (2 * SIZE + 30, SIZE + 100), (255, 255, 255))
            d = ImageDraw.Draw(frame)
            d.text((10, 8), f"{pair.replace('_', ' + ')}, default profile. Red: obstacle that is not on the map", fill=(20, 20, 20), font=big)
            for i, (route, pts, run) in enumerate(runs):
                x = 10 * (i + 1) + SIZE * i
                frame.paste(panel(base, pts, route, t), (x, 45))
                status = f"reached in {run['time']:.1f} s" if run["success"] else "failed"
                done = t >= pts[-1][0]
                d.text((x, SIZE + 52), f"route {i+1}: " + (status if done else f"{t:.0f} s"), fill=(20, 20, 20), font=small)
            d.text((10, SIZE + 76), f"One recorded drive per route (Gazebo simulation), drawn from logged coordinates, {SPEED}x speed.",
                   fill=(110, 110, 110), font=small)
            frames.append(frame.convert("P", palette=Image.ADAPTIVE, colors=32))
        frames[0].save(f"figures/gif_{pair}.gif", save_all=True, append_images=frames[1:] + [frames[-1]] * (2 * FPS),
                       duration=int(1000 / FPS), loop=0, optimize=True)
        frames[-1].convert("RGB").save(f"figures/last_{pair}.png")


if __name__ == "__main__":
    main()
