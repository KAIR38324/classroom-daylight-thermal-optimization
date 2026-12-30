"""Generate the three coordinated classroom drawings, without a raster intermediary.

    cd 论文工程
    python -B scripts/cadplates.py

The paper canvas is in millimetres, y down. Every drawing records its own origin.
DXF is 1:1 in model millimetres, y up. A 1:100 plot of the entire model, without
"fit to page", recovers the same physical size as the SVG and the TikZ figure.
An A4 paper-space layout uses a locked 1:100 viewport. Plot the layout at
its native 1:1 paper size. DXF text styles refer to Arial and Microsoft YaHei.
No DXF command line scripts, external references, imported geometry or photos.
"""
from __future__ import annotations
import sys
sys.dont_write_bytecode = True
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from math import sin, cos, radians, dist
from html import escape
from collections import defaultdict
import re
import xml.etree.ElementTree as ET
import ezdxf
from ezdxf import units
from ezdxf.enums import TextEntityAlignment
from ink import Fig, fmt, pt

PROJECT = Path(__file__).resolve().parent.parent
DEST = PROJECT / '图纸'
WIDTH = 145.6
S = 100
BP = 25.4/72
# Nominal geometry in mm, relative to the SW corner of the clear room.
W, D, H, T, COR = 8700, 7600, 3600, 200, 2400
SOUTH = (725,3625,6525)
NORTH = (1780,3600,5420)
DOORS = (300,7500)
SW, SS, SH, SM = 1450,900,3000,2530
NW, NS, NH, NM = 1500,1280,2860,2460
DW, DH = 900,2230
SHADE, CUT = 600,4350
X = tuple(3400+940*i for i in range(5))
Y = tuple(710+600*j+660*(j//2) for j in range(8))
REF = {(2,0):'A', (2,7):'B', (4,0):'C'}
# Graphic thicknesses of frames, floor cuts and rails are schematic.
assert X[0]-200==3200 and W-X[-1]-200==1340
assert Y[0]-300==410 and D-Y[-1]-300==410
assert CUT==SOUTH[1]+SW/2==NORTH[1]+NW/2 and abs(CUT-X[1])<200
assert NORTH[0]==W-NORTH[-1]-NW and SOUTH[0]==W-SOUTH[-1]-SW

# Colour used only for a small number of reference marks. Physical pen sizes in mm.
PAL={'K':'15191C','G':'3F484E','T':'68747A','L':'929CA1',
     'B':'164F70','P':'EDF2F4','F':'D6DEE1','W':'FFFFFF'}
LAYERS={
    'A-CUT':       ('剖切轮廓','K',.50),
    'A-HATCH':     ('断面填充','G',.12),
    'A-PROFILE':   ('可见轮廓','K',.30),
    'A-GLAZ':      ('门窗及横竖梃','K',.18),
    'A-SWING':     ('门扇开启线','G',.15),
    'A-RAIL':      ('栏杆','G',.20),
    'A-FURN':      ('桌椅及黑板','G',.16),
    'A-OVERHEAD':  ('上部投影','G',.16),
    'A-GRID':      ('轴线与轴号','G',.15),
    'A-SECTION':   ('剖切索引','K',.55),
    'A-ANNO-DIM':  ('线性尺寸','K',.13),
    'A-ANNO-ELEV': ('标高','K',.15),
    'A-ANNO-TEXT': ('文字与引线','K',.16),
    'A-ANNO-KEY':  ('位置索引','B',.20),
    'A-ANNO-REF':  ('图例与比例','K',.16),
}
DASH = {'dash': (1.65,.85), 'axis':(4.8,1,.7,1), 'fine':(1,.65)}
@dataclass
class Item:
    kind:str
    layer:str
    attrs:tuple
    title:str=''
    dim:int=0
    block:tuple=()
@dataclass
class Dim:
    p:tuple
    q:tuple
    base:tuple
    angle:int
    value:str

def color(k):
    return 'CAD'+k if k else 'none'
def sc(k):
    return '#'+PAL[k] if k else 'none'
def dxf_rgb(k):
    return int(PAL[k],16)
def point_arc(cx,cy,r,a,b,n=30):
    return [(cx+r*cos(radians(a+(b-a)*i/n)),cy-r*sin(radians(a+(b-a)*i/n))) for i in range(n+1)]
def num(v):
    return str(int(round(v)))

class Plate:
    def __init__(self, tag, heading, height, ox, oy):
        self.tag=tag; self.heading=heading; self.h=height;self.ox=ox; self.oy=oy
        self.items=[];self.layer='A-PROFILE';self.title='';self.block=()
        self.dim=0;self.dims={};self.cut_areas=[]
    def px(self,x):
        return self.ox+x/S
    def py(self,y):
        return self.oy-y/S
    def at(self,x,y):
        return (self.px(x),self.py(y))
    def model(self,p):
        return (round((p[0]-self.ox)*S,5),round((self.oy-p[1])*S,5))
    @contextmanager
    def group(self,name,title='',block=()):
        old=self.layer,self.title,self.block
        self.layer=name; self.title=title; self.block=block
        try:
            yield self
        finally:
            self.layer,self.title,self.block=old
    def put(self,kind,*attrs):
        self.items.append(Item(kind,self.layer,attrs,self.title,self.dim,self.block))
    def path(self,pts,c=None,w=None,dash='',closed=False,fill=''):
        _,dk,dw=LAYERS[self.layer]
        pts=tuple(pts)
        assert len(pts)>1 and all(-.01<=x<=WIDTH+.01 and -.01<=y<=self.h+.01 for x,y in pts), (self.tag,self.layer,self.title,pts)
        self.put('path',pts,c if c is not None else dk,w or dw,dash,closed,fill)
    def line(self,x1,y1,x2,y2,c=None,w=None,dash=''):
        if dist((x1,y1),(x2,y2))>1e-6:
            self.path([(x1,y1),(x2,y2)],c,w,dash)
    def rect(self,l,t,r,b,c=None,w=None,fill='',dash=''):
        self.path([(l,t),(r,t),(r,b),(l,b)],c,w,dash,True,fill)
    def circle(self,x,y,r,c='K',w=.18,fill=''):
        self.put('circle',x,y,r,c,w,fill)
    def arc(self,x,y,r,a,b,c='G',w=.14):
        self.put('arc',x,y,r,a,b,c,w)
    def label(self,x,y,s,fs=7.4,anchor='center',c='K',bold=False,rot=0):
        self.put('text',x,y,str(s),fs,anchor,c,bold,rot)
    def hatch(self,l,t,r,b,step=1.12):
        # Draft the hatch separately from its enclosing heavy contour. No bitmap fills.
        with self.group('A-HATCH',self.title):
            # A mild section tone survives reduction, with a true hatch above it.
            self.rect(l,t,r,b,'',.09,fill='F')
            start=(l+t)//step+1
            for i in range(int(start),int((r+b)/step)+1):
                v=i*step
                a=(max(l,v-b),min(b,v-l))
                z=(min(r,v-t),max(t,v-r))
                if dist(a,z)>.18:
                    self.path([a,z],'G',.133)
    def cut(self,l,t,r,b,lw=.53):
        with self.group('A-CUT',self.title):
            self.hatch(l,t,r,b)
            self.rect(l,t,r,b,'K',lw)
            self.cut_areas.append(((l,t),(r,t),(r,b),(l,b)))
    def cut_outline(self,boxes,corners,lw=.53):
        # Adjoining cut parts are hatched continuously with no false seam.
        with self.group('A-CUT',self.title):
            for box in boxes:self.hatch(*box)
            self.path(corners,'K',lw,closed=True)
            self.cut_areas.append(tuple(corners))
    def dimseg(self,p,q,base,angle,txt=None,fs=7.15,dy=1.90):
        val=int(round(abs(p[angle//90]-q[angle//90])*S))
        outside=txt if txt in ('<','>') else ''
        if txt is None or outside:txt=num(val)
        assert val>0
        self.dim=len(self.dims)+1
        self.dims[self.dim]=Dim(p,q,base,angle,str(txt))
        with self.group('A-ANNO-DIM',str(txt)):
            if angle==0:
                y=base[1];x1,x2=p[0],q[0]
                self.line(x1,y,x2,y,'K',.13)
                for x,ref in (p,q):
                    k=1 if y>=ref else -1
                    self.line(x,ref+.55*k,x,y+1.0*k,'G',.105)
                    self.line(x-.76,y+.76,x+.76,y-.76,'K',.27)
                pos=(x1+x2)/2
                if outside:
                    s=-1 if outside=='<' else 1
                    at=min(x1,x2) if s==-1 else max(x1,x2)
                    self.line(at,y,at+s*7.22,y,'K',.13)
                    pos=at+s*4.10
                self.label(pos,y-dy,txt,fs)
            else:
                x=base[0]; y1,y2=p[1],q[1]
                self.line(x,y1,x,y2,'K',.13)
                for ref,y in (p,q):
                    k=1 if x>=ref else -1
                    self.line(ref+.55*k,y,x+1.0*k,y,'G',.105)
                    self.line(x-.76,y+.76,x+.76,y-.76,'K',.27)
                pos=(y1+y2)/2
                if outside:
                    s=-1 if outside=='<' else 1
                    at=min(y1,y2) if s==-1 else max(y1,y2)
                    self.line(x,at,x,at+s*6.10,'K',.13)
                    pos=at+s*3.05
                self.label(x-dy,pos,txt,fs,rot=90)
        self.dim=0
    def hd(self,xs,at,ref,labels=None,fs=7.15,dy=1.90):
        refs=[ref]*len(xs) if isinstance(ref,(int,float)) else ref
        for j,(a,b) in enumerate(zip(xs,xs[1:])):
            self.dimseg((a,refs[j]),(b,refs[j+1]),(a,at),0,labels[j] if labels else None,fs,dy)
    def vd(self,ys,at,ref,labels=None,fs=7.15,dy=1.90):
        refs=[ref]*len(ys) if isinstance(ref,(int,float)) else ref
        for j,(a,b) in enumerate(zip(ys,ys[1:])):
            self.dimseg((refs[j],a),(refs[j+1],b),(at,a),90,labels[j] if labels else None,fs,dy)
    def bubble(self,x,y,name):
        with self.group('A-GRID','轴号 '+name):
            self.circle(x,y,3.05,'K',.21)
            self.label(x,y,name,8.6)
    def gridx(self,x,start,end,name):
        with self.group('A-GRID','定位轴 '+name):
            self.line(x,start,x,end-3.05,'G',.135,'axis')
            self.bubble(x,end,name)
    def gridy(self,y,start,end,name):
        with self.group('A-GRID','定位轴 '+name):
            self.line(start,y,end+3.05,y,'G',.135,'axis')
            self.bubble(end,y,name)
    def level(self,x,y,name,direction=1,ref=None):
        with self.group('A-ANNO-ELEV',name):
            k=direction
            if ref is not None:
                self.line(ref,y,x,y,'G',.105)
            self.path([(x-1.8,y-1.8),(x,y),(x+1.8,y-1.8)],'K',.16)
            self.line(x-k*1.8,y-1.8,x+k*11.0,y-1.8,'K',.16)
            self.label(x+k*10.8,y-3.35,name,7.2,'east' if k==1 else 'west')
    def scale(self,x,y,n=3):
        with self.group('A-ANNO-REF','图示比例尺'):
            self.label(x-3.1,y-.18,'1:100',7.7,'east','K')
            for i in range(n):
                self.rect(x+10*i,y-.6,x+10*(i+1),y+.6,'K',.16,'K' if i%2==0 else '')
            for i in range(n+1):
                self.line(x+10*i,y-.90,x+10*i,y+.95,'K',.16)
                self.label(x+10*i,y-2.52,str(i),6.9)
            self.label(x+10*n+2.05,y-2.48,'m',6.95,'west')
    def emit(self):
        DEST.mkdir(parents=True, exist_ok=True)
        self.tikz();self.svg();self.dxf()
    def tikz(self):
        f=Fig(self.tag,self.h)
        f.src[0]='% Editable drawing in paper millimetres. Source: scripts/cadplates.py.'
        f.src[1]=f.src[1].replace('line cap=round,line join=round','line cap=butt,line join=miter')
        for k,v in PAL.items():
            f.put(r'\definecolor{CAD'+k+'}{HTML}{'+v+'}')
        old=''
        for mark in self.items:
            a=mark.attrs
            if mark.layer!=old:
                f.put('% '+mark.layer+' | '+LAYERS[mark.layer][0])
                old=mark.layer
            if mark.kind=='path':
                ps,c,w,d,closed,fill=a
                opts=''
                if d:opts='dash pattern='+' '.join(('on ' if i%2==0 else 'off ')+fmt(v)+'mm' for i,v in enumerate(DASH[d]))
                if closed:f.poly(ps,color(fill),color(c),w/BP,opts)
                else:f.line(ps,color(c),w/BP,opts)
            elif mark.kind=='circle':
                x,y,r,c,w,fill=a
                f.circ((x,y),r,color(fill),color(c),w/BP)
            elif mark.kind=='arc':
                x,y,r,i,j,c,w=a
                base=point_arc(x,y,r,i,j,1)[0]
                # The TikZ canvas has a negative y basis. The angles below are
                # therefore inverted in coordinate space.
                f.put(r'\draw['+color(c)+',line width='+fmt(w)+'mm] '+pt(base)+
                      ' arc[start angle='+fmt(-i)+',end angle='+fmt(-j)+',radius='+fmt(r)+'];')
            else:
                x,y,s,fs,anchor,c,bold,rot=a
                f.text(x,y,s,fs,anchor,color(c),bold,('rotate='+str(rot)) if rot else '')
        f.save()
    def svg(self):
        header=('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" width="{WIDTH}mm" height="{self.h}mm" viewBox="0 0 {WIDTH} {self.h}" '
            'fill="none" stroke-linecap="butt" stroke-linejoin="miter" '
            'font-family="Arial, &apos;Microsoft YaHei&apos;, &apos;Noto Sans CJK SC&apos;, sans-serif" xml:lang="zh-CN">\n'
            f'<title>{escape(self.heading)}</title>\n'
            f'<desc>原点纸面坐标 ({self.ox}, {self.oy}) mm，向右为正横轴，向上为正纵轴。图纸比例 1:100，尺寸单位为毫米，标高单位为米。</desc>')
        blocks=defaultdict(list)
        for m in self.items:
            blocks[m.layer].append(m)
        tags=[header]
        for layer in ('A-HATCH','A-CUT','A-PROFILE','A-GLAZ','A-SWING','A-RAIL','A-FURN','A-OVERHEAD','A-GRID','A-SECTION','A-ANNO-DIM','A-ANNO-ELEV','A-ANNO-TEXT','A-ANNO-KEY','A-ANNO-REF'):
            if not blocks.get(layer):continue
            tags.append(f'<g id="{layer}" inkscape:groupmode="layer" inkscape:label="{layer} {LAYERS[layer][0]}">')
            prev=None
            for m in blocks[layer]:
                a=m.attrs
                if (m.title,m.dim,m.block)!=prev:
                    if prev is not None:tags.append('</g>')
                    loc=''
                    if m.block:
                        name,(u,v)=m.block
                        loc=f' data-cad-block="{name}" data-pin-mm="{fmt(u)},{fmt(v)}"'
                    tags.append(f'<g inkscape:label="{escape(m.title or layer)}"{loc}>')
                    prev=(m.title,m.dim,m.block)
                if m.kind=='path':
                    ps,c,w,d,closed,fill=a
                    p=' '.join(f'{fmt(x)},{fmt(y)}' for x,y in ps)
                    tag='polygon' if closed else 'polyline'
                    ds=' stroke-dasharray="'+' '.join(fmt(v) for v in DASH[d])+'"' if d else ''
                    tags.append(f'<{tag} points="{p}" stroke="{sc(c)}" stroke-width="{fmt(w)}" fill="{sc(fill)}"{ds}/>')
                elif m.kind=='circle':
                    x,y,r,c,w,fill=a
                    tags.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r)}" stroke="{sc(c)}" stroke-width="{fmt(w)}" fill="{sc(fill)}"/>')
                elif m.kind=='arc':
                    x,y,r,i,j,c,w=a
                    v,q=point_arc(x,y,r,i,j,1)
                    tags.append(f'<path d="M {fmt(v[0])},{fmt(v[1])} A {fmt(r)},{fmt(r)} 0 0 0 {fmt(q[0])},{fmt(q[1])}" stroke="{sc(c)}" stroke-width="{fmt(w)}"/>')
                else:
                    x,y,s,fs,anchor,c,bold,rot=a
                    sa={'center':'middle','west':'start','east':'end'}[anchor]
                    tr=f'translate({fmt(x)} {fmt(y)})'+(f' rotate({-rot})' if rot else '')
                    fw='700' if bold else '400'
                    # A visible-cap centred baseline remains portable in editors
                    # that do not implement SVG dominant-baseline.
                    dy=fs*BP*(.325 if re.search('[一-龥]',s) else .355)
                    face=('&apos;Microsoft YaHei&apos;, &apos;Noto Sans CJK SC&apos;, sans-serif' if re.search('[一-龥]',s)
                          else 'Arial, Helvetica, sans-serif')
                    tags.append(f'<text transform="{tr}" x="0" y="{fmt(dy)}" font-family="{face}" font-size="{fmt(fs*BP)}" font-weight="{fw}" fill="{sc(c)}" text-anchor="{sa}">{escape(s)}</text>')
            tags.append('</g></g>')
        tags.append('</svg>')
        path=DEST/(self.tag+'.svg')
        path.write_text('\n'.join(tags)+'\n',encoding='utf-8')
        tree=ET.parse(path); assert len(tree.findall('.//{*}text'))==sum(m.kind=='text' for m in self.items)

    def dxf(self):
        """Native dimensions, hatches, arcs and selectable text in model space.

        Generated dimension blocks carry the same offsets as SVG and TeX.
        Standard DXF definition points retain their unrounded model coordinates.
        """
        from ezdxf.lldxf.const import VALID_DXF_LINEWEIGHTS, VSF_LOCK_ZOOM
        def lw(mm):
            return min(VALID_DXF_LINEWEIGHTS,key=lambda n:abs(n-100*mm))
        doc=ezdxf.new('R2010',setup=True)
        doc.units=units.MM
        ms=doc.modelspace()
        for n,v in (('$MEASUREMENT',1),('$LUNITS',2),('$LUPREC',0),
                    ('$INSUNITS',4),('$LTSCALE',1.0),('$LASTSAVEDBY','')):
            doc.header[n]=v
        for name,(cn,c,w) in LAYERS.items():
            lay=doc.layers.add(name,color=7,lineweight=lw(w))
            if c!='K': lay.dxf.true_color=dxf_rgb(c)
            lay.description=cn
        for key,patt in DASH.items():
            dlist=[(1 if i%2==0 else -1)*z*S for i,z in enumerate(patt)]
            doc.linetypes.add('ARCH_'+key.upper(),pattern=[sum(patt)*S]+dlist,
                              description='Architectural 1:100 '+key)
        for style,font in [('ARCH_LATIN','arial.ttf'),('ARCH_BOLD','arialbd.ttf'),
                           ('ARCH_CN','msyh.ttc'),('ARCH_CN_BOLD','msyhbd.ttc')]:
            doc.styles.add(style,font=font)
        doc.dimstyles.new('ARCH_100',dxfattribs={
            'dimtxt':179,'dimasz':105,'dimtxsty':'ARCH_LATIN','dimtsz':76,
            'dimgap':65,'dimexo':55,'dimexe':100,'dimtad':1,'dimdec':0,
            'dimscale':1.0,'dimlfac':1.0,'dimlunit':2,'dimzin':8,
            'dimlwd':13,'dimlwe':9,'dimtix':1,'dimtofl':1})
        # ANSI31 single diagonal line at 45 degrees. Pitch = 1.12/sqrt(2) mm.
        for corners in self.cut_areas:
            ent=ms.add_hatch(dxfattribs=dict(layer='A-HATCH',lineweight=13))
            ent.set_pattern_fill('ANSI31',scale=1.12*S/2**.5/3.175)
            ent.paths.add_polyline_path([self.model(p) for p in corners],is_closed=True)
            ent.dxf.true_color=dxf_rgb('G')
            ent.bgcolor=tuple(bytes.fromhex(PAL['F']))
        def attr(m,c,w,d=''):
            a={'layer':m.layer,'lineweight':lw(w)}
            if c=='K':
                a['color']=7          # AutoCAD's foreground on both light and dark.
            elif c:
                a['true_color']=dxf_rgb(c)
            if d:a['linetype']='ARCH_'+d.upper()
            return a
        def put(target,m,origin=(0,0)):
            def local(p):
                sx,sy=self.model(p)
                return round(sx-origin[0],5),round(sy-origin[1],5)
            if m.layer=='A-HATCH':return
            a=m.attrs
            if m.kind=='path':
                pts,c,w,d,closed,fill=a
                coords=[local(p) for p in pts]
                if fill:
                    hatch=target.add_hatch(color=7,dxfattribs=attr(m,fill,.09))
                    hatch.paths.add_polyline_path(coords,is_closed=True)
                if not c:return
                if len(coords)==2:
                    target.add_line(*coords,dxfattribs=attr(m,c,w,d))
                else:
                    target.add_lwpolyline(coords,close=closed,dxfattribs=attr(m,c,w,d))
            elif m.kind=='circle':
                x,y,r,c,w,fill=a
                if fill:
                    hatch=target.add_hatch(color=7,dxfattribs=attr(m,fill,.09))
                    hatch.paths.add_edge_path().add_arc(local((x,y)),r*S,0,360)
                if c:target.add_circle(local((x,y)),r*S,dxfattribs=attr(m,c,w))
            elif m.kind=='arc':
                x,y,r,i,j,c,w=a
                target.add_arc(local((x,y)),r*S,i,j,dxfattribs=attr(m,c,w))
            elif m.kind=='text':
                x,y,s,fs,anchor,c,bold,rot=a
                cn=bool(re.search('[一-龥]',s))
                style=(('ARCH_CN_BOLD' if bold else 'ARCH_CN') if cn
                       else ('ARCH_BOLD' if bold else 'ARCH_LATIN'))
                align={'center':TextEntityAlignment.MIDDLE_CENTER,
                       'west':TextEntityAlignment.MIDDLE_LEFT,
                       'east':TextEntityAlignment.MIDDLE_RIGHT}[anchor]
                ht=fs*BP*S*(.748 if cn else .716)
                t=target.add_text(s,height=round(ht,4),rotation=rot,
                                  dxfattribs=dict(**attr(m,c,.15),style=style))
                t.set_placement(local((x,y)),align=align)
        dims=defaultdict(list)
        refs=defaultdict(list)
        for m in self.items:
            if m.dim:dims[m.dim].append(m)
            elif m.block:refs[m.block].append(m)
            else:put(ms,m)
        # Window and desk prototypes are genuine CAD blocks, inserted at
        # the same design coordinates stored in each SVG component group.
        for (name,origin),marks in refs.items():
            if name not in doc.blocks:
                b=doc.blocks.new(name)
                b.units=units.MM
                for mark in marks:put(b,mark,origin)
            ms.add_blockref(name,origin,dxfattribs={'layer':marks[0].layer})
        for n,d in self.dims.items():
            v=d.value
            override='<>' if v.isdigit() else v
            txt=next(m for m in dims[n] if m.kind=='text')
            xy=self.model(txt.attrs[0:2])
            dim=ms.add_linear_dim(base=self.model(d.base),p1=self.model(d.p),
                p2=self.model(d.q),angle=d.angle,text=override,dimstyle='ARCH_100',
                dxfattribs={'layer':'A-ANNO-DIM'})
            dim.render()
            entity=dim.dimension
            if override=='<>':
                assert abs(entity.get_measurement()-int(v))<1.e-3,(v,entity.get_measurement())
            else:
                count,pitch=map(int,v.split('×'))
                assert abs(entity.get_measurement()-count*pitch)<1.e-3
            entity.dxf.text_midpoint=xy
            b=doc.blocks.get(entity.dxf.geometry)
            b.delete_all_entities()
            for mark in dims[n]:put(b,mark)
        ms.dxf.extmin=(*self.model((0,self.h)),0)
        ms.dxf.extmax=(*self.model((WIDTH,0)),0)
        doc.set_modelspace_vport(height=max(self.h,WIDTH/1.42)*S*1.07,
                                 center=self.model((WIDTH/2,self.h/2)))
        # Plot the A4 layout 1:1. Its nonprinting viewport fixes the drawing at
        # 1:100 without enlarging paper lineweights or rescaling model dashes.
        doc.header['$PSLTSCALE']=0
        doc.layers.add('VIEWPORTS',color=8,plot=False)
        doc.layouts.rename('Layout1','A4_1-100')
        paper=doc.layouts.get('A4_1-100')
        paper.page_setup(size=(210,297),margins=(5,5,5,5),units='mm',
                         scale=(1,1),name='ISO_A4')
        paper.set_plot_type(5)
        paper.print_lineweights(True)
        paper.scale_lineweights(False)
        paper.plot_viewport_borders(False)
        paper.use_plot_styles(False)
        view=paper.add_viewport(center=(100,143.5),size=(WIDTH,self.h),
               view_center_point=self.model((WIDTH/2,self.h/2)),
               view_height=self.h*S,dxfattribs={'layer':'VIEWPORTS'})
        view.dxf.flags|=VSF_LOCK_ZOOM
        path=DEST/(self.tag+'.dxf')
        doc.saveas(path)
        actual=ezdxf.readfile(path)
        audit=actual.audit()
        assert not audit.errors,[(e.code,e.message) for e in audit.errors]
        assert not audit.fixes,[(e.code,e.message) for e in audit.fixes]
        assert actual.units==units.MM
        vp=[v for v in actual.layouts.get('A4_1-100').viewports() if v.dxf.id>1]
        assert len(vp)==1 and vp[0].dxf.flags & VSF_LOCK_ZOOM
        assert abs(vp[0].dxf.view_height/vp[0].dxf.height-S)<1.e-6
        ents=actual.modelspace()
        assert len(ents.query('DIMENSION'))==len(self.dims)
        assert len(ents.query('INSERT'))==len(refs)
        for b in ents.query('INSERT'):
            assert (b.dxf.name,tuple(b.dxf.insert)[:2]) in refs
            assert list(b.virtual_entities())
        assert len(ents.query('ARC'))==sum(i.kind=='arc' for i in self.items)
        assert all(any(x.dxftype()=='TEXT' for x in e.virtual_entities())
                   for e in ents.query('DIMENSION'))
        print('%s  %.1f x %.1f mm  %d model entities  %d dimensions  %d cut regions'
              %(self.tag,WIDTH,self.h,len(ents),len(self.dims),len(self.cut_areas)))


def keymark(p,x,y,letter,r=1.49):
    with p.group('A-ANNO-KEY',letter+' 点'):
        p.circle(x,y,r,'B',.21)
        p.label(x,y,letter,6.7 if r<1.6 else 7.1,c='B',bold=True)

def north_arrow(p,x,y):
    with p.group('A-ANNO-REF','指北针'):
        p.label(x,y-9.58,'北',8.5,bold=True)
        p.circle(x,y,5.74,'K',.19)
        p.path([(x,y-6.0),(x-1.82,y+5.45),(x,y+3.32)],
               'K',.21,closed=True,fill='K')
        p.path([(x,y-6.0),(x+1.82,y+5.45),(x,y+3.32)],
               'K',.21,closed=True)

def schedule(p):
    # Keep point labels distinct from black, larger axis bubbles.
    for y,head,rows in (
        (33.4,('编号','洞口宽×高'),(
            ('C1',f'{SW}×{SH-SS}'),('C2',f'{NW}×{NH-NS}'),('M1',f'{DW}×{DH}'))),
        (72.7,('点位','排、列'),
            tuple((tag,f'{i+1}排{j+1}列') for (i,j),tag in REF.items()))):
        with p.group('A-ANNO-REF',head[0]):
            p.line(123.65,y-3.65,144.61,y-3.65,'K',.26)
            p.label(126.85,y,head[0],7.15,bold=True)
            p.label(137.16,y,head[1],7.15,bold=True)
            p.line(123.65,y+3.5,144.61,y+3.5,'K',.14)
            for i,(k,v) in enumerate(rows):
                ty=y+7.05*(i+1)
                if i:
                    p.line(123.65,ty-3.53,144.61,ty-3.53,'L',.095)
                if len(k)==1:keymark(p,126.85,ty,k,1.79)
                else:p.label(126.85,ty,k,7.3)
                p.label(137.16,ty,v,7.12 if len(k)>1 else 7.45)
            p.line(123.65,y+24.7,144.61,y+24.7,'K',.21)

def plan_window(p,a,b,y,tag):
    with p.group('A-GLAZ',tag+' 洞口及中梃',('PLAN_'+tag,p.model((a,y)))):
        mid=(a+b)/2
        p.line(a,y-1,b,y-1,'G',.15)
        p.line(a,y+1,b,y+1,'G',.15)
        for x1,x2 in ((a+.55,mid-.29),(mid+.29,b-.55)):
            p.line(x1,y-.32,x2,y-.32,'K',.175)
            p.line(x1,y,x2,y,'T',.105)
            p.line(x1,y+.32,x2,y+.32,'K',.175)
        for x1,x2 in ((a,a+.55),(mid-.29,mid+.29),(b-.55,b)):
            p.rect(x1,y-.49,x2,y+.49,'K',.185,'F')
    with p.group('A-ANNO-TEXT',tag):
        p.label((a+b)/2,y-(3.02 if tag=='C1' else 4.26),tag,7.25)

def plan_walls(p):
    px,py=p.px,p.py
    bot,top,nt,st=py(0),py(D),py(D+T),py(-T)
    l,r,il,ir=px(-T),px(W+T),px(0),px(W)
    # U-shaped end portions of wall are continuous at their exterior corners.
    with p.group('A-CUT','西端墙及两端转角'):
        a,b=px(DOORS[0]),px(SOUTH[0])
        p.cut_outline([(l,nt,il,st),(il,nt,a,top),(il,bot,b,st)],
                      [(l,nt),(a,nt),(a,top),(il,top),(il,bot),(b,bot),(b,st),(l,st)])
    with p.group('A-CUT','东端墙及两端转角'):
        a,b=px(DOORS[-1]+DW),px(SOUTH[-1]+SW)
        p.cut_outline([(ir,nt,r,st),(a,nt,ir,top),(b,bot,ir,st)],
                      [(r,nt),(a,nt),(a,top),(ir,top),(ir,bot),(b,bot),(b,st),(r,st)])
    with p.group('A-CUT','南墙窗间墙'):
        for a,b in zip(SOUTH,SOUTH[1:]):
            p.cut(px(a+SW),bot,px(b),st)
    with p.group('A-CUT','北墙门窗间墙'):
        for a,b in zip([DOORS[0]+DW]+[x+NW for x in NORTH],list(NORTH)+[DOORS[1]]):
            p.cut(px(a),nt,px(b),top)
    for x in SOUTH:plan_window(p,px(x),px(x+SW),py(-T/2),'C1')
    for x in NORTH:plan_window(p,px(x),px(x+NW),py(D+T/2),'C2')
    for i,start in enumerate(DOORS):
        a,b=px(start),px(start+DW)
        k=(-1 if i else 1)
        hinge=(b if i else a)
        with p.group('A-SWING','M1 向外廊开启'):
            p.arc(hinge,nt,DW/S,90*i,90*(i+1),'G',.15)
        with p.group('A-GLAZ','M1 门扇与门框'):
            p.rect(hinge,nt-DW/S,hinge+.40*k,nt,'K',.215,'P')
            # Hinge pin and lever at the free end of the leaf.
            p.circle(hinge+.20*k,nt,.225,'K',.12,'F')
            p.path([(hinge+.40*k,nt-8.03),(hinge+1.02*k,nt-8.03),
                    (hinge+1.02*k,nt-7.05)],'K',.169)
            for x,z in ((a,1),(b,-1)):
                p.path([(x,nt),(x+.47*z,nt),(x+.47*z,nt+.87),
                        (x+.28*z,nt+.87),(x+.28*z,top),(x,top)],'K',.17)
        with p.group('A-ANNO-TEXT','M1'):
            p.label(hinge+3.82*k,nt-3.61,'M1',7.15)
    nedge=py(D+T+COR)
    with p.group('A-RAIL','开敞外廊边缘及栏杆'):
        for x,k in ((l,-1),(r,1)):
            a=x+k*2
            p.line(x,nt,a,nt,'K',.22)
            p.path([(a,nedge-1.42),(a,18.3),(a-.81,19.13),
                    (a+.81,20.1),(a,21.02),(a,nt+1.62)],'G',.14)
        p.line(l-2,nedge-.68,r+2,nedge-.68,'K',.20)
        p.line(l-2,nedge,r+2,nedge,'K',.20)
        for i in range(10):
            x=l+.42+(r-l-.84)*i/9
            p.rect(x-.36,nedge-.76,x+.36,nedge+.09,'K',.16,fill='K')
    with p.group('A-ANNO-TEXT','外廊'):
        p.label(px(W/2),12.97,'开敞外廊',8.2)
    with p.group('A-OVERHEAD','南窗上部遮阳板投影'):
        e=py(-T-SHADE)
        p.path([(l,st),(l,e),(r,e),(r,st)],'G',.17,'dash')
        p.label(px(SOUTH[2]+SW/2),e-2.88,'挑板投影',6.9,c='G')

def plan_furniture(p):
    with p.group('A-FURN','西墙黑板'):
        p.rect(p.px(25),p.py(5900),p.px(77),p.py(1700),'K',.19,'K')
        p.label(p.px(350),p.py(D/2),'黑板 4200',7.12,rot=90)
    with p.group('A-FURN','讲桌'):
        p.rect(p.px(810),p.py(4490),p.px(1570),p.py(3110),'K',.25)
        p.rect(p.px(900),p.py(4400),p.px(1480),p.py(3200),'G',.12)
        p.label(p.px(1190),p.py(3800),'讲桌',7.35,rot=90)
    with p.group('A-ANNO-TEXT','墙厚'):
        p.path([(p.px(0),102.14),(31.42,98.8),(45.42,98.8)],'K',.14)
        p.path([(p.px(0),102.14),(28.32,101.54),(27.86,100.92)],
               'K',.10,closed=True,fill='K')
        p.label(38.38,97.18,f'墙厚 {T}',7.03)
    with p.group('A-ANNO-TEXT','教室'):
        p.label(p.px(1600),p.py(6300),'普通教室',9.35,bold=True)
        p.label(p.px(1600),p.py(5800),f'{len(X)*len(Y)} 座',7.8)
    for i,mx in enumerate(X):
        for j,my in enumerate(Y):
            x,y=p.at(mx,my)
            name='PLAN_DESK_400x600'+('_KEY' if (i,j) in REF else '')
            with p.group('A-FURN',f'第{i+1}排第{j+1}列',(name,(mx,my))):
                p.rect(x-2,y-3,x+2,y+3,'K',.21)
                if (i,j) not in REF:
                    p.path([(x-1.15,y-2.46),(x-1.53,y-2.46),(x-1.53,y+2.46),
                            (x-1.15,y+2.46)],'T',.119)
                # Seat and backrest are clear of the next desktop.
                p.path([(x+5.34,y-1.7),(x+2.93,y-1.7),(x+2.53,y-1.3),
                        (x+2.53,y+1.3),(x+2.93,y+1.7),(x+5.34,y+1.7)],
                       'G',.145,closed=True,fill='P')
                p.path([(x+4.91,y-1.70),(x+5.17,y-1.22),(x+5.17,y+1.22),
                        (x+4.91,y+1.70)],'G',.127)
                p.path([(x+5.06,y-1.82),(x+5.54,y-1.47),(x+5.54,y+1.47),
                        (x+5.06,y+1.82)],'K',.289)
            if (i,j) in REF:keymark(p,x,y,REF[i,j])

def pair_edges():
    return [0]+[a for j in range(0,len(Y),2)
                for a in (Y[j]-300,Y[j+1]+300)]+[D]

def plan():
    p=Plate('cadplan','普通教室分析试例平面',140,26.8,110.)
    px,py=p.px,p.py
    plan_walls(p)
    plan_furniture(p)
    north_arrow(p,134.1,14.77)
    schedule(p)
    # Section 1–1, viewed west. The short return leg indicates viewing direction.
    with p.group('A-SECTION','1—1 剖切位置，向西看'):
        for y,y2 in ((3.05,9.5),(116.05,109.8)):
            p.path([(px(CUT),y2),(px(CUT),y),(px(CUT)-6.42,y)],'K',.68)
            p.label(px(CUT)-8.83,y,'1',9.1,bold=True)
    p.gridx(px(-T/2),py(-T)-.02,136.18,'1')
    p.gridx(px(W+T/2),py(-T)-.02,136.18,'2')
    p.gridy(py(-T/2),px(-T),4.25,'A')
    p.gridy(py(D+T/2),px(-T),4.25,'B')
    p.vd([py(-T/2),py(D+T/2)],11.36,12.78)
    p.vd([py(0),py(D)],18.16,px(-T))
    p.vd([py(D+T),py(D+T+COR)],18.16,px(-T)-2.)
    p.vd([py(-T-SHADE),py(-T)],18.16,px(-T))
    p.vd([py(x) for x in pair_edges()],121.53,px(W+T),
         ['>']+[None]*7+['<'],fs=7.07)
    # North jambs, then desk front lines and south window jambs.
    jambs=[0,DOORS[0],DOORS[0]+DW]+[a for x in NORTH for a in (x,x+NW)]+[DOORS[1],DOORS[1]+DW,W]
    jamb_ref={a for u in DOORS for a in (u,u+DW)}
    refs=[py(D+T+DW) if x in jamb_ref else py(D+T) for x in jambs]
    p.hd([px(x) for x in jambs],20.43,refs,fs=6.93,dy=1.99)
    p.hd([px(x) for x in (0,X[0]-200,X[-1]-200,X[-1]+200,W)],91.63,py(Y[1]+300),
         [None,f'{len(X)-1}×{X[1]-X[0]}',None,None],fs=7.06)
    p.hd([px(x) for x in [0]+[a for s in SOUTH for a in (s,s+SW)]+[W]],122.9,py(-T))
    p.hd([px(0),px(W)],129.26,123.9,fs=7.65)
    p.scale(59.67,137.09)
    return p


def section_cut(p):
    # The cutting plane meets both central mullions. The plotted thicknesses
    # of the floor strips, rail and frame members carry no analytical meaning.
    sx,z=p.px,p.py
    l,a,b,r,e=sx(-T),sx(0),sx(D),sx(D+T),sx(D+T+COR)+.72
    se=sx(-T-SHADE)
    t,h=z(H+160),z(H)
    sh,ss,nh,ns=z(SH),z(SS),z(NH),z(NS)
    o,f=z(0),z(-160)
    with p.group('A-CUT','楼板、上墙及窗外水平遮阳板'):
        p.cut_outline([(l,t,e,h),(l,h,a,sh),(se,sh-1.02,l,sh),(b,h,r,nh)],
            [(l,t),(e,t),(e,h),(r,h),(r,nh),(b,nh),(b,h),(a,h),
             (a,sh),(se,sh),(se,sh-1.02),(l,sh-1.02)])
    with p.group('A-CUT','窗台下墙和楼板'):
        p.cut_outline([(l,ss,a,o),(b,ns,r,o),(l,o,e,f)],
            [(l,ss),(a,ss),(a,o),(b,o),(b,ns),(r,ns),(r,o),(e,o),(e,f),(l,f)])
    for offset,top,sill,mid,name in (
        (-T/2,SH,SS,SM,'C1'),(D+T/2,NH,NS,NM,'C2')):
        x=sx(offset)
        with p.group('A-GLAZ',name+' 中梃及横梃'):
            for u,v in ((z(top),z(top)+.72),(z(mid)-.35,z(mid)+.35),
                        (z(sill)-.72,z(sill))):
                p.rect(x-.56,u,x+.56,v,'K',.21)
            for u,v in ((z(top)+.72,z(mid)-.35),(z(mid)+.35,z(sill)-.72)):
                p.rect(x-.37,u,x+.37,v,'K',.22)
                p.line(x,u,x,v,'G',.10)
            p.line(x-.87,z(sill)-.18,x-.57,z(sill)-.18,'K',.15)
            p.line(x+.57,z(sill)-.18,x+.87,z(sill)-.18,'K',.15)
    with p.group('A-RAIL','外廊栏杆剖切示意'):
        x=e-.37
        p.rect(x-.24,z(1092),x+.24,z(0),'K',.23)
        p.rect(x-.46,z(1150),x+.46,z(1092),'K',.20)
        p.rect(x-.36,z(242),x+.36,z(198),'K',.17)

def section_projection(p):
    x,y=p.px,p.py
    # Blackboard cropped by the lectern in front of it. No inferred people,
    # lighting fixtures or construction assemblies are introduced.
    l,r=x(1700),x(5900)
    u,b=y(2350),y(960)
    a,z=x(3110),x(4490)
    with p.group('A-FURN','西墙黑板投影'):
        p.path([(a,b),(l,b),(l,u),(r,u),(r,b),(z,b)],'K',.25)
        p.rect(l+.53,u+.53,r-.53,b-.53,'G',.157,'P')
        # The frame mitres describe the projected outline, not a mobile panel.
        for xx,k in ((l,1),(r,-1)):
            for yy,j in ((u,1),(b,-1)):
                p.line(xx,yy,xx+.53*k,yy+.53*j,'G',.125)
        p.line(l-.08,b+.26,a,b+.26,'G',.115)
        p.line(z,b+.26,r+.08,b+.26,'G',.115)
    with p.group('A-FURN','讲桌投影'):
        p.rect(a,y(970),z,y(913),'G',.185)
        for v in (x(3150),x(4450)):
            p.line(v,y(913),v,y(750),'G',.155)
        p.line(x(3485),y(748),x(3485),y(0),'T',.12)
        p.line(x(4115),y(748),x(4115),y(0),'T',.12)
        p.line(x(3485),y(85),x(4115),y(85),'T',.12)
    for i,u in enumerate(Y):
        cx=x(u)
        with p.group('A-FURN',f'第二排第{i+1}列课桌及后方座椅投影',('SEC_DESK_600',(u,0))):
            # Projected chair behind the desk in the cutting plane.
            p.line(cx-1.56,y(560),cx-1.56,y(480),'G',.12)
            p.line(cx+1.56,y(560),cx+1.56,y(480),'G',.12)
            p.rect(cx-1.78,y(480),cx+1.78,y(440),'G',.14)
            for k in (-1,1):
                p.line(cx+1.38*k,y(440),cx+1.54*k,y(0),'G',.18)
            # Section through the desk top and visible frame.
            p.rect(cx-3,y(750),cx+3,y(708),'K',.19,'K')
            p.rect(cx-2.47,y(708),cx+2.47,y(560),'K',.168,'P')
            p.line(cx-2.47,y(598),cx+2.47,y(598),'G',.11)
            for k in (-1,1):
                p.rect(cx+2.22*k-.135,y(560),cx+2.22*k+.135,y(0),'K',.14)
                p.line(cx+2.22*k-.30,y(34),cx+2.22*k+.30,y(34),'K',.17)
    with p.group('A-ANNO-TEXT','教室和外廊'):
        p.label(x(D/2),y(3040),'普通教室',8.65,bold=True)
        p.label(x(D/2),y(1660),'黑板',7.6)
        p.label(x(785),y(1865),'C1',7.55)
        p.label(x(D-785),y(1865),'C2',7.55)
        p.label(x(D+T+1550),y(1965),'开敞外廊',7.91)

def section():
    p=Plate('cadsection','普通教室分析试例 1—1 剖面，向西看',81.4,23.,55.8)
    x,y=p.px,p.py
    section_cut(p)
    section_projection(p)
    west,n= x(-T),x(D+T+COR)
    # Elevation datum refers to the finished floor. +3.600 is underside,
    # not the elevation of an unverified upper storey.
    p.level(131.65,y(H),'+3.600',ref=n+1.13)
    p.level(131.65,y(0),'±0.000',ref=n+1.13)
    p.level(x(355),y(SM),'+2.530',ref=x(-T/2)+.7)
    p.level(x(D-355),y(NM),'+2.460',direction=-1,ref=x(D+T/2)-.7)
    p.level(x(480),y(750),'+0.750')
    p.hd([x(-T-SHADE),west],10.95,[y(SH)-1.02,y(H+160)])
    p.hd([x(0),x(D)],10.95,y(H+160),fs=7.54)
    p.hd([x(D+T),n],10.95,y(H+160),fs=7.54)
    p.vd([y(0),y(SS),y(SH),y(H)],11.18,
         [west,west,x(-T-SHADE),west])
    p.vd([y(0),y(H)],4.85,10.18,fs=7.55)
    p.vd([y(0),y(NS),y(NH),y(H)],107.43,x(D+T))
    p.gridx(x(-T/2),y(-160),77.38,'A')
    p.gridx(x(D+T/2),y(-160),77.38,'B')
    p.hd([x(u) for u in pair_edges()],63.55,y(-160),
         ['<']+[None]*7+['>'],fs=7.06)
    p.hd([x(-T/2),x(D+T/2)],70.2,68.65,fs=7.54)
    with p.group('A-ANNO-REF','剖面朝向'):
        p.label(10.45,77.33,'南',8.25)
        p.label(126.58,77.33,'北',8.25)
    p.scale(47.6,78.18)
    return p

def elevation_window(p,s):
    l,r=p.px(s),p.px(s+SW)
    mid=(l+r)/2
    t,b,m=p.py(SH),p.py(SS),p.py(SM)
    with p.group('A-GLAZ','C1 南向窗，洞口宽 1450 高 2100',('ELEV_C1',(s,SS))):
        p.rect(l,t,r,b,'K',.345)
        for xx,k in ((l,1),(r,-1)):
            for yy,j in ((t,1),(b,-1)):
                p.line(xx,yy,xx+.64*k,yy+.64*j,'G',.13)
        for x1,x2 in ((l+.64,mid-.34),(mid+.34,r-.64)):
            for y1,y2 in ((t+.64,m-.34),(m+.34,b-.64)):
                p.rect(x1,y1,x2,y2,'K',.185)
                p.rect(x1+.36,y1+.36,x2-.36,y2-.36,'G',.132,'P')
                p.line(x1+.39,y1+.47,x2-.39,y1+.47,'T',.14)
                p.line(x1+.47,y1+.47,x1+.47,y2-.39,'T',.14)
            # A conventional pair of reflection strokes, not an opening symbol.
            x=(x1+x2)/2
            y=m+6.7
            p.line(x-1.51,y+1.75,x+1.51,y-1.75,'T',.14)
            p.line(x-.61,y+1.54,x+1.47,y-.87,'T',.14)
            p.line(x-1.36,y+.66,x+.38,y-1.35,'T',.114)
            p.line(x-.68,t+2.97,x+.39,t+1.77,'T',.12)
            p.line(x-.05,t+2.99,x+.61,t+2.25,'T',.115)
        p.line(l-.36,b+.39,r+.36,b+.39,'K',.234)
        p.line(l-.16,b+.69,r+.16,b+.69,'T',.125)
        p.line(l-.36,b+.39,l-.36,b,'K',.15)
        p.line(r+.36,b+.39,r+.36,b,'K',.15)

def elevation():
    p=Plate('cadelevation','普通教室分析试例南立面，省略水平遮阳板',81.4,26.8,55.8)
    x,y=p.px,p.py
    l,r=x(-T),x(W+T)
    with p.group('A-PROFILE','南立面外轮廓及楼板边缘'):
        p.rect(l,y(H+160),r,y(-160),'K',.425)
        p.line(l,y(H+48),r,y(H+48),'T',.125)
        p.line(l,y(-52),r,y(-52),'T',.125)
        p.line(l,y(H),r,y(H),'K',.215)
        p.line(l,y(0),r,y(0),'K',.215)
    for s in SOUTH:
        elevation_window(p,s)
        with p.group('A-ANNO-TEXT','窗号 C1'):
            p.label(x(s+SW/2),y((H+SH)/2),'C1',7.5)
    for z,v in ((H,'+3.600'),(SH,'+3.000'),(SM,'+2.530'),(SS,'+0.900'),(0,'±0.000')):
        p.level(128.28,y(z),v,ref=r+.52)
    p.vd([y(0),y(SS),y(SH),y(H)],15.3,l)
    p.vd([y(0),y(H)],7.65,14.28,fs=7.53)
    p.gridx(x(-T/2),y(-160),77.38,'1')
    p.gridx(x(W+T/2),y(-160),77.38,'2')
    p.hd([x(-T/2)]+[x(s+SW/2) for s in SOUTH]+[x(W+T/2)],
         12.31,y(H+160))
    p.hd([x(-T/2),x(W+T/2)],5.82,11.31,fs=7.56)
    p.hd([l]+[x(u) for s in SOUTH for u in (s,s+SW)]+[r],63.55,y(-160))
    p.hd([l,r],70.2,64.55,fs=7.56)
    p.scale(49.12,78.18)
    with p.group('A-ANNO-REF','视图说明'):
        p.label(97.14,77.35,'水平遮阳板未示',7.43,c='G')
    return p

if __name__=='__main__':
    for drawing in (plan,section,elevation):
        drawing().emit()
