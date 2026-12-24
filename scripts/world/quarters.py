"""Occupied blocks inside the city wall. Coordinates and gaps in metres."""
import numpy as np
import math


def blocks(origin,radius,roads,houses,kinds,sizes,front):
    # Two metre cells. Each row of plots has a 4 m walking lane and
    # through lanes carry pedestrians from one district to the next.
    z,x = np.mgrid[-250:208:2,-196:260:2]+1
    ox,oz = origin
    free = np.hypot(x-ox,z-oz)<radius-4
    for a,b,c,d in [(16,24,-128,-25),(-72,24,-2,72),(-34,31,-16,42),(-16,16,-131,-25),
                    (24,58,-84,34),(-156,156,-27,-13),
                    (-112,-94,96,114)]:
        free &= ~((x>a)&(x<b)&(z>c)&(z<d))
    for road in roads:
        if road['name'] not in ('north_south','west_east','old_city_north','old_city_south'): continue
        for a,b in road['p']:
            if abs(a-ox)>250 or abs(b-oz)>250: continue
            i,j = int((a+196)/2),int((b+250)/2)
            region = np.s_[max(j-9,0):j+10,max(i-9,0):i+10]
            verge = 7.2 if max(abs(a),abs(b))>146 else 4.2
            if a>190 and abs(b+20)<32:  # rising east gate approach
                verge = 14
            free[region] &= np.hypot(x[region]-a,z[region]-b)>road['wide']/2+verge
    for k,a,_,b,t in houses:
        if math.hypot(a-ox,b-oz)>255: continue
        name = kinds[k]
        w,d,_ = sizes[name]
        u = (x-a)*math.cos(t)-(z-b)*math.sin(t)
        v = (x-a)*math.sin(t)+(z-b)*math.cos(t)-front.get(name,0)
        margin = 1.5 if name.startswith('city_wall') else 4.95
        free &= ~((abs(u)<w/2+margin)&(v>-d-margin)&(v<margin))
        if name in ('round_dome','red_temple','dome_hall'):
            free &= ~((abs(u)<7)&(v>0)&(v<80))
    free &= (abs(z+20)%78>=4)&(abs(x-40)%132>=4)
    # Split at each change of depth around a bend or courtyard.
    result = []
    for j in range(len(x)):
        while free[j].any():
            i = free[j].argmax()
            part = free[j:j+37,i:i+64]
            widths = np.minimum.accumulate(np.cumprod(part,axis=1).sum(1))
            score = widths*np.arange(1,len(widths)+1)
            score[(widths<3)|(np.arange(len(score))<2)] = 0
            if not score.max():
                free[j,i] = False
                continue
            h = score.argmax()+1
            w = widths[h-1]
            part[:h,:w] = False
            result.append((int(x[j,i]+w-1),int(z[j,i]+2*h-1),int(2*w),int(2*h)))
    print('City blocks',len(result),'area',sum(w*d for a,b,w,d in result))
    return result
