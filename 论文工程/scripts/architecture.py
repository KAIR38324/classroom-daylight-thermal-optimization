"""Geometry plates for the thesis. Diagram coordinates in mm, building units in m.
All examples are analytic constructions, not measurements or simulation outputs.
"""
from ink import *

W=8.70
D=7.60
H=3.60
xs=[3.20+.94*k+.20 for k in range(5)]
ys=[.71+.60*j+.66*(j//2) for j in range(8)]
assert abs(D-ys[-1]-.71)<1e-6
assert abs(W-xs[-1]-.2-1.34)<1e-6
sites=[(2,0,'A','Sun'),(2,7,'B','Sky'),(4,0,'C','Sea')]
store_data('seat_layout',['row_from_board','seat_from_window','x_m','y_m','mark'],
 [(i+1,j+1,round(x,2),round(y,2),next((b for a,k,b,c in sites if a==i and k==j),'')) for i,x in enumerate(xs) for j,y in enumerate(ys)])

def axon():
 f=Fig('room',87.5)
 a=radians(32);b=radians(34);k=8.10
 def p(x,y,z=0):return 7.3+k*(x*cos(a)+y*sin(a)),57.4+k*(x*sin(a)*sin(b)-y*cos(a)*sin(b)-z*cos(b))
 def poly(arr,fc,lc='Muted',lw=.38,op=''):
    f.poly([p(*v) for v in arr],fc,lc,lw,op)
 def line(arr,c='Muted',lw=.38,op=''):f.line([p(*v) for v in arr],c,lw,op)
 def flat(x,y,z,w,d,fc,lc='Muted',lw=.38):poly([(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z)],fc,lc,lw)
 def face(y,x1,x2,z1,z2,fc,lc='Muted',lw=.38):poly([(x1,y,z1),(x2,y,z1),(x2,y,z2),(x1,y,z2)],fc,lc,lw)
 def side(x,y1,y2,z1,z2,fc,lc='Muted',lw=.38):poly([(x,y1,z1),(x,y2,z1),(x,y2,z2),(x,y1,z2)],fc,lc,lw)
 # Cut slab and upper gallery
 flat(0,0,0,W,D+2.4,'white','Ink',.65)
 face(0,0,W,-.18,0,'Hair','Ink',.42)
 side(W,0,D+2.4,-.18,0,'Pale','Ink',.42)
 flat(0,D,0,W,2.4,'Pale','Muted',.36)
 for x in [0,1.45,2.90,4.35,5.80,7.25,8.70]:
    line([(x,D+2.4,0),(x,D+2.4,1.15)],'Muted')
 for z in (.22,1.09,1.15):line([(0,D+2.4,z),(W,D+2.4,z)],'Muted',.56)
 # White wall and corridor glazing. The openings here are schematic.
 face(D,0,W,0,H,'Fog','Ink',.68)
 flat(0,D,H,W,.15,'Muted')
 side(W,D,D+.15,0,H,'Hair','Muted')
 for x in (.30,7.5):
    face(D,x,x+.90,0,2.23,'Pale','Ink')
    face(D,x+.12,x+.78,1.25,2.01,'white','Muted')
    line([(x+.70,D,1.07),(x+.81,D,1.07)],'Ink',.75)
 for x in [1.78,3.60,5.42]:
    face(D,x,x+1.50,1.28,2.86,'SkyLite','Sky',.40)
    face(D,x+.055,x+1.445,1.335,2.805,'white','Hair',.31)
    line([(x+.75,D,1.28),(x+.75,D,2.86)],'Sky',.46)
    line([(x,D,2.46),(x+1.5,D,2.46)],'Sky',.35)
    poly([(x,D,1.28),(x+1.50,D,1.28),(x+1.43,D,1.36),(x+.07,D,1.36)],'Pale','none')
 # Teaching wall, tray, lectern
 side(0,0,D,0,H,'Pale','Ink',.69)
 flat(-.14,0,H,.14,D,'Ink','Ink')
 side(.03,1.70,5.90,.96,2.35,'Ink','Ink')
 side(.05,1.78,5.82,1.03,2.27,'Muted','Muted')
 for z,dy in [(1.99,.93),(1.81,1.20),(1.63,.74)]:
    line([(.07,2.15,z),(.07,2.15+dy,z)],'Hair',.36)
 flat(0,1.7,.94,.16,4.2,'Ink')
 side(1.48,3.15,4.45,0,.95,'Hair')
 face(3.15,.90,1.48,0,.95,'Pale')
 flat(.81,3.11,.97,.76,1.38,'white','Ink')
 # Bands of incident light are schematic, not illuminance fields
 for x,w in [(.725,1.45),(3.625,1.45),(6.525,1.45)]:
    flat(x,0,.003,w,2.14,'SunLite','none')
 for x in xs:
    for y in ys[::-1]:
        flat(x-.14,y-.24,.005,.65,.50,'Pale','none')
        for u in (-.14,.14):
            line([(x+u,y-.22,0),(x+u,y-.22,.72)],'Muted',.31)
        line([(x+.15,y+.22,0),(x+.15,y+.22,.72)],'Hair',.29)
        side(x+.20,y-.29,y+.29,.57,.725,'Pale','Muted',.30)
        flat(x-.2,y-.30,.75,.40,.60,'white','Muted',.44)
        flat(x+.25,y-.18,.44,.31,.36,'Fog','Muted',.28)
        side(x+.56,y-.18,y+.18,.25,.67,'Pale','Muted',.32)
 # South wall above sill cut away. Edge lines retain the openings.
 face(0,0,W,0,.90,'white','Ink',.67)
 flat(0,-.15,.90,W,.15,'Pale','Ink',.42)
 for x in [0,W]:
    line([(x,0,.90),(x,0,H)],'Muted',.42,'densely dashed')
 line([(0,0,H),(W,0,H),(W,D,H)],'Hair',.52,'dashed')
 for x in [.725,3.625,6.525]:
    line([(x,0,.90),(x,0,3.0),(x+1.45,0,3.0),(x+1.45,0,.90)],'Sun',.43,'densely dashed')
    for v in [x+.725]:
        line([(v,0,1.25),(v-.24,-.75,2.04)],'Sun',.49)
        f.arrow(p(v-.24,-.75,2.04),p(v+.04,.37,1.07),'Sun',.72,size=1.45)
 u,v,w=[p(xs[i],ys[j],.90) for i,j,_,_ in sites]
 f.line([v,u,w],'Ink',.85,'dash pattern=on 1.1mm off 0.9mm')
 for q,(_,_,tag,col) in zip((u,v,w),sites):f.node(q,tag,col,2.42,8.3)
 # Axonometric dimensions and restrained callouts
 f.dim(p(0,0,-.18),p(W,0,-.18),r'开间方向  \(W\)',4.85)
 f.dim(p(W,0,-.18),p(W,D,-.18),r'进深方向  \(D\)',4.85)
 f.label(p(.04,3.88,1.96),(13.8,20.7),2.0,'书写板',fs=8.2)
 f.label(p(4.17,D,2.70),(70.2,7.2),77.2,'走廊侧窗',fs=8.2)
 f.label(p(1.53,0,1.82),(10.6,74.3),.65,'主采光侧',fs=8.2)
 # Right hand key
 f.vl(113.5,3,83,'Hair',.5)
 f.text(117,5,'座位与参照面',9,'west','Ink',True)
 for i,(ab,col,t,r) in enumerate([('AB','Sky','同一排','距窗不同'),('AC','Sea','同一列','距板不同')]):
    y=16+23*i
    f.seg((117,y),(126.6,y),'Muted',.52)
    f.node((119.6,y),ab[0],'Sun',2.25,7.7); f.node((126.6,y),ab[1],col,2.25,7.7)
    f.text(131,y,t,8.35,'west','Ink',True)
    f.text(117,y+7.1,r,8.25,'west','Muted')
 f.hl(53,117,144.5)
 f.text(117,59,'面向书写板',8.2,'west')
 f.text(117,64.2,'左侧为南窗',8.2,'west')
 o=(129.3,78.5)
 f.arrow(o,shift(o,7.1,-6.3),'Ink',.7,size=2)
 f.text(139,70.8,'N',8.5,'west','Ink',True)
 f.arrow(o,shift(o,-8.5,-3.7),'Muted',.53,size=1.65)
 f.text(117.1,73.9,'西',7.7,'west','Muted')
 f.save()

if __name__=='__main__':
    axon()
