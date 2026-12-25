#!/usr/bin/env python3
"""Low island near-pass budget, before frustum, terrain occlusion and imported LOD.

Count whole MultiMeshes even when Tree.gdshader collapses distant vertices.
Use horizontal distance to transformed group bounds centres and allow the
retained tile ring. Report unconstrained far geometry separately. Excludes
cover, ground, roads, actors and shadows.
Run with --audit for the visual GLB inventory (collision nodes excluded).
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'assets'
ISLAND = ASSETS / 'island'
MAX_TRIANGLES, MAX_GROUPS, MAX_MODELS = 120_000, 160, 16
GRID = 5
GD = (ROOT/'world/island.gd').read_text()
def number(pattern):
    match = re.search(pattern, GD)
    if not match:
        raise ValueError(f'Check island.gd visibility rules against {pattern}')
    return float(match[1])

def low(key):
    return number(rf'const {key} := \[?([\d.]+)')

TILE, CELL = int(low('TILE')), low('CELL')
TREE, SHARE, SHORT = low('REACH'), low('HOUSE_SHARE'), low('HOUSE_REACH')
CITY_HOUSE = low('CITY_HOUSE_REACH')
VILLAGE = low('VILLAGE_REACH')
TALL = number(r'return HOUSE_REACH .* else ([\d.]+)')
THRESHOLD = number(r'return HOUSE_REACH .* < ([\d.]+)')
PAD = number(r'get_aabb\(\)\.size\.length\(\) / 2\.0 \+ ([\d.]+)')
SETS = {'mission_props','wall_city','field_bits','street_coast','wall_old','road_marks','street_old','street_city','street_wild','island_props', 'wild', 'nature', 'temple_props', 'props'}
TRUNKS = set('Banyan Neem Palm Gulmohar JungleTree Pine Mangrove Coconut'.split())
DETAIL = low('DETAIL')+low('DETAIL_ROOM')  # trees this near are drawn with every twig, one group for each kind, all others as Name_Mid
ROCKS = {'CliffWide', 'CliffTall', 'SeaRock'}
NO_FAR = set('fort_wall fort_wall_broken jet_bridge cricket_ground sea_wall fish_pier tug_boat'.split())


def visuals(path):
    with path.open('rb') as f:
        magic, version, _, length, chunk = struct.unpack('<4sIII4s', f.read(20))
        if (magic, version, chunk) != (b'glTF', 2, b'JSON'):
            raise ValueError(path)
        doc = json.loads(f.read(length))
    acc = doc.get('accessors', [])
    for node in doc.get('nodes', []):
        name = node.get('name', '')
        if 'mesh' not in node or name.endswith(('-convcolonly', '-colonly')):
            continue
        parts = doc['meshes'][node['mesh']]['primitives']
        tris, bounds = 0, []
        for part in parts:
            pos = part['attributes']['POSITION']
            count = acc[part.get('indices', pos)]['count']
            mode = part.get('mode', 4)
            tris += count // 3 if mode == 4 else max(count-2, 0) if mode in (5, 6) else 0
            bounds.extend(acc[pos][key] for key in ('min', 'max'))
        points = np.array(bounds)[:, [0, 2]]
        yield name, (tris, len(parts), points.min(0), points.max(0))


def inventory(data, uses, audit):
    models = re.search(r'const MODELS := .*?(\[.*?\])', (ROOT/'world/island.gd').read_text(), re.S)
    made = set(data["kinds"]) | {'chai_tapri'} | set(re.findall(r'"(\w+)"', models[1]))
    looks, far, rows = {}, {}, []
    for path in sorted(ASSETS.rglob('*.glb')):
        folder = path.parent.name
        if folder == 'island_props' and not path.stem.startswith('Island'): continue
        if not audit and folder not in SETS | made | {'far_houses'}:
            continue
        parts = list(visuals(path))
        if not parts:
            continue
        if folder == 'far_houses':
            far.update(parts)
        elif folder in SETS:
            looks.update(parts)
        elif folder in made:
            looks['row:'+folder if path.stem.endswith('_Row') else folder] = parts[0][1]
        if audit:
            tris = sum(p[0] for _, p in parts)
            surfaces = sum(p[1] for _, p in parts)
            keys = [name for name, _ in parts] if folder in SETS else [folder]
            weight = sum(uses[k]*looks[k][0] for k in keys if k in looks)
            rows.append((weight, sum(uses[k] for k in keys), tris, len(parts), surfaces,
                         data['sizes'].get(folder, ['-', '-', '-'])[2], str(path.relative_to(ROOT))))
    if audit:
        print('PlacedTris Uses FileTris MeshNodes Surfaces Height(m) File Flags')
        for row in sorted(rows, reverse=True):
            weight, _, tris, _, surfaces, height, _ = row
            flags = []
            if weight >= 100_000:
                flags.append('frequent')
            if height != '-' and tris > 250*height:
                flags.append('dense')
            if surfaces > 1:
                flags.append('multiple')
            print(*row, ','.join(flags) or '-')
    from markets import COST
    for name,cost in COST.items():
        w,d,_ = data['sizes'][name]
        looks.setdefault(name,(cost,1,np.array([-w/2,-d]),np.array([w/2,0])))
    return looks, far


def row_houses(w, d, near=True):
    """The houses of a joined block, as _row_houses in world/island.gd places them."""
    deep_z = d/2 if d <= 17 else 6.5
    if min(w,d) <= 8.5:
        sides = [(0,0,1,0,w)] if w >= d else [(w/2,-d/2,0,1,d)]
    else:
        sides = [(0,0,1,0,w),(0,-d,1,0,w)]
        if d > 17:
            deep_x = w/2 if w <= 17 else 6.5
            sides += [(way*w/2,-d/2,0,1,d-2*deep_z) for way in (1,-1)]
            if w-2*deep_x > 1:
                for kind,u,v,_ in row_houses(w-2*deep_x, d-2*deep_z, False):
                    yield kind,u,v-deep_z,False
    for x,z,dx,dz,long in sides:
        count = max(1,int(long/5.6+.5))
        for n in range(count):
            t = (n+.5)*long/count-long/2
            yield ('tile_house_a','shop_house')[n%2],x+dx*t,z+dz*t,near


def scan(data, plants, houses, looks, far):
    origin = np.array(data['origin'])
    extent = (np.array(data['size'])-1)*data['step']
    x, z = [start+np.arange(0, size, GRID)+GRID/2 for start, size in zip(origin, extent)]
    shape = len(z), len(x)
    tri, draws, visible, loaded, retained = np.zeros((5, *shape), dtype=np.int32)
    tiles_x, tiles_z = (x-origin[0])//TILE, (z-origin[1])//TILE
    groups = defaultdict(lambda: defaultdict(list))
    skyline, distant = Counter(), set()
    for rows, names in ((plants, data['sorts']), (houses, data['kinds'])):
        for row in rows:
            name = names[int(row[0])]
            a, b = map(float, row[[1, 3]])
            if name in ROCKS:
                skyline['rocks'] += looks[name][0]
                distant.add((name, a//400, b//400))
                continue
            if name in TRUNKS:
                skyline['trees'] += 2
                distant.add(('wild' if name in ('JungleTree','Coconut','Mangrove','Pine') else 'nature',
                             a//500, b//500))
            if rows is houses and name not in NO_FAR:
                if name.startswith('terrace_'):
                    w,d,_ = data['sizes'][name]
                    for kind,u,v,near in row_houses(w,d):
                        skyline['houses'] += 12+far[kind][0]
                        if near:
                            c,t = np.cos(row[4]),np.sin(row[4])
                            spot = row.copy()
                            spot[1],spot[3] = a+u*c+v*t,b-u*t+v*c
                            place = (int((a-origin[0])//TILE), int((b-origin[1])//TILE))
                            span = CELL/3
                            groups['row:'+kind][place, spot[1]//span, spot[3]//span].append(spot)
                else:
                    skyline['houses'] += 14 if name == 'stadium' else far.get(name, (12,))[0]
                distant.add(('houses', a//500, b//500))
            if name == 'fort_wall':
                w, d, _ = data['sizes'][name]
                looks[name] = 60, 1, np.array([-w/2, -d]), np.array([w/2, 0])
            if rows is houses and name not in looks:
                continue  # only the skyline fallback
            tile = (int((a-origin[0])//TILE), int((b-origin[1])//TILE))
            span = CELL/2 if name in ('city_shops','shop_house','tile_house_a') else CELL
            groups[name][tile, a//span, b//span].append(row)
    print('Low metres before group padding', SHORT*SHARE, TALL*SHARE, TREE)
    print('Always enabled, before frustum:', dict(skyline), 'triangles in', len(distant), 'groups')
    causes = []
    twigs = defaultdict(lambda: np.zeros(shape, bool))
    from block_budget import block
    sets = {k:p.stem for p in ASSETS.rglob('*.glb') if p.parent.name in SETS for k,_ in visuals(p)}
    hand = {}
    for name,a,b,reach,cost,count,building in block(ROOT,looks,sets,data['sizes'],SHARE,SHORT,CITY_HOUSE):
        if name.startswith('twigs '): reach = DETAIL
        reach += GRID/np.sqrt(2)
        ix = slice(*x.searchsorted([a-reach, a+reach]))
        iz = slice(*z.searchsorted([b-reach, b+reach]))
        hit = (x[ix]-a)**2+(z[iz,None]-b)**2 <= reach**2
        if name.startswith('twigs '): twigs[name[6:]][iz,ix] |= hit
        tri[iz,ix] += hit*cost
        draws[iz,ix] += hit*count
        if building:
            if name not in hand: hand[name] = np.zeros(shape,bool)
            hand[name][iz,ix] |= hit
        causes.append((iz,ix,hit,name,cost))
    # Tufts, leaves and pebbles around feet, as in _dress_foot() and _dress_house_foot(). Every piece counts,
    # also those the game leaves out on paving or steep ground, so this is never too low.
    stones = {'StoneWell','StoneWall','StoneCairn','StoneLion','Milestone'}
    scatter = defaultdict(lambda: [0, []])
    for rows, names in ((plants, data['sorts']), (houses, data['kinds'])):
        for i, row in enumerate(rows):
            name, a, b = names[int(row[0])], float(row[1]), float(row[3])
            home = rows is houses
            if -150 <= a < 150 and -150 <= b < 150 or not (home or name in TRUNKS or name in stones or 'Bench' in name):
                continue
            tile = (int((a-origin[0])//TILE), int((b-origin[1])//TILE))
            for k in range(1+i % (2 if home else 3)):
                what = 'DryLeaves' if name in TRUNKS and k == 0 else 'PebblePatch' if name in stones and k == 0 else 'Grass_Mid'
                cell = scatter[tile, what == 'PebblePatch', a//CELL, b//CELL]
                cell[0] += looks[what][0]
                cell[1].append((a, b))
    for ((tx, tz), _, _, _), (cost, spots) in scatter.items():
        spots = np.array(spots)
        a, b = (spots.min(0)+spots.max(0))/2
        reach = low('SCATTER_FAR')+GRID/np.sqrt(2)
        ix = slice(*x.searchsorted([a-reach, a+reach]))
        iz = slice(*z.searchsorted([b-reach, b+reach]))
        hit = (x[ix]-a)**2+(z[iz,None]-b)**2 < reach**2
        hit &= (abs(tiles_x[ix]-tx) <= 2) & (abs(tiles_z[iz,None]-tz) <= 2)
        tri[iz,ix] += hit*cost
        draws[iz,ix] += hit
        causes.append((iz, ix, hit, 'scatter', cost))
    print('Foot scatter', sum(c for c, _ in scatter.values()), 'triangles in', len(scatter), 'cells on the whole island')
    for name in sorted(groups):
        row = name.startswith('row:')
        building = row or name in data['sizes'] and name != 'fort_wall'
        cost, surfaces, lo, hi = looks[name]
        mask = np.zeros(shape, bool)
        tiles = set()
        for ((tx, tz), _, _), items in groups[name].items():
            tiles.add((tx, tz))
            rows = np.asarray(items, dtype=float)
            reach = 700 if name == 'fort_wall' else data['prop_ranges'].get(name,60)
            if name in TRUNKS:
                reach = TREE
            if building:
                high = data['sizes'][name.removeprefix('row:')][2]
                reach = (low('ROW_REACH') if row else CITY_HOUSE if name in ('haveli','apartment') else SHORT if high < THRESHOLD else TALL)*SHARE
                if name in ('village_house','village_hut','farm_barn','lake_house'):
                    reach = VILLAGE*SHARE
            if name=="port_crane": reach = low("CRANE_REACH")*SHARE
            scale = rows[:, 5] if rows.shape[1] == 6 else 1
            c, s = np.cos(rows[:, 4])*scale, np.sin(rows[:, 4])*scale
            rotation = np.array([[c, s], [-s, c]]).transpose(2, 0, 1)
            centres = rows[:, [1, 3]] + rotation @ ((hi+lo)/2)
            radii = abs(rotation) @ ((hi-lo)/2)
            a, b = ((centres-radii).min(0)+(centres+radii).max(0))/2
            if building or name in TRUNKS:  # half the diagonal of the group, as in _room()
                wide = (centres+radii).max(0)-(centres-radii).min(0)
                tall = np.ptp(rows[:, 2]) + (high if building else 14)
                reach += np.sqrt((wide**2).sum()+tall**2)/2+PAD
            # Cover every position inside each grid square, even a
            # narrow intersection of group ranges between sample points.
            reach += GRID/np.sqrt(2)
            ix = slice(*x.searchsorted([a-reach, a+reach]))
            iz = slice(*z.searchsorted([b-reach, b+reach]))
            hit = (x[ix]-a)**2+(z[iz,None]-b)**2 < reach**2
            hit &= (abs(tiles_x[ix]-tx) <= 2) & (abs(tiles_z[iz,None]-tz) <= 2)
            if name in TRUNKS and name+'_Mid' in looks:
                cost = looks[name+'_Mid'][0]
                for px, pz in rows[:, [1, 3]]:
                    r = DETAIL+GRID/np.sqrt(2); dx = slice(*x.searchsorted([px-r, px+r])); dz = slice(*z.searchsorted([pz-r, pz+r]))
                    near = (x[dx]-px)**2+(z[dz,None]-pz)**2 < r*r
                    tri[dz,dx] += near*looks[name][0]; twigs[name][dz,dx] |= near
            tri[iz,ix] += hit*(cost*len(items))
            draws[iz,ix] += hit*surfaces
            mask[iz,ix] |= hit
            causes.append((iz, ix, hit, name, len(items)*cost))
        if building:
            visible += mask | hand.pop(name,False)
            for ring, total in ((1, loaded), (2, retained)):
                mask.fill(False)
                for tx, tz in tiles:
                    ix = slice(*tiles_x.searchsorted([tx-ring, tx+ring+1]))
                    iz = slice(*tiles_z.searchsorted([tz-ring, tz+ring+1]))
                    mask[iz,ix] = True
                total += mask
    for mask in twigs.values(): draws += mask
    for mask in hand.values(): visible += mask
    print('Old City (40,90)',tri[z.searchsorted(90),x.searchsorted(40)])
    def peak(values):
        j, i = np.unravel_index(values.argmax(), shape)
        return int(values[j,i]), (int(x[i]), int(z[j]))
    for label, values in zip(('Triangles','Groups','Visible models','Loaded 3x3','Retained 5x5 bound'),
                             (tri, draws, visible, loaded, retained)):
        print(label, *peak(values))
    largest = max(causes, key=lambda c: c[-1], default=None)
    if largest:
        print('Largest single group:', largest[-2], largest[-1], 'triangles')
    print('X Z Triangles Groups Visible Loaded Retained Top triangle costs')
    for index in np.argsort(-tri, axis=None, kind='stable')[:20]:
        j, i = np.unravel_index(index, shape)
        why = Counter()
        for iz, ix, hit, name, cost in causes:
            if iz.start <= j < iz.stop and ix.start <= i < ix.stop and hit[j-iz.start,i-ix.start]:
                why[name] += cost
        print(int(x[i]), int(z[j]), tri[j,i], draws[j,i], visible[j,i], loaded[j,i], retained[j,i],
              ' '.join(f'{k}={v}' for k,v in why.most_common(3)))
    failed = False
    for label, values, limit in [('triangles', tri, MAX_TRIANGLES), ('groups', draws, MAX_GROUPS),
                                 ('visible models', visible, MAX_MODELS)]:
        count, _ = peak(values)
        if count > limit:
            print('OVER', label, count, '>', limit)
            failed = True
    return failed


def main():
    data = json.loads((ISLAND/'island.json').read_text())
    raw = np.fromfile(ISLAND/'things.bin', '<f4')
    cut = 6*data['things']
    plants = raw[:cut].reshape(data['things'], 6)
    houses = raw[cut:].reshape(data['houses'], 5)
    uses = Counter(data[key][int(i)] for rows,key in ((plants,'sorts'),(houses,'kinds')) for i in rows[:,0])
    looks, far = inventory(data, uses, '--audit' in sys.argv)
    return scan(data, plants, houses, looks, far)


if __name__ == '__main__':
    sys.exit(main())
