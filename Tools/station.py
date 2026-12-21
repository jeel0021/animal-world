"""Build an editable Godot scene. Coordinates in metres relative to the river."""
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
models=set((root/'Design/selection.txt').read_text().split())
used=Counter()
resources=[]
nodes=['[node name="Station" type="Node3D"]']
def group(name):
    global parent
    parent=name
    nodes.append(f'[node name="{name}" type="Node3D" parent="."]')
def node(name,kind,x,y,z,r=0,props=''):
    used[name]+=1
    nodes.append(f'[node name="{name}_{used[name]}" {kind} parent="{parent}"]\nposition = Vector3({x}, {y}, {z})\nrotation_degrees = Vector3(0, {r}, 0)\n'+props)
def put(name,x,z,r=0,y=0,s=(1,1,1)):
    assert name in models
    node(name,f'instance=ExtResource("{name}")',x,y,z,r,f'scale = Vector3{s}')
def block(x,z,w,d,h=1,y=0):
    key='box'+str(len(resources))
    resources.append(f'[sub_resource type="BoxShape3D" id="{key}"]\nsize = Vector3({w},{h},{d})')
    node('Body','type="StaticBody3D"',x,y+h/2,z)
    nodes.append(f'[node name="Shape" type="CollisionShape3D" parent="{parent}/Body_{used["Body"]}"]\nshape = SubResource("{key}")')
def light(x,z,color,energy,radius,y=2.58):
    node('Pool','type="OmniLight3D"',x,y,z,props=f'light_color = Color({color},1)\nlight_energy = {energy}\nomni_range = {radius}\nomni_attenuation = 1.4')
group('Architecture')
for x in [-3,0,3]:
    for z in [19.5,22.5]:
        put('floor_ceiling_1',x,z,y=-.01,s=(.744,1,.744))
        put('floor_ceiling_2',x,z,y=3.01,s=(.744,1,.744))
    put('arc_1_wall_1',x,18)
    put('wall_1',x,24,180,s=(.74,1,1))
    for z in [18,24]:
        put('beam_1',x,z,y=3.06,s=(.75,.65,1.8))
for sign in [-1,1]:
    for z in [19.5,22.5]:
        put('window_1_single_no_glass',4.5*sign,z,-90*sign,s=(.75,1,1))
    for z in [18,21,24]:
        put('pillar_1',4.5*sign,z)
        put('pillar_1',4.5*sign,z,y=-3)
    block(4.5*sign,21,.25,6,3)
    block(2.85*sign,18,3.3,.4,3)
    put('beam_1',3*sign,18,y=.85,s=(.72,.34,.6))
    put('pillar_1',1.5*sign,18,y=-3)
block(0,24,9,.25,3)
block(0,21,9,6,.22,-.22)
for x in [-3,0,3]:
    put('beam_1',x,18,y=-.2,s=(.75,1,.82))
group('Jetty')
for i in range(8):
    z=16.5-3*i
    put('floor_ceiling_1',0,z,y=-.01,s=(.596,1,.744))
    for side in [-1,1]:
        if i!=1:put('beam_1',1.14*side,z,90,.56,(.75,.19,.35))
        put('beam_1',1.14*side,z,90,-.16,(.75,.65,.7))
        put('pillar_1',1.14*side,z-1.5,y=-1.6,s=(.29,.76,.29))
block(0,6,2.38,24,.2,-.2)
for side in [-1,1]:
    block(1.14*side,3,.14,18,.8)
    block(1.14*side,16.5,.14,3,.8)
    # The first opening on each side leads to a riverbank.
    for j in range(2):
        x=side*(2.7+3*j)
        put('floor_ceiling_1',x,13.5,90,-.01,(.596,1,.744))
        for z in [12.36,14.64]:
            put('beam_1',x,z,y=-.16,s=(.75,.65,.7))
            put('pillar_1',side*(1.45+3*j),z,y=-1.7,s=(.28,.59,.28))
    block(4.19*side,13.5,6.02,2.38,.2,-.2)
block(0,-6,2.4,.12,.9)
put('beam_1',0,-6,y=.56,s=(.57,.19,.35))
group('RadioDesk')
put('table_large_2',-2.85,19.42)
block(-2.85,19.42,1.72,.9)
put('pc_monitor_mp_1',-2.92,19.26,8,.96)
put('pc_keyboard_mp_1',-2.89,19.69,4,.96)
put('pc_mouse_mp_1',-2.48,19.7,y=.96)
put('pc_mp_1',-3.53,19.33,y=.96)
put('walkie_talkie_1',-2.23,19.49,-15,.96)
put('potted_cactus_mp_1',-2.3,19.12,y=.96)
put('chair_mp_1',-2.94,20.36,160)
block(-2.94,20.36,.48,.48,.6)
put('clock_1',-1.5,18.25,y=2.18)
put('vent_1',-2.96,23.89,180,2.34)
put('pipe_1',-4.08,23.66)
put('pipe_1',-3.77,23.66)
group('ListeningRoom')
put('armchair_1',3,23.68,180)
block(3,23.17,1.52,1.05)
put('coffee_table_1',2.91,21.96)
block(2.91,21.96,1.64,.64,.66)
put('open_book_mp_1',2.75,21.98,161,.66)
put('pencil_mp_1',3.08,22.02,31,.66)
put('glass_bottle_1',3.51,21.89,y=.66)
put('notebook_1',2.29,21.95,14,.66)
put('table_large_2',2.97,19.2)
block(2.97,19.2,1.7,.9)
put('tv_mp_1',3.14,19.16,-9,.96)
put('vhs_tape_1',2.46,19.34,27,.96)
put('cassette_tape_mp_1',2.65,19.46,-8,.96)
group('Stores')
for x in [-2.92,-2.15]:put('shelf_mp_2',x,23.61,180)
block(-2.53,23.61,1.54,.5,1.4)
put('canned_food_mp_1',-2.78,23.52,y=1.4)
put('canned_food_mp_2',-2.58,23.52,y=1.4)
put('wooden_crate_1',-2.11,23.59,180,1.4)
put('cardboard_box_2',-1.31,23.38,-6)
put('cardboard_box_1',-1.31,23.38,5,.73)
block(-1.31,23.38,.78,.78)
put('metal_barrel_mp_1',-3.9,22.74)
put('metal_barrel_mp_1',-3.84,21.9,68)
block(-3.89,22.3,.8,1.64)
put('jerrycan_1',-3.88,22.73,20,1.08)
put('supply_crate_1',-2.54,22.96,8)
block(-2.54,22.96,.7,.48,.37)
group('Power')
put('ceiling_fan_mp_1',0,20.4,y=2.98)
for x in [-2.9,2.9]:
    put('ceiling_lamp_1_on',x,21,y=2.99)
    light(x,21,'1,.57,.24',2.8,4.8)
put('lamp_1_on',-.2,23.85,180,2.57)
light(0,23.46,'1,.56,.22',1.6,3,2.35)
group('Signal')
put('pipe_1',-2.88,19.1,y=3,s=(.6,1.6,.6))
for i in range(5):
    put('beam_1',-2.88,19.1,y=5.2+i*.54,s=(.72-i*.095,.09,.19))
for x in [-3,3]:
    put('lamp_1_on',x,17.75,180,2.81)
    light(x,17.5,'1,.46,.18',2.2,3.3,2.5)
resources.append('[sub_resource type="StandardMaterial3D" id="Amber"]\nshading_mode = 0\nalbedo_color = Color(1,0.71,0.24,1)')
resources.append('[sub_resource type="CylinderMesh" id="Lens"]\nmaterial = SubResource("Amber")\ntop_radius = 0.066\nbottom_radius = 0.066\nheight = 0.09\nradial_segments = 8')
for z in [-6,0,6,12,18]:
    for side in [-1,1]:
        x=side*1.14
        put('pipe_1',x,z,y=.64,s=(.32,.1,.32))
        node('Guide','type="MeshInstance3D"',x,.91,z,props='mesh = SubResource("Lens")')
        put('ceiling_lamp_1_on',x,z,y=1.04,s=(.18,.68,.18))
    light(0,z,'1,.59,.23',.68,2.45,1.06)
light(0,18.95,'1,.67,.32',1.35,4.4,2.4)
light(-2.98,19.68,'0.33,0.82,1',.48,1.5,1.38)
group("Roof")
block(0,21,9,6,.08,2.97)
assert not models-set(used),models-set(used)
refs=[f'[ext_resource type="PackedScene" path="res://Kit/PSX/{n}.glb" id="{n}"]' for n in sorted(models)]
(root/'World/Station.tscn').write_text('\n\n'.join(['[gd_scene format=3]']+refs+resources+nodes).replace(',.',',0.')+'\n')
print(sum(used[n] for n in models),'instances')
