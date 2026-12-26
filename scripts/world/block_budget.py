"""Read the authored Old City placements and bound its random greenery."""
import json
import re
from collections import defaultdict
import numpy as np

def block(root, looks, sets, sizes, share, reach, city_house_reach):
    source = (root/'world/old_city.gd').read_text()
    def value(key):
        return json.loads(source.split(key+' := ')[1].splitlines()[0].split('#')[0])
    widths, poles = value('HOUSES'), value('POLES')
    cell, small, tall = map(value, ('CELL','SMALL','TALL'))
    join = float(re.search(r'const JOIN_CELL := ([\d.]+)',(root/'world/island.gd').read_text())[1])
    groups = defaultdict(list)
    for k in looks:
        if k.endswith('_Mid'): sets.setdefault(k, sets[k[:-4]])
    near = []
    def light(kind,x,z):
        # A tree lies in the joined mesh as its light model. Near the camera it is drawn on its own with every twig.
        if kind+'_Mid' not in looks or sets.get(kind) not in ('Nature','Wild') or kind == 'Grass' or kind == 'Fern': return kind
        near.append((kind,x,z)); return kind+'_Mid'
    def put(kind,x,z):
        distance = tall if kind in poles else small
        groups[sets[kind],x//cell,z//cell,distance].append((light(kind,x,z),x,z))

    # Neighbours of one kind are one group, as in join_near() in world/island.gd.
    fronts = defaultdict(list)
    for x,z,along,yaw,names in re.findall(
            r'_row\(Vector3\(([-.\d]+), 0.0, ([-.\d]+)\), Vector3.(\w+), (\w+), (.*)\)',source):
        x,z = float(x),float(z)
        dx,dz = (1,0) if along=='RIGHT' else (0,-1)
        for model in json.loads(names) if names.startswith('[') else value(names):
            w = widths[model]
            name = model.split('/')[0]
            a,b = x+dx*w/2,z+dz*w/2
            fronts[name,a//join,b//join].append((a,b))
            x,z = x+dx*(w+.12),z+dz*(w+.12)
    for (name,_,_),spots in fronts.items():
        lo,hi = np.min(spots,0),np.max(spots,0)
        # Bound the offset from the front pivots to the mesh centre.
        pad = np.linalg.norm([*(hi-lo+sizes[name][0]),sizes[name][2]])/2+1+sizes[name][1]/2
        metres = city_house_reach if name in ('haveli','apartment') else reach
        yield name,*((lo+hi)/2),metres*share+pad,looks.get('row:'+name,looks[name])[0]*len(spots),1,True
    yield 'chai_tapri',16,-2,value('FAR')+3,looks['chai_tapri'][0],1,True
    for name,x,z in re.findall(r'\["(\w+)", ([-.\d]+), ([-.\d]+),',source.split('func _square()')[1].split('# The two 2 m')[0]):
        put(name,float(x),float(z))
    stalls = value('stalls')
    for i in range(26): put(stalls[i*5%len(stalls)],5 if i%2 else -5,-29-i*3.3)
    for i in range(4): put('StreetLamp',-5.4 if i%2 else 5.4,-36-i*22)
    for i in range(5): put('PowerPole',-5.6,-26-i*21)
    for i in range(7):
        put('StreetLamp',33.85,60-i*30)
        put('PowerPole',47,55-i*28)
    for side,key in [(-1,'WEST_STREET'),(1,'EAST_STREET')]:
        for kind,d,z in json.loads(source.split(key+' := ')[1].split('\n\n')[0]):
            put(kind,40+side*d,z)
        for axis,values in re.findall(r'for ([xz]) in (\[.*?\]):',source.split('# The two 2 m')[1].split('const WEST_STREET')[0]):
            row = json.loads(values)
            for pos in row:
                k = 'DryLeaves'
                if row[0]==-147: k = 'Bollard'
                if row[0]==-146:
                    k = ['Planter','BushPot','LeafPot','Bollard','MarigoldPot','TulsiPot'][(pos//9+(3 if side>0 else 0))%6]
                if axis=='x': put(k,pos,-20+side*7)
                else: put(k,40+side*(7-2*np.clip((abs(pos)-126)/18,0,1) if k=="Bollard" else 6.65),pos)
    for i in range(9): put('Palm',20,-34-i*9.5)
    park = (root/'world/stunt_park.gd').read_text()
    def rows(key):
        table = park.split('const '+key+' := ')[1].split('\n]')[0]+']'
        return json.loads(re.sub(r'(?m)^\s*#.*$', '', table))
    dressing_cell = float(re.search(r'const DRESSING_CELL := ([\d.]+)', park)[1])
    dressing_sizes = {
        tree: float(re.search(r'const DRESSING_'+('TREE_' if tree else '')+r'REACH := ([\d.]+)', park)[1])
        for tree in (False, True)
    }
    dressing = defaultdict(list)
    def dress(kind, x, z, yaw, _elevation=0, scale=1):
        tree = kind in ('Neem', 'Banyan', 'Gulmohar')
        rotation = np.deg2rad(yaw)
        c, s = np.cos(rotation)*scale, np.sin(rotation)*scale
        turn = np.array([[c,s],[-s,c]])
        cost, _, lo, hi = looks[light(kind,x,z)]
        centre = (turn @ ((lo+hi)/2)) + [x,z]
        extent = abs(turn) @ ((hi-lo)/2)
        cell = (0, 0) if tree else (x//dressing_cell, z//dressing_cell)
        key = sets[kind], cell, tree
        dressing[key].append((centre-extent, centre+extent, cost))

    for row in rows('DRESSING'):
        dress(*row)
    stones = int(re.search(r'const RING_STONES := (\d+)', park)[1])
    for x, z, radius, yaw in rows('TREE_RINGS'):
        for i in range(stones):
            angle = yaw + 2 * np.pi * i / stones
            dress('PathStones', x + np.sin(angle) * radius, z + np.cos(angle) * radius, np.rad2deg(angle), 0, radius*.75)
    # Godot measures visibility from the centre of the merged group's AABB.
    for (atlas, _, tree), props in dressing.items():
        low = np.min([lo for lo, _, _ in props], axis=0)
        high = np.max([hi for _, hi, _ in props], axis=0)
        x, z = (low+high)/2
        yield 'park '+atlas,x,z,dressing_sizes[tree],sum(cost for _, _, cost in props),1,False

    for kind,x,z in near: yield 'twigs '+kind,x,z,0,looks[kind][0],0,False
    ground = rows('GROUND_PATCHES')
    segments = int(re.search(r'const PATCH_SEGMENTS := (\d+)', park)[1])
    yield 'park ground',0,0,10000,len(ground)*segments*3,len({row[0] for row in ground}),False

    # The tufts of _green(): each may lie anywhere in its patch of 17.5 by 6.5 m, also those the surface test rejects.
    for i in range(240):
        kind = ('Grass_Mid','Grass_Mid','Fern_Mid','Grass_Mid','Rocks')[i%5]
        x,z = -70+i%8*17.5,-125+i//8*6.5
        for a in {x//cell,(x+17.5)//cell}:
            for b in {z//cell,(z+6.5)//cell}:
                groups[sets[kind],a,b,small]  # one more draw where the cell held nothing
        yield 'ground cover',x+8.75,z+3.25,small+cell/2+cell/np.sqrt(2)+6+9.4,looks[kind][0],0,False
    for (atlas,i,j,distance),items in groups.items():
        # Mesh centre can lie anywhere within the cell plus an overhang.
        yield atlas,(i+.5)*cell,(j+.5)*cell,distance+cell*.75+cell/np.sqrt(2)+6,sum(looks[k][0] for k,_,_ in items),1,False

    loose = ['WoodCrate']*5+re.findall(r'\["(\w+)",',source.split('func _loose()')[1].split('func _row')[0])
    yield 'loose',0,-30,small+66,sum(looks[k][0] for k in loose),len(loose),False
    yield 'camera wall',0,0,10000,12,1,False
    # Park batches include ground arrows. Charge every batch at once, irrespective of culling.
    from budget import visuals
    parts = dict(visuals(root/'assets/stunt_park/StuntPark.glb'))
    items = rows('ITEMS')
    total = sum(parts[row[0]][0] for row in items) + 3*len(rows('ARROWS'))
    count = len({row[4] for row in items})
    print('Stunt park',total,'triangles in',count,'groups')
    assert total < 7000 and count <= 6
    yield 'stunt park',0,0,10000,total,count,False
