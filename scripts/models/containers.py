"""Four port containers. Run from the project root with blender -b -P scripts/models/containers.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()/'scripts/models'))
from kit import Atlas, Mesh, material, pivot, save, start

# Each source uses 120 pixels per metre, with the front edge down in plan.
def views(detail=1):
    return {'containers_'+key: ('buildings/containers'+suffix+'.webp', x, 212, x+width, 812, detail)
            for key, suffix, x, width in [('f', '', 48, 720), ('s', '', 864, 600),
                                          ('b', '_back', 48, 720), ('l', '_back', 864, 600),
                                          ('t', '_top', 408, 720)]}


def project(atlas):
    def paint(points, n):
        if abs(n.z) > .5:
            key, uv = 't', [(768+120*p.x, 812-120*p.y) for p in points]
        elif abs(n.x) > .5:
            key = 's' if n.x > 0 else 'l'
            uv = [(1164+120*n.x*(p.y-2.5), 812-120*p.z) for p in points]
        else:
            key = 'f' if n.y < 0 else 'b'
            uv = [(408-120*n.y*p.x, 812-120*p.z) for p in points]
        return atlas.face('containers_'+key, uv)
    return paint


def main():
    start()
    atlas = Atlas(views())
    steel = material('Containers', atlas, metal=.7)
    root = pivot('Containers', (0, 0, 0))
    mesh = Mesh(project(atlas))
    # A continuous outer skin closes the seam behind the rails for occlusion.
    mesh.box((-2.97, .02, .02), (2.93, 4.98, 4.98))

    # Fold the galvanized paint around each spindle. Centres measured in the door view.
    def rod(points, n):
        if abs(n.z) > .5:
            return atlas.face('containers_s', [(864+120*p.y, 812-120*p.z+120*(p.x-2.96)) for p in points])
        return atlas.face('containers_s', [(864+120*(p.y if abs(n.x) > .5 else centre+p.x-2.96),
                                            812-120*p.z) for p in points])

    for y in (0, 2.5):
        for z in (0, 2.5):
            # Pairs of castings touch at the bearing plane and meet the adjacent row.
            for x in (-3, 2.8):
                for d in (y, y+2.3):
                    for h in (z, z+2.32):
                        mesh.box((x, d, h), (x+.2, d+.2, h+.18))
            for pixel in ((624, 659, 695, 731) if y == 0 else (848, 883, 919, 955)):
                centre = (pixel-564)*5/448
                mesh.box((2.915, centre-.031, z+.09), (2.988, centre+.031, z+2.41), rod)

    mesh.build('Body', steel, root)
    solid = Mesh(lambda pts, n: [(0, 0)]*len(pts))
    solid.box((-3, 0, 0), (3, 5, 5))
    solid.build('Solid1-convcolonly', steel, root)
    save('Containers', 'containers')
    for suffix, limit in (('', 1024), ('_RMA', 512)):
        path = Path(f'assets/containers/Containers{suffix}.webp.import')
        if 'process/size_limit=' not in path.read_text():
            with path.open('a') as file:
                file.write(f'process/size_limit={limit}\n')


if __name__ == '__main__':
    main()
