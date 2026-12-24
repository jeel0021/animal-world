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
