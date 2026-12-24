"""Shared Things meshes at local Godot coordinates. Each row gives the
mesh name, x, y, z in metres, yaw in radians and uniform scale. Front is +Z.
"""
FITTINGS = {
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
          for z, yaw in [(-4.18, 0), (-4.82, 3.141592653589793)]],
    ],
    'tyre_shop': [
        ('TyreStack', -1.78, .06, -.84, 0, .98),
        ('TyreStack', -.98, .06, -.89, 0, .88),
        ('TyreSpare', -1.46, .62, -.19, 0, 1),
        ('FoldingTable', .18, .065, -3.35, 0, 1.12),
    ],
    'mall': [('Bench', -7.56, 0, 1.38, 0, 1), ('Bench', 7.62, 0, 1.38, 0, 1)],
}
