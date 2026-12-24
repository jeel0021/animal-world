"""Driver stations. Coordinates are in Blender metres, front at negative Y."""
from kit import Mesh, V, pivot, ROOT
import runpy
import json
import math
import struct


targets = runpy.run_path(str(ROOT/'scripts/hero/specs.py'))['driver_targets']


def reference(asset):
    # Use the actual contact coordinates that the existing animation was made for.
    raw = (ROOT/'assets'/f'{asset}.glb').read_bytes()
    nodes = json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])['nodes']
    positions = {}
    def walk(i,base):
        node = nodes[i]
        x,z,y = node.get('translation',(0,0,0))
        at = base+V((x,-y,z))
        positions[node['name']] = at
        for j in node.get('children',[]):
            walk(j,at)
    for i in set(range(len(nodes)))-{j for n in nodes for j in n.get('children',[])}:
        walk(i,V())
    return {k:p-positions['Socket_Seat_Driver'] for k,p in positions.items()}


def cab(d,root,mat,seat,window=None,reference_model='jeep/Jeep',lift=0):
    seat = V(seat)
    offsets = reference(reference_model)
    high_cab = d.kind in ('bus','truck','tanker','tractor')
    if high_cab or d.kind == 'scooter':
        for key,p in targets('drive_truck' if high_cab else 'drive_scooter').items():
            offsets[key] = p-V((0,0,.625))
    def point(name,at,parent=root):
        return pivot(d.name+'__'+name,at,parent)
    point('Socket_Seat_Driver',seat)
    point('Socket_Door',V((-d.width/2,seat.y,0)))
    point('Socket_Rear',V((0,d.length/2,.4)))
    chair = Mesh(d.rubber)
    if high_cab:
        # Keep the steps ahead of the front tyre and the upright close
        # to the side panel. The tractor has an open platform and mudguard.
        panel,y = {'truck':(1.165,-3.28),'tanker':(1.165,-3.06),
                   'bus':(1.25,-4.16),'tractor':(.805,-1.79)}[d.kind]
        start = V((-panel-.57,y,0))
        point('Cab_Start',start)
        for x,end,z in ((.38,.68,.30),(.57,.94,.60)):
            if d.kind=='tractor':
                x,end = (.40,1.14) if z==.30 else (.61,1.14)
            chair.box(start+V((x,-.21,z-.046)),start+V((end,.21,z)),bevel=.009)
        for side in (-.18,.18):
            chair.box(start+V((.52,side-.018,.27)),start+V((.69,side+.018,.67)))
        rail = start+V((.50,.32,0))
        point('Cab_Rail',rail)
        if d.kind=='tractor':
            chair.box((-panel,y+.27,.58),(-panel+.07,y+.37,1.78))
            chair.box((-panel,y-.16,.57),(-.27,y+.37,.66))
            chair.box((-panel,y+.27,1.42),(-.27,y+.37,1.51))
        # Solid round bar with two short mounting bosses, both ends capped.
        top = 1.73 if d.kind!='bus' else 1.59
        point('Cab_Top',rail+V((0,0,top)))
        chair.tube([rail+V((0,0,.89)),rail+V((0,0,top+.04))],.016,10)
        for z in (1.19 if d.kind in ('truck','tanker') else .95,top):
            chair.tube([rail+V((0,0,z)),rail+V((.09,0,z))],.021,8)
    if window:
        low,high,end = window
        point('Window_Lower',V((0,-d.length/2,low)))
        high += lift
        point('Window_Upper',V((0,end,high)))
        # Door pillars and the dark cab lining keep the engine or cargo
        # paint on the far side from showing through the open windows.
        half = d.width*.43
        chair.box((-half,end-.025,low-.16),(half,end,high))
        bottom,top = {'bus':(.21,.35),'truck':(.25,.55),'tanker':(.24,.51),
                      'van':(.24,.84),'taxi':(1.34,1.78),'tempo':(.41,.60)}[d.kind]
        for sign in (-1,1):
            chair.tube([V((sign*half,bottom-d.length/2,low-.04)),
                        V((sign*half*.88,top-d.length/2,high+.025))],.036,5)
        if d.kind in ('truck','tanker','bus'):
            # A split screen, one door jamb and mirror arms anchored to
            # the front pillars. Window cutouts remove the shell mirrors.
            chair.tube([V((0,bottom-d.length/2,low-.04)),
                        V((0,top-d.length/2,high+.025))],.024,6)
            for sign in (-1,1):
                x = sign*half
                chair.box((x-.045,end-.09,low-.02),(x+.045,end+.005,high+.02))
                mid = (high+low)/2
                stem = V((x*.94,(top+bottom)/2-d.length/2,mid+.18))
                mirror = V((sign*d.width*.557,stem.y-.16,stem.z))
                chair.tube([stem,mirror],.016,6)
                chair.box(mirror-V((.068,.035,.30)),mirror+V((.068,.035,.015)),bevel=.012)
        if d.kind in ('van','taxi','tempo'):
            # Their painted mirror surfaces are inside the glass cutout.
            # Keep real mirror heads on short arms at the base of the pillars.
            reach = (1.025 if d.kind=='taxi' else 1.13)*d.width/2
            for sign in (-1,1):
                stem = V((sign*half,bottom-d.length/2,low+.025))
                mirror = V((sign*reach,stem.y+.05,stem.z+.055))
                chair.tube([stem,mirror],.012,6)
                chair.box(mirror-V((.039,.04,.027)),mirror+V((.039,.036,.045)),bevel=.008)
        if d.kind in ('taxi','tempo'):
            chair.box((-.37+seat.x,seat.y-.69,seat.z-.429),(.37+seat.x,seat.y+.1,seat.z-.405))
    controls = Mesh(d.rubber)
    for side in 'LR':
        peg = seat+offsets['Socket_Peg_'+side]
        if d.kind=='tempo':
            # Keep the pedal and the front of the shoe behind the nose.
            peg.y += .14
        point('Socket_Peg_'+side,peg)
        if d.kind!='scooter':
            chair.box(peg-V((.055,.09,.035)),peg+V((.055,.09,0)))
    if d.kind=='scooter':
        chair.box(seat+V((-.18,-.50,-.525)),seat+V((.18,-.20,-.455)))
    if d.kind not in ('tractor','scooter'):
        chair.box(seat-V((.24,.27,.105)),seat+V((.24,.18,0)),bevel=.04)
        back = .23 if high_cab else .18
        chair.box(seat+V((-.24,back,-.03)),seat+V((.24,back+.07,.48)),bevel=.025)
        chair.box(seat+V((-.16,-.12,-.4)),seat+V((.16,.11,-.10)))
    left,right = [seat+offsets['Socket_Grip_'+s] for s in 'LR']
    centre = (left+right)/2
    if 'Wheel_Turn' in offsets:
        hub = point('Wheel_Turn',centre)
        normal = V((0,.8,.6))
        across = V((1,0,0))
        up = normal.cross(across)
        radius = .225 if high_cab else .185
        rings = []
        for i in range(16):
            a = math.pi*i/8
            radial = math.cos(a)*across+math.sin(a)*up
            rings.append([centre+radial*radius+(.016 if high_cab else .014)*v for v in (radial,-normal,-radial,normal)])
        controls.loft(rings+[rings[0]],caps=False)
        controls.tube([left,right],.014,5)
        controls.tube([centre,centre-up*radius],.014,5)
        chair.tube([centre-normal*.28,centre],.032,6)
    else:
        at = seat+offsets.get('Handlebar',offsets.get('Steering'))
        hub = point('Handlebar',at)
        controls.tube([left,centre,right],.019 if d.kind=='scooter' else .021,8)
        controls.tube([centre,at,at-V((0,0,.24))],.024,6)
    for side,p in zip('LR',(left,right)):
        point('Socket_Grip_'+side,p,hub)
    chair.build(d.name+'__Seat',mat,root)
    controls.build(d.name+'__Controls',mat,hub,hub.location)
