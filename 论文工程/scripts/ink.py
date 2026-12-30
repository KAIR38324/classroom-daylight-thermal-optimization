"""Textual TikZ drawing primitives. All coordinates are in printed millimetres.
No raster type, imported vector asset, system drive path or external shell command.
"""
from pathlib import Path
from math import *
import csv,random,statistics
HERE=Path(__file__).resolve().parent.parent
OUT=HERE/'figures'; DATA=HERE/'data'
OUT.mkdir(exist_ok=True);DATA.mkdir(exist_ok=True)
def fmt(x):return f'{x:.3f}'.rstrip('0').rstrip('.') or '0'
def pt(p):return '('+fmt(p[0])+','+fmt(p[1])+')'
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def shift(p,x,y):return p[0]+x,p[1]+y
def interp(a,b,k):return a[0]*(1-k)+b[0]*k,a[1]*(1-k)+b[1]*k
def rgba(a,b,c):return a+'!'+str(round(c*100))+'!'+b
def arcpoints(o,r,t0,t1,n=40,ry=None):return [(o[0]+r*cos(radians(t0+(t1-t0)*i/n)),o[1]+(ry or r)*sin(radians(t0+(t1-t0)*i/n))) for i in range(n+1)]
def store_data(name,heads,rows):
    with (DATA/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(heads);w.writerows(rows)
class Fig:
    def __init__(self,tag,h,w=145.6):
        self.tag=tag;self.h=h;self.w=w
        self.src=[r'% Generated from scripts/ with Python. Editable vector paths, coordinates in mm.',
                  r'\begin{tikzpicture}[x=1mm,y=-1mm,line cap=round,line join=round,text=Ink]',
                  r'\path[use as bounding box] (0,0) rectangle '+pt((w,h))+';']
    def put(self,s): self.src.append(s)
    def save(self):
        self.put(r'\end{tikzpicture}%')
        (OUT/(self.tag+'.tex')).write_text('\n'.join(self.src)+'\n',encoding='utf-8')
    def line(self,points,c='Ink',lw=.55,op=''):
        self.put(r'\draw['+c+',line width='+fmt(lw)+'bp'+(','+op if op else '')+'] '+' -- '.join(pt(p) for p in points)+';')
    def seg(self,p,q,c='Ink',lw=.55,op=''):self.line([p,q],c,lw,op)
    def arrow(self,p,q,c='Ink',lw=.67,op='',size=1.7):
        ps=p if isinstance(p,list) else [p]
        self.line(ps+[q],c,lw,('-{Stealth[length='+fmt(size)+'mm,width='+fmt(size*.70)+'mm]}')+(','+op if op else ''))
    def poly(self,points,fill='white',c='none',lw=.45,op=''):
        self.put(r'\path[fill='+fill+',draw='+c+',line width='+fmt(lw)+'bp'+(','+op if op else '')+'] '+' -- '.join(pt(p) for p in points)+' -- cycle;')
    def box(self,x,y,w,h,fc='white',lc='none',lw=.4,op=''):
        self.poly([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],fc,lc,lw,op)
    def circ(self,p,r,fc='white',lc='none',lw=.45,op=''):
        self.put(r'\path[fill='+fc+',draw='+lc+',line width='+fmt(lw)+'bp'+(','+op if op else '')+'] '+pt(p)+' circle[radius='+fmt(r)+'mm];')
    def text(self,x,y,s,fs=8.4,anchor='center',c='Ink',bold=False,op=''):
        self.put(r'\node[font={\dfont{'+str(fs)+'}'+(r'\bfseries' if bold else '')+'},align=center,inner sep=0pt,outer sep=0pt,anchor='+anchor+',text='+c+(','+op if op else '')+'] at '+pt((x,y))+' {'+s+'};')
    def head(self,x,y,tag,title,w=69.8):
        self.box(x,y-1.87,3.96,3.96,'Ink')
        self.text(x+1.98,y-.04,tag,8.8,'center','white',True)
        self.text(x+5.7,y+.04,title,9.0,'west','Ink',True)
        self.seg((x,y+3.47),(x+w,y+3.47),'Hair',.38)
        self.seg((x,y+3.47),(x+3.96,y+3.47),'Ink',.84)
    def node(self,p,s,color='Sky',r=2.25,fs=8):
        self.circ(p,r,color,'white',.55)
        self.text(*p,s,fs,'center','white',True)
    def dot(self,p,r=.8,c='Ink'):
        self.circ(p,r,c)
    def hl(self,y,x1=.2,x2=145.25,c='Hair',lw=.35,op=''):self.seg((x1,y),(x2,y),c,lw,op)
    def vl(self,x,y1,y2,c='Hair',lw=.35,op=''):self.seg((x,y1),(x,y2),c,lw,op)
    def dim(self,p,q,s,off=0,fs=7.9,c='Muted'):
        x0,y0=p;x1,y1=q;dx=x1-x0;dy=y1-y0;d=hypot(dx,dy);ux=dx/d;uy=dy/d;vx=-uy;vy=ux
        a=x0+off*vx,y0+off*vy;b=x1+off*vx,y1+off*vy
        self.seg(a,b,c,.32)
        for (x,y),k in zip([a,b],[p,q]):
            v=copysign(1.1,off)
            self.seg(k,(x+v*vx,y+v*vy),'Hair',.26)
            self.seg((x-.7*ux+.65*vx,y-.7*uy+.65*vy),(x+.7*ux-.65*vx,y+.7*uy-.65*vy),c,.65)
        deg=-degrees(atan2(dy,dx))
        if deg>90:deg-=180
        if deg<-90:deg+=180
        self.text(*interp(a,b,.5),s,fs,'center',c,False,'fill=white,inner sep=.45mm,rotate='+fmt(deg))
    def label(self,p,elbow,x,s,anchor='west',fs=8.1,c='Muted',offset=-1.7):
        self.dot(p,.58,c);self.line([p,elbow,(x,elbow[1])],c,.42)
        self.text(x,elbow[1]+offset,s,fs,anchor,c)
    def legend(self,x,y,col,t,kind='bar',fs=8.0):
        if kind=='bar':self.box(x,y-1.22,4.4,2.44,col)
        if kind in ('line','dash'):
            self.seg((x,y),(x+6,y),col,.82,'densely dashed' if kind=='dash' else '')
            if kind=='line':self.circ((x+3,y),.8,col,'white',.27)
            else:self.box(x+2.16,y-.84,1.68,1.68,'white',col,.67)
        self.text(x+(6.2 if kind=='bar' else 8),y,t,fs,'west')
    def hatchrect(self,x,y,w,h,fc='Pale',c='Hair',step=2.1):
        self.box(x,y,w,h,fc)
        u=step
        while u<w+h:
            self.seg((x+max(0,u-h),y+min(u,h)),(x+min(w,u),y+max(0,u-w)),c,.25)
            u+=step
    def axis(self,x,y,w,h,xl,xh,yl,yh,xt,yt,fs=7.4):
        def X(t):return x+(t-xl)/(xh-xl)*w
        def Y(t):return y+h-(t-yl)/(yh-yl)*h
        for q in yt:
            yy=Y(q)
            self.hl(yy,x,x+w,'Pale' if q else 'Hair',.41)
            self.hl(yy,x-.92,x,'Muted',.45)
            self.text(x-1.9,yy,str(q),fs,'east','Muted')
        for q in xt:
            xx=X(q)
            self.vl(xx,y+h,y+h+.92,'Hair',.4)
            self.text(xx,y+h+3.4,str(q),fs,'center','Muted')
        self.line([(x,y),(x,y+h),(x+w,y+h)],'Ink',.58)
        return X,Y
