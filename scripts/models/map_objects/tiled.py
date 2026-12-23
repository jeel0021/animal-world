"""Construction shared by the Old City row houses. Draw in elevation pixels."""
from hull import Hull
from kit import Atlas, Mesh, V, material, picture, pivot, start, studio, painted, spread
import numpy as np


class Tiled(Hull):
    def __init__(self, folder, width, height, bounds, wall, sides, roof, eave, stone, wood,
                 prepare=None, extra=None, projection=0):
        start()
        self.folder = folder
        self.name = ''.join(word.capitalize() for word in folder.split('_'))
        x0, top, x1, self.g = bounds
        self.cx = (x0+x1)/2
        self.s = width/(x1-x0)
        self.sz = height/(self.g-top)
        self.l, self.r, self.d = wall
        self.w, self.left = sides
        self.cols = 0
        self.m = Mesh(None)
        self.m.edge = .32
        front, rear, plan = [picture('buildings/'+folder+s+'.webp') for s in ('', '_back', '_top')]
        crops, masks = {}, {}

        def crop(key, src, box, detail=1):
            l,t,r,b = box
            rgb = src[t:b,l:r]
            mask = painted(rgb, studio(src))
            crops[key] = (spread(rgb, 12, mask), l,t,r,b,detail)
            masks[key] = mask

        if extra:
            extra(crop, front, rear, plan)
        if prepare:
            prepare(front, rear)
        a, b, c, d, ridge = roof
        crop('top', plan, (a,b,c,d), 1.08)
        for src, face, side, origin in ((front,'front','side',self.w), (rear,'back','left',self.left)):
            crop(face, src, (x0,eave-10,x1,self.g))
            left = origin-32-(projection if side == 'side' else 0)
            right = origin+self.d+32+(projection if side == 'left' else 0)
            crop(side, src, (left,top,right,self.g), .91)
        self.A = Atlas(crops, 1024, masks=masks)
        self.M = material(self.name, self.A, metal=0)
        self.root = pivot(self.name, (0,0,0))
        self.stone = self.swatch(*stone)
        self.wood = self.swatch(*wood)
        self.tile = self.swatch(a+15,ridge+24,c-15,ridge+63,'top')
        self.roof_box = roof
        self.bounds = bounds
        self.eave = eave

    def at(self, x, y, d):
        return V(((x-self.cx)*self.s, d*self.s, (self.g-y)*self.sz))

    def elevation(self, pts, n):
        if abs(n.z) > .7:
            return self.stone(pts,n)
        if abs(n.x) > .7:
            key = 'side' if n.x > 0 else 'left'
            u = lambda p: self.w+p.y/self.s if n.x > 0 else self.left+self.d-p.y/self.s
        else:
            key = 'front' if n.y < 0 else 'back'
            u = lambda p: self.cx + (-1 if n.y > 0 else 1)*p.x/self.s
        return self.A.face(key, [(u(p), self.g-p.z/self.sz) for p in pts])

    def brick(self, l,r,t,b,f,d, paint=None):
        self.m.box(self.at(l,b,f), self.at(r,t,d), paint or self.elevation)

    def facade(self, back, rows, bottom, start=0):
        """Each bay is a wall with a raised surround, a deep reveal and its own leaf."""
        def point(x,y,depth=0):
            return self.at(2*self.cx-x if back else x, y, self.d-depth if back else start+depth)

        def face(path, paint=None):
            self.m.face([point(*q) for q in path], paint or self.elevation)

        def rect(l,r,t,b,depth=0):
            return [(l,b,depth),(r,b,depth),(r,t,depth),(l,t,depth)]

        def join(path, z0, z1, paint):
            for a,b in zip(path,path[1:]+path[:1]):
                face([(*a,z0),(*b,z0),(*b,z1),(*a,z1)], paint)

        y0 = self.eave
        for y1, openings in rows:
            cuts = [self.l]+[(a[1]+b[0])/2 for a,b in zip(openings,openings[1:])]+[self.r]
            for (l,r,t,b,il,ir,it,ib,rise,sill), x0,x1 in zip(openings,cuts,cuts[1:]):
                # Walk anticlockwise from the lower left in the elevation.
                def outline(left,right,head,foot,h):
                    if not h:
                        return [(left,foot),(right,foot),(right,head),(left,head)]
                    return [(left,foot),(right,foot)]+[
                        (left+(right-left)*u,head+h*v) for u,v in
                        ((1,1),(.94,.69),(.78,.39),(.5,0),(.22,.39),(.06,.69),(0,1))]
                outer = outline(l,r,t,b,rise if self.folder == 'tile_house_b' else 0)
                inner = outline(il,ir,it,ib,rise)
                # Four contiguous strips between the bay and the frame.
                def annulus(a, c, depth):
                    for i,j in ((0,1),(1,2),(-1,0)):
                        face([(*q,depth) for q in (a[i],a[j],c[j],c[i])])
                    face([(*q,depth) for q in a[2:]+c[2:][::-1]])
                annulus(outline(x0,x1,y0,y1,0), outer, 0)
                join(outer,0,-6,self.stone)
                annulus(outer,inner,-6)
                join(inner,-6,12,self.stone)
                face([(*q,12) for q in inner])
                if sill:
                    sl,sr = (2*self.cx-r,2*self.cx-l) if back else (l,r)
                    f,d = (self.d-1,self.d+12) if back else (start-12,start+1)
                    self.brick(sl-4,sr+4,ib,b,f,d,lambda p,n: self.elevation(p,n) if abs(n.y)>.9 else self.stone(p,n))
            y0 = y1
        if y0 < bottom:
            face(rect(self.l,self.r,y0,bottom))

    def structure(self, front, rear, depth, ridge, peak, bottom, start=0, porch=0):
        l,r,d,e = self.l,self.r,self.d,self.eave
        self.facade(False,front,bottom,start)
        self.facade(True,rear,bottom)
        for x,sign in ((l,-1),(r,1)):
            pts = [self.at(x,y,z) for y,z in ((bottom,start),(bottom,d),(e,d),(e,start))]
            self.m.face(pts[::sign], self.elevation)
        self.m.face([self.at(x,bottom,z) for x,z in ((l,start),(l,d),(r,d),(r,start))],self.stone)
        self.m.face([self.at(x,e,z) for x,z in ((l,start),(r,start),(r,d),(l,d))],self.wood)
        self.solid(l,r,e,start,d,bottom)
        f,far = depth
        x0,top,x1,_ = self.bounds
        a,b,c,h,cap = self.roof_box
        # Close the whole attic, including the span over an open porch.
        def line(z):
            return peak+(e-peak)*abs(z-ridge)/(ridge-f if z<ridge else far-ridge)
        def prism(left,right,section,paint):
            self.m.loft([[self.at(x,y,z) for z,y in section] for x in (left,right)],paint)
        prism(l,r,[(porch,e+2),(d,e+2),(d,line(d)),(ridge,peak),(porch,line(porch))],
              lambda p,n: self.elevation(p,n) if abs(n.x)>.9 else self.wood(p,n))
        for end,edge,center in ((f,h-4,cap+17),(far,b+4,cap-17)):
            def roof_paint(pts,n):
                if n.z > .4:
                    return self.A.face('top',[(a+5+(self.cx+p.x/self.s-x0)*(c-a-10)/(x1-x0),
                        center+(edge-center)*(p.y/self.s-ridge)/(end-ridge)) for p in pts])
                if n.z < -.4:
                    return self.wood(pts,n)
                if abs(n.x)>.9:
                    # Sample just inside the rake, away from the studio outline.
                    key = 'side' if n.x > 0 else 'left'
                    def rake(p):
                        z = p.y/self.s
                        y = self.g-p.z/self.sz
                        z = ridge + .91*(z-ridge)
                        x = self.w+z if n.x > 0 else self.left+d-z
                        return x, line(z)-9 + .91*(y-line(p.y/self.s)+12)
                    return self.A.face(key,[rake(p) for p in pts])
                return self.tile(pts,n)
            prism(x0,x1,[(end,e-12),(ridge,peak-12),(ridge,peak+2),(end,e+2)],roof_paint)
        def cap_paint(pts,n):
            if abs(n.x)>.9:
                return self.tile(pts,n)
            return self.A.face('top',[(a+4+(p.x/self.s+self.cx-x0)*(c-a-8)/(x1-x0),
                                       cap-(p.y/self.s-ridge)) for p in pts])
        prism(x0,x1,[(ridge+j,top+k) for j,k in
              ((-16,34),(-16,12),(-10,3),(0,0),(10,3),(16,12),(16,34))],cap_paint)

    def band(self,t,b,over):
        self.brick(self.l-over,self.r+over,t,b,-over,self.d+over)

    def dentils(self, xs, zs, t,b, half, over, front=0):
        def block(l,r,f,d,axis,sign):
            # The wall and the continuous course above close the two buried faces.
            corners = [(l,f),(r,f),(r,d),(l,d)]
            low, high = [[self.at(x,y,z) for x,z in corners] for y in (b,t)]
            self.m.face(low[::-1],self.stone)
            for i in range(4):
                j = (i+1)%4
                normal = ((0,-1),(1,0),(0,1),(-1,0))[i][axis]
                if normal != -sign:
                    self.m.face([low[i],low[j],high[j],high[i]],
                                self.elevation if normal else self.stone)
        for x in xs:
            block(x-half,x+half,front-over,front,1,-1)
            block(x-half,x+half,self.d,self.d+over,1,1)
        for z in zs:
            block(self.l-over,self.l,z-half,z+half,0,-1)
            block(self.r,self.r+over,z-half,z+half,0,1)
