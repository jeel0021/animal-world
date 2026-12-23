"""Old City masonry. Heights, plans and profiles use elevation pixels."""
from hull import Hull
from kit import Atlas, Mesh, V, material, picture, pivot, start, studio, painted, spread


class Masonry(Hull):
    def __init__(self, folder, height, top, ground, center, views, prepare=None, size=1024):
        start()
        self.folder = folder
        self.name = ''.join(word.capitalize() for word in folder.split('_'))
        self.g, self.cx, self.s = ground, center, height/(ground-top)
        self.cols = 0
        self.m = Mesh(None)
        sources = [picture('buildings/'+folder+s+'.webp') for s in ('','_back','_top')]
        crops, masks = {}, {}
        def crop(key, src, l,t,r,b, detail=1):
            rgb = src[t:b,l:r]
            mask = painted(rgb,studio(src))
            crops[key] = (spread(rgb,12,mask),l,t,r,b,detail)
            masks[key] = mask
        if prepare:
            prepare(crop,*sources)
        for key,src,box in zip(('front','side','back','left','top'),(0,0,1,1,2),views):
            crop(key,sources[src],*box)
        self.A = Atlas(crops,size,masks=masks)
        self.M = material(self.name,self.A,metal=0)
        self.root = pivot(self.name,(0,0,0))

    def at(self,x,y,d):
        return V(((x-self.cx)*self.s,d*self.s,(self.g-y)*self.s))

    def pixel(self,p):
        return self.cx+p.x/self.s,self.g-p.z/self.s,p.y/self.s

    def project(self,key,uv):
        return lambda pts,n: self.A.face(key,[uv(*self.pixel(p)) for p in pts])

    def brick(self,l,r,t,b,f,d,paint):
        self.m.box(self.at(l,b,f),self.at(r,t,d),paint)

    def collision(self,rings):
        m = Mesh(lambda p,n: [(0,0)]*len(p))
        m.loft(rings)
        self.cols += 1
        m.build(f'Solid{self.cols}-convcolonly',self.M,self.root)
