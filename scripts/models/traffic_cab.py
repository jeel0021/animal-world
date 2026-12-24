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
        # The character faces into the cab. Its left hand follows the upright.
        start = V((-d.width/2-.83,seat.y,0))
        point('Cab_Start',start)
        for x,end,z in ((.29,.61,.30),(.61,.93,.60)):
            chair.box(start+V((x,-.29,z-.05)),start+V((end,.29,z)))
        for y in (-.25,.25):
            chair.box(start+V((.54,y-.02,.26)),start+V((.84,y+.02,.56)))
        rail = start+V((.50,.32,0))
        point('Cab_Rail',rail)
        chair.tube([rail+V((.36,0,.72)),rail+V((0,0,.72)),
                    rail+V((0,0,1.99)),rail+V((.36,0,1.99))],.017,8)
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
        if d.kind in ('taxi','tempo'):
            chair.box((-.37+seat.x,seat.y-.69,seat.z-.429),(.37+seat.x,seat.y+.1,seat.z-.405))
    controls = Mesh(d.rubber)
    for side in 'LR':
        peg = seat+offsets['Socket_Peg_'+side]
        point('Socket_Peg_'+side,peg)
        if d.kind!='scooter':
            chair.box(peg-V((.055,.09,.035)),peg+V((.055,.09,0)))
    if d.kind=='scooter':
        chair.box(seat+V((-.18,-.50,-.525)),seat+V((.18,-.20,-.455)))
    if d.kind not in ('tractor','scooter'):
        chair.box(seat-V((.24,.27,.105)),seat+V((.24,.18,0)),bevel=.04)
        chair.box(seat+V((-.24,.18,-.03)),seat+V((.24,.25,.48)),bevel=.025)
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
