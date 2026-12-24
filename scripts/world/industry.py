"""The factory area: a power plant round one striped chimney, long halls and tank groups with yards between them.
Places are pixels of concept/map/island_map.webp, like in island.py."""
import math
import numpy as np

# Service lanes, reserved by island.py before anything is built.
LANES = [
    [(812,899),(809,914),(817,932),(812,951),(813,962),(787,966),(766,960),(749,963)],
    [(813,962),(828,967),(836,984),(826,1002),(803,1004),(780,1001),(757,1008),(733,1016)],
    [(745,930),(729,935),(727,955),(704,961),(686,956),(664,964),(641,962)],
    [(752,908),(757,893),(750,878),(756,862),(752,842)]]

# kind, centre, turn, how many side by side, how many deep
HALLS = [
    ('blue_shed',(784,944),.05,4,2), ('factory',(787,985),-.06,4,2),
    ('grey_hall',(701,945),.12,3,1), ('warehouse',(700,976),-.14,4,1),
    ('factory',(812,870),.10,3,1), ('grey_hall',(712,1003),.30,2,1),
    ('warehouse',(781,1021),.09,4,1), ('blue_shed',(838,946),1.42,3,1),
    ('warehouse',(724,896),.16,3,1), ('office_small',(842,872),-.5,2,1)]
SINGLE = [
    ('plant_block',(712,872),0), ('plant_block',(736,872),0), ('plant_tower',(764,872),.1), ('plant_tower',(772,884),-.2),
    ('plant_tower',(765,857),.35), ('plant_tower',(831,860),.2), ('chimney',(784,918),0),
    ('pipe_yard',(770,920),.12), ('pipe_yard',(796,922),-.2), ('pipe_yard',(784,929),.05), ('pipe_yard',(780,863),.25)]
TANKS = [((847,929),4)]   # centre, tanks round it
YARDS = [(752,985),(822,953),(690,962),(742,1000),(813,1012),(795,862),(718,925)]


def place(put, claim, W, SIZE, any_road, cell):
    rng = np.random.default_rng(918)
    count = 0

    def fits(x, z, w, d, yaw, gap):
        c, t = math.cos(yaw), math.sin(yaw)
        for u in np.linspace(-w/2, w/2, max(2, int(w/5))):
            for v in np.linspace(-d/2, d/2, max(2, int(d/5))):
                j = round((z-u*t+v*c+1500)/5), round((x+u*c+v*t+1000)/5)
                if any_road[j] < gap: return False
        return claim(x, z, w+gap, d+gap, yaw)

    def near(centre, w, d, yaw, gap):
        """The wanted place, or the closest one with room."""
        x, z = W(*centre)
        for k in range(420):
            a, q = k*2.4, 1.9*math.sqrt(k)
            if fits(x+q*math.cos(a), z+q*math.sin(a), w, d, yaw, gap): return x+q*math.cos(a), z+q*math.sin(a)
        print('NO ROOM in the factory area', centre, w, d)

    for kind, centre, yaw, wide, deep in HALLS:
        w, d, _ = SIZE[kind]
        spot = near(centre, w*wide, d*deep, yaw, 9)
        if not spot: continue
        c, t = math.cos(yaw), math.sin(yaw)
        for row in range(deep):
            for col in range(wide):
                # The origin is the middle of the front wall. A second row stands back to back.
                u, back = (col-(wide-1)/2)*w, deep == 2 and row == 1
                v = 0 if deep == 2 else d/2
                turn = yaw
                if deep == 2: v, turn = (-d, yaw+math.pi) if back else (d, yaw)
                count += put(kind, spot[0]+u*c+v*t, spot[1]-u*t+v*c, turn, force=True)
    for kind, centre, yaw in SINGLE:
        w, d, _ = SIZE[kind]
        spot = near(centre, w, d, yaw, 6)
        if spot: count += put(kind, spot[0]+math.sin(yaw)*d/2, spot[1]+math.cos(yaw)*d/2, yaw, force=True)
    for centre, n in TANKS:
        w, d, _ = SIZE['storage_tank']
        spot = near(centre, 26, 26, 0, 6)
        if not spot: continue
        for k in range(n):
            a = k*math.tau/n+.5; x, z = spot[0]+8.2*math.cos(a), spot[1]+8.2*math.sin(a)
            count += put('storage_tank', x+math.sin(a)*d/2, z+math.cos(a)*d/2, a, force=True)
    for centre in YARDS:   # a few container stacks, each its own way round
        for _ in range(3):
            x, z = W(*centre); x += rng.uniform(-13, 13); z += rng.uniform(-13, 13); yaw = rng.uniform(0, math.pi)
            if fits(x, z, 6, 5, yaw, 4): count += put('containers', x+math.sin(yaw)*2.5, z+math.cos(yaw)*2.5, yaw, force=True)
    print('Factory area', count, 'buildings')


def furnish(sorts, things, W, height, houses, kinds, any_road, X0, Z0, STEP):
    """Dress the industrial yards with pallets, drums, pipes, trucks, and barriers."""
    rng = np.random.default_rng(1918)
    idx = {}
    for name in ('PalletStack', 'OilDrum', 'PipeStack', 'CrateWood',
                 'Forklift', 'Bin', 'Barrier'):
        if name not in sorts:
            sorts.append(name)
        idx[name] = sorts.index(name)
    lanes = [np.array([W(*p) for p in lane], float) for lane in LANES]
    placed = {}

    def clear(name, x, z, rad=2.5, same_rad=26.0):
        j, i = round((z-Z0)/STEP), round((x-X0)/STEP)
        if not (0 <= j < any_road.shape[0] and 0 <= i < any_road.shape[1]):
            return False
        if any_road[j, i] < 5.5:
            return False
        for lane in lanes:
            for a, b in zip(lane[:-1], lane[1:]):
                ab = b - a
                t = max(0., min(1., float(np.dot(np.array([x, z])-a, ab)/max(1e-6, np.dot(ab, ab)))))
                if math.hypot(x-(a[0]+ab[0]*t), z-(a[1]+ab[1]*t)) < 3.0:
                    return False
        for k, hx, _, hz, _ in houses:
            if math.hypot(x-hx, z-hz) < 7.5:
                return False
        ki = idx[name]
        for tk, tx, _, tz, _, _ in things:
            dist = math.hypot(x-tx, z-tz)
            if dist < (same_rad if tk == ki else rad):
                return False
        return True

    def add(name, x, z, yaw=None, scale=1.0):
        if not clear(name, x, z):
            return False
        if yaw is None:
            yaw = float(rng.uniform(0, math.tau))
        things.append((idx[name], float(x), float(height(x, z)), float(z), float(yaw), float(scale)))
        placed[name] = placed.get(name, 0) + 1
        return True

    # Pallets, crates, forklifts, and angled cargo trucks in each yard.
    for cx, cz in YARDS:
        wx, wz = W(cx, cz)
        for _ in range(3):
            add('PalletStack', wx + rng.uniform(-11, 11), wz + rng.uniform(-11, 11))
        for _ in range(2):
            add('CrateWood', wx + rng.uniform(-10, 10), wz + rng.uniform(-10, 10))
        add('Forklift', wx + rng.uniform(-8, 8), wz + rng.uniform(-8, 8))

    # Oil drums and pipe stacks beside the pipe yards and tank group.
    for _, (px, pz), _ in SINGLE:
        wx, wz = W(px, pz)
        for _ in range(3):
            add('OilDrum', wx + rng.uniform(-9, 9), wz + rng.uniform(-9, 9))
        add('PipeStack', wx + rng.uniform(-10, 10), wz + rng.uniform(-10, 10))

    # Barriers and bins near lane entrances.
    for lane in LANES:
        wx, wz = W(*lane[0])
        add('Barrier', wx + rng.uniform(-5, 5), wz + rng.uniform(-5, 5))
        add('Bin', wx + rng.uniform(-6, 6), wz + rng.uniform(-6, 6))

    print('Factory props', sum(placed.values()), placed)
    return placed
