"""Open bus shelter with a bench wholly within its walls."""
import numpy as np
from prop_views import views as source_views


def clean_views(sheet, index):
    for key, (rgb, mask) in source_views(sheet, index):
        if sheet == 'road_city' and index == 2 and key in 'FRBL':
            h, w = mask.shape
            x0, x1 = (10, w-10) if key in 'FB' else (12, w-12)
            y0 = 26
            y1 = min(177, h-60) if key in 'RL' else min(142, h-90)
            yy, xx = np.mgrid[y0:y1, x0:x1]
            # A smooth milk-glass tint replaces the palm silhouettes and their cut mask.
            tint = .66 + .045*(yy-y0)/max(y1-y0, 1) + .025*(xx-x0)/max(x1-x0, 1)
            rgb[y0:y1, x0:x1] = np.stack((tint*.94, tint, tint*1.02), -1)
            mask[y0:y1, x0:x1] = True
        yield key, (rgb, mask)


def bus_stop(d):
    steel = d.strip('T', .05, .10, .44, .35)
    boards = d.strip('B', .18, .76, .82, .94)
    wood = d.strip('U', .35, .80, .66, .94)
    glass = d.strip('B', .20, .15, .80, .49)
    d.box(0, 349, 0, 147, 235, 243, steel)
    for x in (0, 344):
        for y in (0, 142):
            plate_x = 0 if x == 0 else 340
            plate_y = 0 if y == 0 else 138
            d.box(plate_x, plate_x+9, plate_y, plate_y+9, 0, 4, steel)
            d.box(x, x+5, y, y+5, 4, 235, steel)
    d.box(290, 295, 0, 5, 0, 235, steel)
    d.box(5, 344, 142, 147, 0, 85, boards)
    d.box(5, 344, 142, 147, 85, 235, glass)
    for x in (0, 344):
        d.box(x, x+5, 5, 142, 0, 235)
    # Three separate seat boards, two back boards, and two supports touch the floor.
    for y in (106, 118, 130):
        d.box(79, 271, y, y+10, 37, 39.3, wood)
    for z in (48, 64):
        d.box(79, 271, 137, 142, z, z+11, wood)
    for x in (94, 251):
        d.box(x, x+6, 110, 140, 0, 37, steel)


BUS_STOP = dict(BusStop=(bus_stop, 349, 147, 243, 4/349, 260))
