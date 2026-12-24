"""Shared local layouts. Front faces +Z. Each fitting is kind, x, y, z, yaw, scale.
The toll origin is the road centre under the gantry. Others start at the front
of the pad. Write the gantry to boards with TOLL_ROWS and TOLL_SPAN instead
of duplicating it in the ordinary prop stream.
"""
from math import pi

TOLL_ROWS = [['Toll', 'ahead', 0]]
TOLL_SPAN = 21.0
FITTINGS = {
    # Food stops. Keep the central path open and the additions inside the
    # frontage and the first 2 m of the apron. One shared set per shop.
    'pan_shop': [
        ('WoodCrate', -.86, 0, .31, -.08, .61),
        ('Stool', .86, 0, .37, .14, 1),
    ],
    'juice_stall': [
        ('WoodCrate', -1.18, 0, .41, -.05, .57),
        ('WoodCrate', -1.18, .456, .41, .03, .50),
        ('WoodCrate', 1.18, 0, .35, .08, .57),
    ],
    'cafe': [
        ('Planter', -3.46, 0, .45, 0, .87),
        ('WaitSeats', 2.49, 0, .48, 0, .92),
        ('Planter', 3.98, 0, .48, pi/2, .44),
    ],
    'pizza_shop': [
        # Delivery bay faces the street. Two of the three rails stay free.
        ('Scooter', 3.05, 0, .94, 0, 1),
        ('Bicycle', -3.48, 0, 1, 0, 1),
    ],
    'burger_shop': [
        # Outside the mast line on the left, clear of the drive-up side.
        ('FoldingTable', -3.18, .004, .83, 0, 1),
        ('PlasticChair', -4, 0, .83, pi/2, 1),
        ('PlasticChair', -2.36, 0, .83, -pi/2, 1),
        ('ChaiGlass', -3.4, .804, .83, 0, .86),
    ],
    'dhaba': [
        # Keep both side entrances and the centre clear for truck drivers.
        ('Bench', -5.63, 0, .46, 0, 1.15),
        ('WoodCrate', 6.2, 0, .46, 0, .83),
        ('WoodCrate', 5.34, 0, .46, .12, .72),
    ],
    'toll_plaza': [
        ('HighwayGantry', 0, 0, 0, 0, 1),
        # Service windows face the driver on the adjacent lane.
        *[('HelpBooth', x, 0, -2.2, pi/2, 1) for x in (-10.0, -3.35, 3.35)],
        *[('Barrier', x, 0, 1.8, pi/2, 1) for x in (-10.05, -3.35, 3.35, 10.05)],
        *[('Cone', x, 0, 3.6, 0, 1) for x in (-3.35, 3.35)],
        *[('StopLine', x, 0, .8, 0, 1) for x in (-6.7, 0, 6.7)],
        *[('ArrowAhead', x, 0, 5.2, 0, 1) for x in (-6.7, 0, 6.7)],
        ('HighwayLamp', -9.335, 0, -4.8, 0, 1),
        ('HighwayLamp', 9.335, 0, -4.8, pi, 1),
    ],
    'truck_bay': [
        # Three 4.4 by 12 metre stalls with wheel stops at the back.
        *[('LaneDash', x, 0, z, 0, 1) for x in (-6.6, -2.2, 2.2, 6.6)
          for z in (-1.5, -4.5, -7.5, -10.5)],
        *[('Barrier', x, 0, -12.5, 0, 1) for x in (-4.4, 0, 4.4)],
        ('TyreMarks', -4.4, 0, -6, 0, 1),
        ('OilStain', .4, 0, -9.5, 0, 1),
        ('HighwayLamp', -5.435, 0, -12.5, 0, 1),
        ('HighwayLamp', 5.435, 0, -12.5, pi, 1),
    ],
    'bus_stop': [
        ('BusStop', 0, 0, -1.5, 0, 1),  # includes the bench
        ('TwinBins', 2.95, 0, -1.8, 0, 1),
        ('Planter', -3.25, 0, -1.8, 0, 1),
        *[('TactilePath', x, 0, -.2, 0, 1) for x in (-1.5, -.5, .5, 1.5)],
    ],
    'hoarding': [
        ('Billboard', 0, 0, -1.8, 0, 1),
        *[('CrashBarrier', x, 0, -.35, 0, 1) for x in (-1.5, 1.5)],
    ],

    'salon': [('RoofTank', 1.79, 2.83, -3.20, 0, .55)],
    'kirana': [
        ('Sacks', -1.95, .065, -.42, 0, 1.05),
        ('Sacks', -1.06, .065, -.32, .08, .89),
        ('VegCrate', 2.15, .065, -.33, 0, .86),
        ('Scales', 1.48, .88, -.40, 0, .82),
    ],
    'mart': [],
    'medical_store': [('Bench', -1.92, 0, .32, 0, .95)],
    'mobile_shop': [('RoofTank', -1.72, 2.81, -2.55, 0, .55)],
    'petrol_pump': [
        ('BushPot', 8.59, 0, -2.66, 0, .9),
        *[('FuelPump', x, .21, z, yaw, 1.08) for x in (-4.17, 4.17)
          for z, yaw in [(-4.18, 0), (-4.82, pi)]],
    ],
    'tyre_shop': [
        ('TyreStack', -1.78, .06, -.84, 0, .98),
        ('TyreStack', -.98, .06, -.89, 0, .88),
        ('TyreSpare', -1.46, .62, -.19, 0, 1),
        ('FoldingTable', .18, .065, -3.35, 0, 1.12),
    ],
    'mall': [('Bench', -7.56, 0, 1.38, 0, 1), ('Bench', 7.62, 0, 1.38, 0, 1)],
}
