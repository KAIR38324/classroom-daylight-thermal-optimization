"""Literature diagrams for the daylighting review.

    python -B scripts/litcad.py

The drawing coordinates, including the native DXF model, are PAPER mm.
They describe conceptual sections and sampling relations, not a school
survey. Never infer construction dimensions or performance from these files.

Observation diagrams
  a,b  zhZhao1989Xinyang. Two three-by-three arrays; offsets are not restored.
  c    zhZhang2021Desk. A column is an aggregation unit, not one sensor.
  d    scSeoul19, zhLiu2026HDR. Viewing tasks juxtaposed in a generic section.
Window diagrams
  a    scDouble24 (fig. 20). The opposite opening is outside the cropped view.
  b    zhLiu2022Window, scAthens16, zhLiu2024Daylight.
  c    scAthens16. Blinds shown separately from the light shelf.
  d    scShade22, scDouble24 (fig. 22). Overhang isolated from a combined screen.
Parallel arrows show one schematic incident direction. There is no light-source
model, calibrated sky, photometric simulation, or reflected-ray tracing.
"""
from __future__ import annotations
import sys
sys.dont_write_bytecode=True
from collections import Counter, defaultdict
from html import escape
from math import hypot
import re
import xml.etree.ElementTree as ET

import ezdxf
from ezdxf import units
from ezdxf.enums import TextEntityAlignment
from ezdxf.lldxf.const import VALID_DXF_LINEWEIGHTS, VSF_LOCK_ZOOM
from cadplates import Plate, WIDTH, DEST, BP
from ink import Fig, fmt

# The same black/blue and ochre accents as the other thesis figures.
COL={'K':'10191F','I':'1B303E','G':'394C55','T':'66737A','L':'85959D',
     'B':'145C7D','O':'9D4E10','P':'E6EBED','F':'D3DCE0',
     'V':'C8DFEA','J':'F5E4C6','W':'FFFFFF'}
PAT={'dash':(1.30,.67),'fine':(.74,.58),'grid':(2.4,.64,.40,.64)}
# Display order doubles as native vector layer order.
PENS={
    'A-UNDER':     ('背景投影','T',.115),
    'A-HATCH':     ('剖切填充','G',.105),
    'A-CUT':       ('剖切轮廓','K',.37),
    'A-PROFILE':   ('可见轮廓','K',.23),
    'A-GLAZ':      ('窗框与玻璃','G',.17),
    'A-FURN':      ('课桌椅与黑板','K',.16),
    'A-DETAIL':    ('采光构件','B',.27),
    'A-GUIDE':     ('分析辅助线','T',.12),
    'A-MEASURE':   ('测点与列分组','B',.20),
    'A-OBSERVER':  ('坐姿示意','K',.16),
    'A-VIEW':      ('观察方向','B',.24),
    'A-LIGHT':     ('入射方向','O',.24),
    'A-ANNO':      ('引线及标注','G',.13),
    'A-HEAD':      ('子图编号和标题','I',.15),
    'A-KEY':       ('图例与图解','I',.15)
}

def hexcolor(k):
    return '#'+COL[k] if k else 'none'

def ink(k):
    return 'LitCAD'+k if k else 'none'

def has_han(s):
    return bool(re.search('[一-龥]',s))

def weight(mm):
    return min(VALID_DXF_LINEWEIGHTS,key=lambda k:abs(k-100*mm))

def attrs(layer,c,w,d=''):
    a={'layer':layer,'lineweight':weight(w)}
    if c=='K':a['color']=7
    elif c:a['true_color']=int(COL[c],16)
    if d:a['linetype']='LIT_'+d.upper()
    return a

class Review(Plate):
    """Shares paper primitives with the architectural plates, but has no scale."""
    def __init__(self,tag,heading,desc,height=106.6):
        super().__init__(tag,heading,height,0,height)
        self.desc=desc
    def model(self,p):
        return round(p[0],5),round(self.h-p[1],5)
    def path(self,pts,c=None,w=None,dash='',closed=False,fill=''):
        _,col,lw=PENS[self.layer]
        pts=tuple(pts)
        assert len(pts)>1 and all(0<=x<=WIDTH and 0<=y<=self.h for x,y in pts),(self.tag,pts)
        self.put('path',pts,col if c is None else c,w or lw,dash,closed,fill)
    def arrow(self,a,b,c='B',w=.225,size=1.44):
        dx,dy=b[0]-a[0],b[1]-a[1]
        n=hypot(dx,dy)
        assert n>size
        dx,dy=dx/n,dy/n
        u,v=b[0]-size*dx,b[1]-size*dy
        t=.265*size
        self.line(*a,u+.30*size*dx,v+.30*size*dy,c,w)
        self.path([b,(u-t*dy,v+t*dx),(u+t*dy,v-t*dx)],
                   c,.065,closed=True,fill=c)
    def head(self,x,top,tag,title,kind=''):
        with self.group('A-HEAD',tag+' '+title):
            self.label(x,top+2.52,tag,9.2,'west','B',True)
            self.label(x+5.3,top+2.52,title,9.05,'west','I',True)
            if kind:self.label(x+68.86,top+2.61,kind,7.42,'east','G')
            self.line(x,top+5.82,x+68.86,top+5.82,'L',.142)
    def foot(self,x,top,s,fs=7.58):
        with self.group('A-KEY',s):
            self.label(x+34.43,top+46.56,s,fs,c='I')
    def emit(self):
        # Write each object only once per format. The SVG and DXF retain text.
        DEST.mkdir(exist_ok=True)
        self.items.sort(key=lambda v:tuple(PENS).index(v.layer))
        self.tikz()
        self.svg()
        self.dxf()
    def tikz(self):
        pic=Fig(self.tag,self.h)
        pic.src[0]='% Literature diagram, not to scale. Source: scripts/litcad.py'
        pic.src[1]=pic.src[1].replace('line cap=round,line join=round','line cap=butt,line join=miter')
        for c,v in COL.items():pic.put(r'\definecolor{LitCAD'+c+'}{HTML}{'+v+'}')
        old=''
        for m in self.items:
            if old!=m.layer:
                pic.put('% '+m.layer+' | '+PENS[m.layer][0])
                old=m.layer
            if m.kind=='path':
                points,c,w,d,closed,fill=m.attrs
                op=''
                if d:
                    op='dash pattern='+' '.join(('on ' if j%2==0 else 'off ')+fmt(t)+'mm'
                                                  for j,t in enumerate(PAT[d]))
                if closed:pic.poly(points,ink(fill),ink(c),w/BP,op)
                else:pic.line(points,ink(c),w/BP,op)
            elif m.kind=='circle':
                x,y,r,c,w,fill=m.attrs
                pic.circ((x,y),r,ink(fill),ink(c),w/BP)
            elif m.kind=='text':
                x,y,s,fs,anchor,c,bold,rot=m.attrs
                pic.text(x,y,s,fs,anchor,ink(c),bold,('rotate='+str(rot)) if rot else '')
            else:raise TypeError(m.kind)
        pic.save()
    def svg(self):
        tags=['<?xml version="1.0" encoding="UTF-8"?>',
              f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xml:lang="zh-CN" width="{WIDTH}mm" height="{self.h}mm" viewBox="0 0 {WIDTH} {self.h}" fill="none" stroke-linecap="butt" stroke-linejoin="miter">',
              '<title>'+escape(self.heading)+'</title>','<desc>'+escape(self.desc)+'</desc>']
        by_layer=defaultdict(list)
        for m in self.items:by_layer[m.layer].append(m)
        for layer,items in by_layer.items():
            tags.append(f'<g id="{layer}" inkscape:groupmode="layer" inkscape:label="{layer} {PENS[layer][0]}">')
            old=None
            for m in items:
                if m.title!=old:
                    if old is not None:tags.append('</g>')
                    tags.append(f'<g inkscape:label="{escape(m.title or layer)}">')
                    old=m.title
                if m.kind=='path':
                    points,c,w,d,closed,fill=m.attrs
                    ps=' '.join(fmt(a)+','+fmt(b) for a,b in points)
                    el='polygon' if closed else 'polyline'
                    ds=' stroke-dasharray="'+' '.join(fmt(v) for v in PAT[d])+'"' if d else ''
                    tags.append(f'<{el} points="{ps}" stroke="{hexcolor(c)}" stroke-width="{fmt(w)}" fill="{hexcolor(fill)}"{ds}/>')
                elif m.kind=='circle':
                    x,y,r,c,w,fill=m.attrs
                    tags.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r)}" stroke="{hexcolor(c)}" stroke-width="{fmt(w)}" fill="{hexcolor(fill)}"/>')
                elif m.kind=='text':
                    x,y,s,fs,anchor,c,bold,rot=m.attrs
                    an={'west':'start','center':'middle','east':'end'}[anchor]
                    tr=f'translate({fmt(x)} {fmt(y)})'+(f' rotate({-rot})' if rot else '')
                    face=("&apos;Microsoft YaHei&apos;, &apos;Noto Sans CJK SC&apos;, sans-serif"
                          if has_han(s) else "Arial, Helvetica, sans-serif")
                    dy=fs*BP*(.325 if has_han(s) else .355)
                    fw=700 if bold else 400
                    tags.append(f'<text transform="{tr}" x="0" y="{fmt(dy)}" text-anchor="{an}" font-size="{fmt(fs*BP)}" font-family="{face}" font-weight="{fw}" fill="{hexcolor(c)}">{escape(s)}</text>')
            tags.append('</g></g>')
        tags.append('</svg>')
        file=DEST/(self.tag+'.svg')
        file.write_text('\n'.join(tags)+'\n',encoding='utf-8')
        root=ET.parse(file).getroot()
        assert len(root.findall('.//{*}text'))==sum(m.kind=='text' for m in self.items)
        assert not root.findall('.//{*}image')
    def dxf(self):
        doc=ezdxf.new('R2010',setup=True)
        doc.units=units.MM
        doc.header['$LASTSAVEDBY']=''
        doc.header['$PSLTSCALE']=0
        doc.header['$LUPREC']=3
        doc.header['$MEASUREMENT']=1
        ms=doc.modelspace()
        for key,(name,c,w) in PENS.items():
            l=doc.layers.add(key,color=7,lineweight=weight(w))
            if c!='K':l.dxf.true_color=int(COL[c],16)
            l.description=name
        for k,ds in PAT.items():
            doc.linetypes.add('LIT_'+k.upper(),pattern=[sum(ds)]+[
                v if j%2==0 else -v for j,v in enumerate(ds)])
        for style,file in (('CN','msyh.ttc'),('CN_B','msyhbd.ttc'),
                           ('LAT','arial.ttf'),('LAT_B','arialbd.ttf')):
            doc.styles.add('LIT_'+style,font=file)
        for m in self.items:
            layer=m.layer
            if m.kind=='path':
                ps,c,w,d,closed,fill=m.attrs
                pts=[self.model(p) for p in ps]
                if fill:
                    h=ms.add_hatch(color=7,dxfattribs=attrs(layer,fill,.09))
                    h.paths.add_polyline_path(pts,is_closed=True)
                if c:
                    a=attrs(layer,c,w,d)
                    if len(pts)==2:ms.add_line(*pts,dxfattribs=a)
                    else:ms.add_lwpolyline(pts,close=closed,dxfattribs=a)
            elif m.kind=='circle':
                x,y,r,c,w,fill=m.attrs
                if fill:
                    h=ms.add_hatch(color=7,dxfattribs=attrs(layer,fill,.09))
                    h.paths.add_edge_path().add_arc(self.model((x,y)),r,0,360)
                if c:ms.add_circle(self.model((x,y)),r,dxfattribs=attrs(layer,c,w))
            elif m.kind=='text':
                x,y,s,fs,anchor,c,bold,rot=m.attrs
                style='LIT_'+('CN' if has_han(s) else 'LAT')+('_B' if bold else '')
                ht=fs*BP*(.748 if has_han(s) else .716)
                a=attrs(layer,c,.15);a['style']=style
                ent=ms.add_text(s,height=round(ht,5),rotation=rot,dxfattribs=a)
                align={'west':TextEntityAlignment.MIDDLE_LEFT,'center':TextEntityAlignment.MIDDLE_CENTER,
                       'east':TextEntityAlignment.MIDDLE_RIGHT}[anchor]
                ent.set_placement(self.model((x,y)),align=align)
        ms.dxf.extmin=(0,0,0);ms.dxf.extmax=(WIDTH,self.h,0)
        doc.set_modelspace_vport(height=max(self.h,112)*1.08,center=(WIDTH/2,self.h/2))
        doc.layers.add('VIEWPORTS',color=8,plot=False)
        name='A4_Schematic'
        doc.layouts.rename('Layout1',name)
        paper=doc.layouts.get(name)
        paper.page_setup(size=(210,297),margins=(5,5,5,5),units='mm',scale=(1,1),name='ISO_A4')
        paper.print_lineweights(True);paper.scale_lineweights(False)
        paper.plot_viewport_borders(False);paper.use_plot_styles(False);paper.set_plot_type(5)
        view=paper.add_viewport(center=(100,143.5),size=(WIDTH,self.h),
           view_center_point=(WIDTH/2,self.h/2),view_height=self.h,
           dxfattribs={'layer':'VIEWPORTS'})
        view.dxf.flags|=VSF_LOCK_ZOOM
        out=DEST/(self.tag+'.dxf')
        doc.saveas(out)
        check=ezdxf.readfile(out)
        audit=check.audit()
        assert not (audit.errors or audit.fixes),[i.message for i in audit.errors+audit.fixes]
        assert Counter(e.dxf.text for e in check.modelspace().query('TEXT'))==Counter(
            m.attrs[2] for m in self.items if m.kind=='text')
        print(self.tag,len(self.items),'drawing items,',len(ms),'DXF entities',WIDTH,'x',self.h,'mm')


LEFT,RIGHT=0.64,76.10
UPPER,LOWER=0.,50.42

def survey_dot(p,x,y):
    p.circle(x,y,.87,'B',.168,'W')
    p.circle(x,y,.48,'B',.085,'B')

def array_3_by_3(p,xs,ys,title):
    # Preserve only count and regular arrangement. Neither wall distances nor
    # offsets on the original blackboard can be read from this drawing.
    assert len(xs)==len(ys)==3
    with p.group('A-GUIDE',title):
        for y in ys:p.line(xs[0],y,xs[-1],y,'T',.115,'fine')
        for x in xs:p.line(x,ys[0],x,ys[-1],'T',.115,'fine')
    with p.group('A-MEASURE',title):
        for x in xs:
            for y in ys:survey_dot(p,x,y)

def ribbon(p,a,b,y):
    with p.group('A-GLAZ','侧窗的简化表示'):
        p.line(a,y-.51,b,y-.51,'T',.105)
        p.line(a,y+.51,b,y+.51,'T',.105)
        for dy in (-.20,.20):p.line(a,y+dy,b,y+dy,'G',.147)
        for i in (1,2,3):
            x=a+(b-a)*i/4
            p.rect(x-.185,y-.412,x+.185,y+.412,'K',.135,'F')

def teaching_plan(p,x,y,double=True):
    l,r=x+10.64,x+58.10
    t,b=y+10.65,y+39.77
    g,j=l+5.10,r-5.10
    w=1.03
    with p.group('A-CUT','教室平面图示'):
        if double:
            p.cut_outline([(l,t,l+w,b),(l+w,t,g,t+w),(l+w,b-w,g,b)],
                          [(l,t),(g,t),(g,t+w),(l+w,t+w),(l+w,b-w),(g,b-w),(g,b),(l,b)],.355)
            p.cut_outline([(r-w,t,r,b),(j,t,r-w,t+w),(j,b-w,r-w,b)],
                          [(r,t),(j,t),(j,t+w),(r-w,t+w),(r-w,b-w),(j,b-w),(j,b),(r,b)],.355)
        else:
            p.cut_outline([(l,t,r,t+w),(l,t+w,l+w,b),(r-w,t+w,r,b),
                           (l+w,b-w,g,b),(j,b-w,r-w,b)],
                          [(l,t),(r,t),(r,b),(j,b),(j,b-w),(r-w,b-w),
                           (r-w,t+w),(l+w,t+w),(l+w,b-w),(g,b-w),(g,b),(l,b)],.355)
    with p.group('A-FURN','前墙黑板'):
        p.rect(l+w+.09,y+17.74,l+w+.50,y+32.68,'K',.12,'K')
    if double:ribbon(p,g,j,t+w/2)
    ribbon(p,g,j,b-w/2)

def horizontal_plane(p,x,y):
    p.head(x,y,'a','课桌面照度','平面')
    teaching_plan(p,x,y)
    array_3_by_3(p,[x+a for a in (21.72,35.53,49.34)],
                   [y+a for a in (14.90,25.21,35.52)],'课桌面 9 个测点')
    with p.group('A-ANNO','测量平面的参照方向'):
        p.label(x+34.37,y+8.32,'侧窗',7.00,c='G')
        p.label(x+34.37,y+42.10,'侧窗',7.00,c='G')
        p.label(x+5.00,y+25.21,'前墙',7.20,c='G')
        p.label(x+63.65,y+25.21,'后墙',7.20,c='G')
    p.foot(x,y,'在课桌高度的水平面上布设 9 个测点')

def vertical_plane(p,x,y):
    p.head(x,y,'b','黑板面照度','立面')
    l,r=x+4.50,x+64.34
    with p.group('A-UNDER','前墙内立面'):
        for v in (l,r):
            p.path([(v,y+10.65),(v,y+23.77),(v-.62,y+24.64),
                    (v+.62,y+25.61),(v,y+26.46),(v,y+39.77)],'G',.13)
        p.line(l,y+11.70,r,y+11.70,'T',.115)
        p.line(l,y+37.98,r,y+37.98,'T',.115)
    with p.group('A-PROFILE','楼地面和顶棚投影'):
        p.line(l,y+10.65,r,y+10.65,'K',.23)
        p.line(l,y+39.77,r,y+39.77,'K',.26)
        p.line(l,y+40.43,r,y+40.43,'G',.135)
    a,b=x+12.53,x+56.33
    t,h=y+15.12,y+32.59
    with p.group('A-FURN','黑板框及下缘'):
        p.rect(a,t,b,h,'K',.31)
        p.rect(a+.56,t+.56,b-.56,h-.56,'G',.152,'P')
        for xx,k in ((a,1),(b,-1)):
            for yy,n in ((t,1),(h,-1)):
                p.line(xx,yy,xx+.56*k,yy+.56*n,'G',.147)
        p.line(a+.65,t+.86,b-.65,t+.86,'T',.106)
        p.rect(a-.18,h,b+.18,h+.50,'G',.14)
        p.line(a+.70,h+.62,b-.70,h+.62,'K',.17)
    array_3_by_3(p,[a+2.11,(a+b)/2,b-2.11],[t+2.11,(t+h)/2,h-2.11],'黑板面 9 个测点')
    p.foot(x,y,'在黑板的竖直面上另设 9 个测点')

def desk_columns(p,x,y):
    p.head(x,y,'c','按课桌列汇总模拟结果','平面')
    teaching_plan(p,x,y,False)
    with p.group('A-FURN','讲桌'):
        p.rect(x+13.53,y+21.5,x+16.86,y+28.91,'G',.18)
        p.rect(x+14.07,y+22.07,x+16.32,y+28.34,'T',.115)
    rows=(15.33,21.91,28.49,35.07)
    for i,v in enumerate(rows):
        cy=y+v
        for j in range(5):
            cx=x+21.49+7.03*j
            with p.group('A-FURN',f'列分组示意 {i+1}，课桌 {j+1}'):
                p.rect(cx-1.15,cy-1.76,cx+1.15,cy+1.76,'K',.192)
                p.line(cx-.79,cy-1.38,cx-.79,cy+1.38,'T',.109)
                p.path([(cx+2.91,cy-1.07),(cx+1.89,cy-1.07),
                        (cx+1.60,cy-.82),(cx+1.60,cy+.82),
                        (cx+1.89,cy+1.07),(cx+2.91,cy+1.07)],
                       'G',.13,closed=True,fill='P')
                p.path([(cx+2.86,cy-1.13),(cx+3.09,cy-.87),
                        (cx+3.09,cy+.87),(cx+2.86,cy+1.13)],'K',.225)
        with p.group('A-MEASURE',f'课桌列 {i+1}'):
            p.rect(x+19.10,cy-2.53,x+53.91,cy+2.53,'B' if i in (0,3) else 'T',
                   .205 if i in (0,3) else .13,dash='dash')
    with p.group('A-ANNO','进深方向与采光侧'):
        p.arrow((x+7.12,y+36.3),(x+7.12,y+13.76),'G',.145,1.41)
        p.label(x+4.28,y+25.07,'进深',7.18,c='G',rot=90)
        p.label(x+63.68,y+rows[0],'远窗列',7.18,c='B')
        p.label(x+63.68,y+rows[-1],'近窗列',7.18,c='B')
        p.label(x+34.37,y+42.10,'主采光窗',7.00,c='G')
    p.foot(x,y,'比较各列照度过高或不足的时间占比')

def side_desk(p,x,b,t,chair=True):
    """Small section of a desk and chair, deliberately undimensioned."""
    with p.group('A-FURN','桌椅剖立面示意'):
        p.rect(x-2.13,t,x+2.13,t+.34,'K',.174,'K')
        p.path([(x-1.79,t+.34),(x-1.79,t+1.39),
                (x+1.76,t+1.39),(x+1.76,t+.34)],'G',.15,closed=True,fill='P')
        p.line(x-1.72,t+1.03,x+1.69,t+1.03,'T',.109)
        for u in (x-1.47,x+1.45):
            p.rect(u-.125,t+1.39,u+.125,b,'K',.125)
            p.line(u-.29,b-.27,u+.29,b-.27,'K',.17)
        if chair:
            seat=b-.592*(b-t)
            p.rect(x+2.52,seat,x+5.91,seat+.29,'G',.15,'P')
            p.path([(x+3.06,b),(x+3.24,seat+.29)],'G',.175)
            p.path([(x+5.73,b),(x+5.43,seat+.29),(x+6.03,t+.78)],'G',.19)
            p.path([(x+5.77,t+1.78),(x+6.12,t+.46),
                    (x+6.20,t+.21)],'K',.336)
            for xx in (x+3.06,x+5.73):
                p.line(xx-.19,b-.19,xx+.19,b-.19,'G',.135)

def seated_reader(p,x,y):
    # A generic side profile is drawn only to locate a seated sight line.
    def at(a,b):return x+a,y+b
    with p.group('A-FURN','有座椅的前景课桌'):
        side_desk(p,x+45.31,y+39.44,y+33.52,False)
        p.rect(x+49.48,y+35.88,x+54.34,y+36.25,'G',.15)
        p.path([at(49.69,39.48),at(50.07,36.25)],'K',.19)
        p.path([at(54.05,39.48),at(53.74,36.25),at(54.52,33.27)],'K',.20)
        p.line(*at(54.17,34.43),*at(54.57,33.10),'K',.40)
    with p.group('A-OBSERVER','坐姿轮廓'):
        pts=[(51.45,31.95),(51.32,31.67),(50.97,31.62),(50.94,31.23),
             (50.68,31.14),(50.94,30.64),(50.97,30.12),(51.29,29.63),
             (51.80,29.38),(52.47,29.39),(53.03,29.66),(53.25,30.14),
             (53.23,30.87),(52.77,31.48),(52.78,31.96),(53.11,32.37),
             (53.25,33.35),(53.17,34.62),(53.44,35.36),(53.17,35.85),
             (49.02,35.92),(48.94,38.65),(49.00,39.27),(46.95,39.27),
             (47.08,39.01),(48.01,38.55),(47.88,35.27),(48.26,34.91),
             (51.43,34.74),(51.13,33.48),(50.55,33.71),(47.36,33.47),
             (46.48,33.44),(46.68,33.15),(47.28,33.01),(49.86,32.92),
             (50.78,32.16)]
        p.path([at(*v) for v in pts],'G',.17,closed=True,fill='P')
        p.path([at(51.01,30.30),at(51.61,30.28),at(52.05,30.57),
                at(52.34,31.03),at(52.77,31.42)],'G',.115)
        p.path([at(51.86,32.40),at(51.10,33.48),at(50.54,33.71)],'G',.125)
        p.line(*at(51.43,34.74),*at(52.06,35.30),'T',.11)

def sightlines(p,x,y):
    p.head(x,y,'d','坐姿视点与视觉任务','剖面')
    l,r=x+3.95,x+65.42
    with p.group('A-CUT','前墙及局部剖面'):
        p.cut_outline([(l,y+10.65,r,y+11.72),(l,y+11.72,l+1.06,y+39.44),
                       (l,y+39.44,r,y+40.51)],
                      [(l,y+10.65),(r,y+10.65),(r,y+11.72),(l+1.06,y+11.72),
                       (l+1.06,y+39.44),(r,y+39.44),(r,y+40.51),(l,y+40.51)],.355)
    with p.group('A-UNDER','侧窗投影'):
        a,b=x+15.86,x+29.26
        p.rect(a,y+15.34,b,y+32.45,'T',.14)
        p.rect(a+.49,y+15.83,b-.49,y+31.95,'L',.118,fill='P')
        p.line((a+b)/2+.36,y+15.83,(a+b)/2+.36,y+31.95,'T',.103)
        p.line(a+.49,y+19.39,b-.49,y+19.39,'T',.106)
        p.line(a-.12,y+32.71,b+.12,y+32.71,'G',.124)
        p.line((a+b)/2,y+15.83,(a+b)/2,y+31.95,'T',.13)
        p.line(a+.49,y+19.01,b-.49,y+19.01,'T',.13)
        p.line(a+2.37,y+23.13,a+4.10,y+21.52,'L',.10)
        p.line(a+3.04,y+23.33,a+4.26,y+22.16,'L',.10)
    with p.group('A-FURN','黑板剖面'):
        p.rect(l+1.22,y+20.01,l+1.70,y+31.89,'K',.14,'K')
        p.line(l+1.16,y+32.04,l+2.24,y+32.04,'K',.24)
    for a in (17.7,31.50):side_desk(p,x+a,y+39.44,y+33.52)
    seated_reader(p,x,y)
    eye=(x+51.12,y+30.64)
    with p.group('A-VIEW','看板与读写的视向'):
        p.arrow(eye,(x+5.95,y+25.14),'B',.24,1.66)
        p.arrow(eye,(x+45.25,y+33.43),'B',.24,1.28)
        p.circle(*eye,.36,'B',.13,'B')
        p.label(x+34.07,y+26.22,'看板',7.28,c='B')
        p.label(x+41.84,y+31.55,'读写',7.28,c='B')
    with p.group('A-ANNO','视点与目标'):
        p.path([(x+50.79,y+30.03),(x+45.10,y+19.83),(x+35.67,y+19.83)],'G',.135)
        p.label(x+40.38,y+18.04,'视点',7.13,c='G')
        p.path([(x+5.71,y+20.94),(x+7.00,y+17.63),(x+14.09,y+17.63)],'G',.135)
        p.label(x+10.55,y+15.96,'黑板',7.13,c='G')
    p.foot(x,y,'比较读写与看板时的视野亮度分布')

def observations():
    p=Review('litobservations','采光研究中的测量面、统计单元和观察视向',
             '两组点阵只表示每面九点。测点间距、桌列和视点位置均为示意，图形不按比例。')
    horizontal_plane(p,LEFT,UPPER)
    vertical_plane(p,RIGHT,UPPER)
    desk_columns(p,LEFT,LOWER)
    sightlines(p,RIGHT,LOWER)
    with p.group('A-KEY','图例'):
        y=103.79
        p.line(.64,100.57,144.96,100.57,'L',.135)
        survey_dot(p,2.13,y)
        p.label(5.05,y,'照度测点',7.24,'west','G')
        p.rect(26.38,y-1.21,33.72,y+1.21,'B',.19,dash='dash')
        p.label(36.21,y,'课桌列分组',7.24,'west','G')
        p.arrow((60.7,y),(68.91,y),'B',.22,1.55)
        p.label(71.33,y,'观察方向',7.24,'west','G')
        p.label(144.67,y,'点位及桌列仅作示意，不按比例',7.24,'east','G')
    return p


def cropped_wall(p,x,y,head,sill,focus):
    """Window-side fragment. No assumption about the opposite façade."""
    u,v=x+16.05,x+17.43
    e=x+65.93
    t,a,tb,b=y+9.80,y+10.99,y+39.43,y+40.62
    h,s=y+head,y+sill
    with p.group('A-CUT','窗边局部剖面'):
        p.cut_outline([(u,t,e,a),(u,a,v,h)],
            [(u,t),(e,t),(e,a),(v,a),(v,h),(u,h)],.37)
        p.cut_outline([(u,s,v,tb),(u,tb,e,b)],
            [(u,s),(v,s),(v,tb),(e,tb),(e,b),(u,b)],.37)
    # The right break simply means that the rest of the building is omitted.
    with p.group('A-PROFILE','剖面截断线'):
        for q in (t,tb):
            p.path([(e-1.91,q-.85),(e-1.91,q-.05),(e-2.42,q+.33),
                    (e-1.45,q+.85),(e-1.91,q+1.22),(e-1.91,q+2.03)],'G',.138)
    g=x+16.74
    c='B' if focus else 'G'
    with p.group('A-DETAIL' if focus else 'A-GLAZ','采光口'):
        p.rect(g-.55,h,g+.55,h+.58,c,.20,'V' if focus else '')
        p.rect(g-.55,s-.58,g+.55,s,c,.20,'V' if focus else '')
        for r in (-.23,.23):p.line(g+r,h+.58,g+r,s-.58,c,.247 if focus else .169)
        p.line(g-.64,h+.73,g+.64,h+.73,c,.134)
        p.line(g-.64,s-.73,g+.64,s-.73,c,.134)
        p.line(g-.93,s-.195,g-.57,s-.195,'G',.14)
        if focus:
            p.line(v+.07,s-.19,v+1.01,s-.19,c,.23)
            p.line(u-.46,s-.19,u+.07,s-.19,c,.23)
    for dx in (25.65,38.66,51.67):
        side_desk(p,x+dx,y+39.43,y+33.52)
    with p.group('A-GUIDE','课桌面高度'):
        p.line(v+.53,y+33.52,e-1.15,y+33.52,'T',.137,'dash')

def note(p,x,y,tip,elbow,end,txt):
    ax,ay=tip
    bx,by=elbow
    with p.group('A-ANNO',txt):
        p.path([(x+ax,y+ay),(x+bx,y+by),(x+end,y+by)],'G',.14)
        p.circle(x+ax,y+ay,.217,'G',.09,'G')
        p.label(x+(bx+end)/2,y+by-1.77,txt,7.36,c='G')

def admission(p,x,y,faces,expected):
    """Clip two schematic parallel guides to the first solid they encounter.

    These are drawing-space intersections only. Arrow extent does not encode
    solar altitude, irradiance, transmitted flux or daylight penetration depth.
    """
    stopped=[]
    m=.52
    with p.group('A-LIGHT','示意入射方向，线长无定量含义'):
        for sy in (9.40,12.30):
            # y = m*x + k. The start and cropped endpoints are page positions.
            k=sy-2*m
            hits=[]
            for poly in faces:
                for a,b in zip(poly,poly[1:]+poly[:1]):
                    dx,dy=b[0]-a[0],b[1]-a[1]
                    if abs(dy-m*dx)<1.e-8:continue
                    t=(m*a[0]+k-a[1])/(dy-m*dx)
                    if 0<=t<=1 and a[0]+t*dx>2.:hits.append(a[0]+t*dx)
            last=min(hits+[30.70])
            p.arrow((x+2,y+sy),(x+last,y+m*last+k),'O',.241,1.42)
            stopped.append(last<30.70)
    assert tuple(stopped)==expected,(stopped,expected)

def window_panel(p,x,y,key):
    specs={
        'a':('高侧窗','开口位置','开口高度影响课桌面上可见的天空范围'),
        'b':('侧窗反光板','导光与遮阳','板面反射部分入射光，板体兼有遮阳作用'),
        'c':('外百叶','可调遮阳','调节百叶可改变窗面的遮挡范围'),
        'd':('水平挑板','固定遮阳','出挑长度与入射方向共同影响遮挡范围')}
    title,kind,caption=specs[key]
    p.head(x,y,key,title,kind)
    p.foot(x,y,caption)
    h,s=(13.37,23.00) if key=='a' else (15.55,32.55)
    cropped_wall(p,x,y,h,s,key=='a')
    def box(l,t,r,b):return [(l,t),(r,t),(r,b),(l,b)]
    faces=[box(16.05,9.8,17.43,h+.58),box(16.05,s-.58,17.43,40.62)]
    def panel(outline,name):
        faces.append(outline)
        with p.group('A-DETAIL',name):
            p.path([(x+a,y+b) for a,b in outline],'B',.21,closed=True,fill='V')
    if key=='a':
        note(p,x,y,(17.18,13.78),(33.05,18.34),52.87,'高窗上缘')
        admission(p,x,y,faces,(False,False))
    elif key=='b':
        panel(box(9.43,18.92,18.83,19.55),'反光板截面')
        with p.group('A-DETAIL','板面'):
            p.line(x+9.35,y+18.90,x+18.90,y+18.90,'B',.32)
            p.path([(x+15.90,y+21.13),(x+14.37,y+19.61),(x+15.90,y+19.61)],
                   'G',.14,closed=True)
        note(p,x,y,(18.54,18.98),(29.80,28.80),50.25,'反光板上表面')
        admission(p,x,y,faces,(False,True))
    elif key=='c':
        with p.group('A-PROFILE','百叶上框'):
            p.rect(x+11.56,y+12.77,x+15.98,y+13.62,'G',.18,'P')
            p.line(x+13.31,y+13.62,x+13.31,y+30.56,'T',.109)
            p.line(x+12.07,y+13.18,x+15.42,y+13.18,'G',.119)
        faces.append(box(11.56,12.77,15.98,13.62))
        for j in range(5):
            v=17.60+3.32*j
            top=[(10.76,v+.783),(14.88,v-.783)]
            panel(top+[(14.88,v-.383),(10.76,v+1.183)],f'叶片示意 {j+1}')
        note(p,x,y,(14.52,25.50),(32.14,28.80),51.64,'叶片间隙')
        admission(p,x,y,faces,(False,True))
    elif key=='d':
        panel(box(9.40,14.52,16.05,15.55),'固定遮阳挑板')
        with p.group('A-DETAIL','挑板截面'):
            for j in range(5):
                a=x+9.70+j*1.24
                p.line(a,y+15.46,a+.85,y+14.61,'B',.12)
        note(p,x,y,(9.47,15.48),(33.05,20.38),52.87,'挑板外缘')
        admission(p,x,y,faces,(True,False))

def windows():
    p=Review('litwindows','教室侧窗采光构件作用位置比较',
             '窗边局部剖面均不按比例绘制。入射箭头只表达方向，长度无定量含义。图中不绘制反射光路径。')
    for key,x,y in (('a',LEFT,UPPER),('b',RIGHT,UPPER),
                    ('c',LEFT,LOWER),('d',RIGHT,LOWER)):
        window_panel(p,x,y,key)
    with p.group('A-KEY','图例'):
        y=103.79
        p.line(.64,100.57,144.96,100.57,'L',.135)
        p.arrow((1.00,y),(8.81,y),'O',.241,1.42)
        p.label(11.15,y,'入射方向',7.24,'west','G')
        p.rect(31.30,y-.62,38.34,y+.62,'B',.21,'V')
        p.label(40.74,y,'采光构件',7.24,'west','G')
        p.line(62.09,y,70.35,y,'T',.137,'dash')
        p.label(72.68,y,'课桌面高度',7.24,'west','G')
        p.label(144.67,y,'局部剖面示意，不按比例',7.24,'east','G')
    return p

if __name__=='__main__':
    observations().emit()
    windows().emit()
