"""Tiny preview renderer for Minecraft item models made of cubes (orthographic, painter's algorithm, MC face shading)."""
import json, math, sys
from PIL import Image, ImageDraw
def rot_matrix(rx, ry, rz):
    def Rx(a): c,s=math.cos(a),math.sin(a); return [[1,0,0],[0,c,-s],[0,s,c]]
    def Ry(a): c,s=math.cos(a),math.sin(a); return [[c,0,s],[0,1,0],[-s,0,c]]
    def Rz(a): c,s=math.cos(a),math.sin(a); return [[c,-s,0],[s,c,0],[0,0,1]]
    def mm(A,B): return [[sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mm(mm(Rx(math.radians(rx)),Ry(math.radians(ry))),Rz(math.radians(rz)))
def ap(M,v): return [sum(M[i][k]*v[k] for k in range(3)) for i in range(3)]
SHADE={'up':1.0,'down':0.5,'north':0.8,'south':0.8,'east':0.6,'west':0.6}
def faces_of(el):
    (x0,y0,z0),(x1,y1,z1)=el['from'],el['to']
    return {
     'north':[(x1,y1,z0),(x0,y1,z0),(x0,y0,z0),(x1,y0,z0)],
     'south':[(x0,y1,z1),(x1,y1,z1),(x1,y0,z1),(x0,y0,z1)],
     'west': [(x0,y1,z0),(x0,y1,z1),(x0,y0,z1),(x0,y0,z0)],
     'east': [(x1,y1,z1),(x1,y1,z0),(x1,y0,z0),(x1,y0,z1)],
     'up':   [(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],
     'down': [(x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0)]}
def default_uv(el,f):
    (x0,y0,z0),(x1,y1,z1)=el['from'],el['to']
    return {'north':[16-x1,16-y1,16-x0,16-y0],'south':[x0,16-y1,x1,16-y0],'west':[z0,16-y1,z1,16-y0],
            'east':[16-z1,16-y1,16-z0,16-y0],'up':[x0,z0,x1,z1],'down':[x0,16-z1,x1,16-z0]}[f]
def render(model, textures, tints, rot=(25,-35,0), size=256, scale=1.0, light=True):
    M=rot_matrix(*rot)
    quads=[]
    for el in model['elements']:
        R=None
        if 'rotation' in el:
            r=el['rotation']; o=r['origin']; a=r['angle']
            Rm=rot_matrix(*(a if r['axis']==ax else 0 for ax in 'xyz'))
            R=(Rm,o)
        for f,face in el['faces'].items():
            corners=faces_of(el)[f]
            uv=face.get('uv',default_uv(el,f))
            tex=textures[face['texture'].lstrip('#')]
            tint=tints.get(face.get('tintindex'),(255,255,255))
            # subdivide the face per texel
            u0,v0,u1,v1=uv
            nu=max(1,int(round(abs(u1-u0)))); nv=max(1,int(round(abs(v1-v0))))
            A,B,C,D=corners  # top-left, top-right, bottom-right, bottom-left (as seen)
            for i in range(nu):
                for j in range(nv):
                    def P(s,t):
                        top=[A[k]+(B[k]-A[k])*s for k in range(3)]; bot=[D[k]+(C[k]-D[k])*s for k in range(3)]
                        p=[top[k]+(bot[k]-top[k])*t for k in range(3)]
                        if R:
                            Rm,o=R; q=ap(Rm,[p[k]-o[k] for k in range(3)]); p=[q[k]+o[k] for k in range(3)]
                        return p
                    s0,s1,t0,t1=i/nu,(i+1)/nu,j/nv,(j+1)/nv
                    pts=[P(s0,t0),P(s1,t0),P(s1,t1),P(s0,t1)]
                    tu=u0+(u1-u0)*(i+0.5)/nu; tv=v0+(v1-v0)*(j+0.5)/nv
                    tw,th=tex.size
                    c=tex.getpixel((min(tw-1,int(tu*tw/16)),min(th-1,int(tv*th/16))))
                    if c[3]<10: continue
                    sh=SHADE[f] if light else 1
                    col=tuple(int(c[k]*tint[k]/255*sh) for k in range(3))+(255,)
                    proj=[ap(M,[p[0]-8,p[1]-8,p[2]-8]) for p in pts]
                    depth=sum(p[2] for p in proj)/4
                    quads.append((depth,[(size/2+p[0]*size/16*0.62*scale, size/2-p[1]*size/16*0.62*scale) for p in proj],col))
    img=Image.new('RGBA',(size,size),(0,0,0,0)); d=ImageDraw.Draw(img)
    for depth,poly,col in sorted(quads,key=lambda q:q[0]):
        d.polygon(poly,fill=col)
    return img
