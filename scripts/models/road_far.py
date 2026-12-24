"""Skyline geometry for the roadside set. Pass views(key) to the skyline
atlas crops and use build(name, atlas) for the seven names in VIEWS.
Coordinates, source views and the ground datum are shared with road_shops.
"""
from road_shops import Shop, VIEWS, crops, Mesh

def views(key):
    # No undersides at skyline distance.
    return dict(list(crops(key))[:5])

def build(key,atlas):
    s=Shop.__new__(Shop)
    s.key,s.A,s.m=key,atlas,Mesh(None)
    globals()[key](s)
    assert sum(len(face)-2 for face in s.m.f)<=120
    return s.m

def shell(s,w,d,h,front,right,back,left,roof):
    s.box(0,d/2,0,w,d,h,(*roof,4),front,right=(*right,1),back=(*back,2),left=(*left,3),top=(*roof,4))

def salon(s):
    shell(s,5.9,4,2.9,(45,17,267,112),(340,19,487,112),(53,136,259,227),(334,139,480,227),(60,246,233,337))
    s.tube([(1.79,3.2,2.89),(1.79,3.2,3.3)],.36,(224,6,242,15),8)
    s.box(0,0,2.26,6,.4,.52,(44,18,267,37))

def kirana(s):
    shell(s,5.64,4,3.21,(45,6,256,108),(343,11,488,109),(47,129,252,223),(310,129,449,224),(57,240,240,327))
    s.m.loft([[(x,y,z+dz) for x,y,z in [(-3,-1.04,2.2),(3,-1.04,2.2),(3,.02,2.54),(-3,.02,2.54)]] for dz in (0,.1)],s.paint((43,34,253,45)),flat=True)

def mart(s):
    shell(s,17.8,10,4.7,(17,26,305,103),(354,29,527,102),(14,135,304,209),(343,135,510,209),(14,235,259,331))
    s.box(0,-.79,2.9,5.95,1.68,.42,(111,47,205,54))
    for x in (-2.28,2.28): s.box(x,-1.41,0,.24,.26,2.93,(114,48,199,52))

def medical_store(s):
    shell(s,4.9,3.78,3.2,(55,20,246,127),(337,22,483,128),(58,156,245,264),(324,154,471,265),(59,281,243,382))
    s.box(0,.06,3.17,1.55,.32,.48,(123,5,179,15))

def mobile_shop(s):
    shell(s,4.85,3.28,2.9,(48,21,246,115),(355,24,482,116),(47,151,249,236),(332,151,472,237),(54,261,242,349))
    s.box(1.09,-.19,2.3,2.06,.4,.79,(164,14,168,24),(162,10,242,35))
    s.tube([(-1.72,2.55,2.89),(-1.72,2.55,3.2)],.34,(73,132,92,145,2),8)

def petrol_pump(s):
    s.box(0,4.5,5,16,9,1.14,(329,46,483,64,1),(34,46,247,64),back=(71,208,280,226,2),top=(26,350,210,466,4))
    s.box(-9.04,.68,0,1.48,.55,7.55,(283,184,297,309,2),(10,22,29,148))
    s.box(10,5.6,0,4,5,3.4,(463,99,530,150,1),(213,94,297,151),top=(216,356,257,444,4),back=(9,260,99,312,2))
    for x in (-4.65,4.65):
        for y in (2.42,6.58): s.box(x,y,0,.45,.45,5,(71,69,79,148))
        s.box(x,4.5,0,1,.74,2.44,(91,111,109,148))

def tyre_shop(s):
    # Retain the shed's open sides and the fall of its roof.
    s.box(0,3.98,0,4.64,.12,2.51,(52,150,245,223,2))
    for x in (-2.26,2.26):
        s.box(x,.12,0,.16,.16,3.08,(50,42,54,104))
        s.box(x,3.29,0,.14,1.48,2.49,(435,36,484,108,1))
    s.m.loft([[(x,y,z+dz) for x,y,z in [(-2.5,-.24,3.08),(2.5,-.24,3.08),(2.5,4.12,2.46),(-2.5,4.12,2.46)]] for dz in (0,.11)],s.paint((59,244,235,348,4)),flat=True)
    s.box(0,.08,2.47,4.6,.19,.65,(56,19,243,35))
    s.tube([(-1.77,.84,0),(-1.77,.84,.79)],.34,(66,72,79,87),8)
