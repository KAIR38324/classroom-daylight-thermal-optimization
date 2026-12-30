"""Analytical winter-noon sunlight at desktop height in the classroom.

    python -B scripts/beam.py

The classroom, aperture and desk coordinates come from cadplates.py.
Two positions are compared at one instant. The lines are geometric projections,
not photometric simulation, measured data or annual hours. The three windows
are ideal rectangles in y=0. The horizontal overhang has zero thickness and
is at window head height. No reveals, frames, furniture shadows, reflections
or outdoor obstructions enter the calculation.

Coordinates are millimetres in computations and the DXF model. CSV fields
with suffixes _m and _m2 are in metres and square metres. The drawing sheet
uses paper mm. Plot the A4 layout at 1:1 for plan scale 1:150 and detail scale
1:40. Each detail uses a second viewport into the same DXF model.
"""
from __future__ import annotations
import sys
sys.dont_write_bytecode=True
from dataclasses import dataclass
from math import tan, radians, isclose, ceil, floor, fsum, dist
from contextlib import contextmanager
from collections import Counter
import csv

import ezdxf
from ezdxf import units
from ezdxf.enums import TextEntityAlignment
from ezdxf.lldxf.const import VSF_LOCK_ZOOM
from cadplates import W,D,SOUTH,SW,SS,SH,SHADE,X,Y,REF,WIDTH,BP,DEST,PROJECT
from cadplates import NORTH,NW,DOORS,DW
from litcad import Review, PAT, COL, PENS, attrs, has_han

LATITUDE, DECLINATION = 34.71667,-23.44
# Decimal degree inputs have respectively five and two decimal places.
ALPHA=round(90-abs(LATITUDE-DECLINATION),5)
assert ALPHA==31.84333
TAN_ALT=tan(radians(ALPHA))
Z=750
WINDOWS=tuple((u,u+SW) for u in SOUTH)
assert (W,D)==(8700,7600) and WINDOWS==((725,2175),(3625,5075),(6525,7975))
assert len(X)==5 and len(Y)==8 and (X[2],Y[0],X[4])==(5280,710,7160)
# Use the source coordinates for the edge test. Rounding the desktop corner
# and window jamb to centimetres would obscure their 5 mm separation.
GAP_A=X[2]-200-WINDOWS[1][1]
assert GAP_A==5
PS,DS=150,40
H=116.70
LEFT,RIGHT=.64,76.10
PANEL=68.86
PLAN_X,PLAN_Y=6.96,58.65
DET_X,DET_Y=32.30,103.20
CROP=1125
DATADIR=PROJECT/'data'
DX_SHIFT=15000
def overlap(a,b,c,d):
    return max(0,min(b,d)-max(a,c))

@dataclass(frozen=True)
class Desk:
    i:int
    j:int
    @property
    def x(self):return X[self.i]
    @property
    def y(self):return Y[self.j]
    @property
    def mark(self):return REF.get((self.i,self.j),'')
    @property
    def x0(self):return self.x-200
    @property
    def x1(self):return self.x+200
    @property
    def y0(self):return self.y-300
    @property
    def y1(self):return self.y+300

@dataclass(frozen=True)
class State:
    index:int
    shift:int
    @property
    def panel(self):return (LEFT,RIGHT)[self.index]
    @property
    def sill(self):return SS+self.shift
    @property
    def head(self):return SH+self.shift
    @property
    def near(self):return (self.sill-Z)/TAN_ALT
    @property
    def far(self):return (self.head-Z)/TAN_ALT-SHADE
    @property
    def bands(self):
        if self.far<=self.near:return ()
        return tuple((max(0,a),min(W,b),max(0,self.near),min(D,self.far)) for a,b in WINDOWS)
    def pieces(self,desk):
        # Return non-degenerate intersection rectangles in model coordinates.
        out=[]
        for i,(x0,x1,y0,y1) in enumerate(self.bands):
            u,v=max(x0,desk.x0),min(x1,desk.x1)
            p,q=max(y0,desk.y0),min(y1,desk.y1)
            if v>u and q>p:out.append((i+1,u,v,p,q))
        return out
    def analysis(self,desk):
        pieces=self.pieces(desk)
        columns=[(k+1,overlap(desk.x0,desk.x1,a,b))
                 for k,(a,b) in enumerate(WINDOWS) if overlap(desk.x0,desk.x1,a,b)>0]
        # The desktop can intersect a single window width at most here.
        assert len(columns)<=1 and len(pieces)<=1
        pane,dx=columns[0] if columns else (0,0)
        dy=overlap(desk.y0,desk.y1,max(0,self.near),min(D,self.far))
        area=fsum((v-u)*(q-p) for _,u,v,p,q in pieces)
        assert isclose(area,dx*dy,abs_tol=1.e-7)
        centre=any(x0<=desk.x<=x1 and y0<=desk.y<=y1
                   for x0,x1,y0,y1 in self.bands)
        return dict(case=self.index+1,row_from_board=desk.i+1,seat_from_window=desk.j+1,
            mark=desk.mark,x_m=desk.x/1000,y_m=desk.y/1000,x_min_m=desk.x0/1000,
            x_max_m=desk.x1/1000,y_min_m=desk.y0/1000,y_max_m=desk.y1/1000,
            window_aligned_from_west=pane,x_aperture_overlap_m=dx/1000,
            y_band_overlap_before_x_test_m=dy/1000,
            sunlit_y_min_m=pieces[0][3]/1000 if pieces else '',
            sunlit_y_max_m=pieces[0][4]/1000 if pieces else '',
            sunlit_depth_m=dy/1000 if dx>0 else 0.,desk_area_m2=.24,
            sunlit_area_m2=area/1.e6,instantaneous_area_fraction=area/240000.,
            desk_sunlit=int(area>0),center_sunlit=int(centre))

DESKS=tuple(Desk(i,j) for i in range(len(X)) for j in range(len(Y)))
STATES=(State(0,0),State(1,300))
C_DESK=next(d for d in DESKS if d.mark=='C')
assert (C_DESK.y0,C_DESK.y1)==(410,1010)
assert isclose(STATES[1].near-STATES[0].near,STATES[1].far-STATES[0].far,abs_tol=1.e-9)
assert isclose(STATES[1].near-STATES[0].near,300/TAN_ALT)

def save_rows(stem,rows):
    file=DATADIR/(stem+'.csv')
    # Retain full float values. Table and drawing rounding happens downstream.
    with file.open('w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=tuple(rows[0].keys()))
        writer.writeheader();writer.writerows(rows)

def tabulate():
    desk_rows=[];by_column=[];summary=[];bands=[]
    for s in STATES:
        rows=[s.analysis(d) for d in DESKS]
        desk_rows.extend(rows)
        for i,(a,b,u,v) in enumerate(s.bands):
            bands.append(dict(case=s.index+1,window_from_west=i+1,window_x_min_m=a/1000,
                window_x_max_m=b/1000,band_y_min_m=u/1000,band_y_max_m=v/1000,
                band_depth_m=(v-u)/1000,band_area_at_desk_plane_m2=(v-u)*(b-a)/1.e6))
        for j,y in enumerate(Y):
            sub=[r for r in rows if r['seat_from_window']==j+1]
            assert len(sub)==len(X)
            by_column.append(dict(case=s.index+1,seat_from_window=j+1,
                y_m=y/1000,y_min_m=(y-300)/1000,y_max_m=(y+300)/1000,
                desk_count=len(sub),desk_sunlit_count=sum(r['desk_sunlit'] for r in sub),
                center_sunlit_count=sum(r['center_sunlit'] for r in sub),
                sunlit_rows_from_board='|'.join(str(r['row_from_board']) for r in sub if r['desk_sunlit']),
                center_rows_from_board='|'.join(str(r['row_from_board']) for r in sub if r['center_sunlit']),
                depth_in_aligned_rows_m=max(r['sunlit_depth_m'] for r in sub),
                sunlit_desk_area_m2=fsum(r['sunlit_area_m2'] for r in sub)))
        a=next(r for r in rows if r['mark']=='A')
        c=next(r for r in rows if r['mark']=='C')
        record=dict(case=s.index+1,latitude_deg=LATITUDE,declination_deg=DECLINATION,
             sun_altitude_deg=ALPHA,facade_azimuth_from_north_deg=180,sun_azimuth_from_north_deg=180,
             horizontal_profile_offset_deg=0,desk_height_m=Z/1000,
             north_depth_m=D/1000,east_width_m=W/1000,sill_m=s.sill/1000,head_m=s.head/1000,
             shade_underside_elevation_m=s.head/1000,projection_m=SHADE/1000,d0_m=s.near/1000,
             d1_m=s.far/1000,d1_minus_d0_m=(s.far-s.near)/1000,
             shift_from_original_m=(s.near-STATES[0].near)/1000,
             desk_count=len(rows),desk_sunlit_count=sum(r['desk_sunlit'] for r in rows),
             center_sunlit_count=sum(r['center_sunlit'] for r in rows),
             total_sunlit_desk_area_m2=fsum(r['sunlit_area_m2'] for r in rows),
             desk_A_window2_edge_gap_m=GAP_A/1000,desk_A_sunlit_area_m2=a['sunlit_area_m2'],
             desk_C_sunlit_depth_m=c['sunlit_depth_m'],desk_C_sunlit_area_m2=c['sunlit_area_m2'],
             desk_C_center_sunlit=c['center_sunlit'],d0_minus_desk_C_center_m=(s.near-C_DESK.y)/1000)
        assert (record['desk_sunlit_count'],record['center_sunlit_count'])==(8,6)
        assert a['sunlit_area_m2']==0 and c['center_sunlit']==1-s.index
        assert {(r['row_from_board'],r['seat_from_window']) for r in rows if r['desk_sunlit']}=={
            (i,j) for i in (2,5) for j in (1,2,3,4)}
        assert {(r['row_from_board'],r['seat_from_window']) for r in rows if r['center_sunlit']}=={
            (i,j) for i in (2,5) for j in range(1+s.index,4+s.index)}
        assert isclose(record['total_sunlit_desk_area_m2'],fsum(
            row['sunlit_desk_area_m2'] for row in by_column if row['case']==s.index+1))
        summary.append(record)
        print('Case',record['case'],'d0 / d1 / C-depth (mm)',*(round(v,6) for v in
              (s.near,s.far,1000*c['sunlit_depth_m'])),'area (m2)',round(record['total_sunlit_desk_area_m2'],9))
    # Verify the presentation against the existing section and seat datasets
    # whenever they are available. The analytical geometry itself is standalone.
    seats=DATADIR/'seat_layout.csv';sections=DATADIR/'rise.csv'
    if seats.is_file():
        with seats.open('r',encoding='utf-8-sig') as fp:existing=list(csv.DictReader(fp))
        assert {(float(q['x_m']),float(q['y_m']),q['mark']) for q in existing}=={
                (r['x_m'],r['y_m'],r['mark']) for r in desk_rows}
    if sections.is_file():
        with sections.open('r',encoding='utf-8-sig') as fp:existing=list(csv.DictReader(fp))
        assert len(existing)==2 and all(abs(float(a['winter_far_m'])-b['d1_m'])<=.00005
                                       for a,b in zip(existing,summary))
    for name,rows in [('beam',summary),('beam_bands',bands),('beam_desks',desk_rows),
                      ('beam_columns',by_column)]:
        save_rows(name,rows)


LAYER={
    'A-UNDER':'桌面高度的直射带',
    'A-LIGHT':'直射带的近界和远界',
    'A-HATCH':'课桌面受照部分',
    'A-GLAZ':'窗洞及门洞投影',
    'A-FURN':'桌椅与黑板',
    'A-CUT':'教室边界及窗间墙',
    'A-GUIDE':'挑板水平投影',
    'A-MEASURE':'局部尺寸与界线',
    'A-VIEW':'座位参照标记',
    'A-ANNO':'平面文字与指北针',
    'A-HEAD':'分图标题和定量对照',
    'A-KEY':'图例、比例与说明'}
LAYER_C='A-DESK-C'
LAYER_CH='A-HATCH-C'
LAYER_CD='A-MEASURE-C'
class Beam(Review):
    def __init__(self):
        super().__init__('beam','窗洞和水平挑板上移前后的课桌面直射范围',
          '郑州冬至真太阳正午，正南向。平面比例 1:150，C 桌局部比例 1:40。'
          '仅按几何关系投影，忽略墙厚、板厚、窗框及其他遮挡。图内尺寸以毫米表示。',height=H)
        self.current=None
        self.routes={}
    @contextmanager
    def viewport(self,s,detail=False):
        old=self.current
        self.current=(s,detail)
        try:yield
        finally:self.current=old
    def put(self,kind,*args):
        super().put(kind,*args)
        if self.current:self.routes[id(self.items[-1])]=self.current
    def emit(self):
        DEST.mkdir(parents=True,exist_ok=True)
        self.items.sort(key=lambda item:tuple(LAYER).index(item.layer))
        super().tikz()
        super().svg()
        tex=PROJECT/'figures'/'beam.tex'
        svg=DEST/'beam.svg'
        for name in (tex,svg):
            body=name.read_text('utf-8')
            body=body.replace('Literature diagram, not to scale. Source: scripts/litcad.py',
                              'Geometric projection in plan 1:150 and detail 1:40. Source: scripts/beam.py')
            for key,label in LAYER.items():
                body=body.replace(key+' '+PENS[key][0],key+' '+label)
                body=body.replace(key+' | '+PENS[key][0],key+' | '+label)
            name.write_text(body,encoding='utf-8')
        self.dxf()
    def dxf(self):
        # Model space is true 1:1 geometry. The second floor plan is offset
        # 15 000 mm in +x. Paper space contains the headings and four locked
        # viewports. Both details reuse their full-room geometry, hiding the
        # adjacent desks and chairs. Native dimensions are only visible there.
        doc=ezdxf.new('R2010',setup=True)
        doc.units=units.MM
        for k,v in [('$LASTSAVEDBY',''),('$MEASUREMENT',1),('$PSLTSCALE',0),('$LUPREC',4)]:
            doc.header[k]=v
        ms=doc.modelspace()
        for key,name in {**LAYER,LAYER_C:'C 桌轮廓',LAYER_CH:'C 桌受照部分',
                         LAYER_CD:'C 桌局部图标注','A-NOPLOT':'模型空间释义'}.items():
            lay=doc.layers.add(key,color=7,lineweight=18,plot=key!='A-NOPLOT')
            lay.description=name
        doc.layers.add('VIEWPORTS',color=8,plot=False)
        for key,ds in PAT.items():
            for prefix,k in (('LIT_',1),('MODEL_',PS)):
                seq=[round(u*k,5) for u in ds]
                doc.linetypes.add(prefix+key.upper(),pattern=[sum(seq)]+[
                    u if j%2==0 else -u for j,u in enumerate(seq)])
        for font,file in [('CN','msyh.ttc'),('CN_B','msyhbd.ttc'),
                          ('LAT','arial.ttf'),('LAT_B','arialbd.ttf')]:
            doc.styles.add('BEAM_'+font,font=file)
        doc.dimstyles.new('BEAM_40',dxfattribs={'dimtxt':73,'dimasz':42,
            'dimtxsty':'BEAM_LAT','dimtsz':27.6,'dimgap':22,'dimexo':15.2,
            'dimexe':34.8,'dimtad':1,'dimdec':0,'dimscale':1.0,'dimlfac':1.0,
            'dimlunit':2,'dimzin':8,'dimlwd':15,'dimlwe':13,'dimtix':1})
        detail_dimensions={}
        hatched=set()
        name='A4_1-150_1-40'
        doc.layouts.rename('Layout1',name)
        paper=doc.layouts.get(name)
        paper.page_setup(size=(210,297),margins=(5,5,5,5),units='mm',scale=(1,1),name='ISO_A4')
        paper.print_lineweights(True);paper.scale_lineweights(False)
        paper.plot_viewport_borders(False);paper.use_plot_styles(False)
        paper.set_plot_type(5);paper.draw_viewports_first(True)
        def sheet(u,v):
            return round(100-WIDTH/2+u,6),round(143.5+H/2-v,6)
        def position(q):
            if target is paper:return sheet(*q)
            return (round((q[0]-origin_x)*factor+shift,7),round((origin_y-q[1])*factor,7))
        # View centres are computed from the same transform as the paper plates.
        for s in STATES:
            off=s.index*DX_SHIFT
            v=paper.add_viewport(center=sheet(s.panel+PLAN_X+W/(2*PS),PLAN_Y-(D-700)/(2*PS)),
                            size=((W+180)/PS,(D+870)/PS),
                            view_center_point=(off+W/2,(D-700)/2),view_height=D+870,
                            dxfattribs={'layer':'VIEWPORTS'})
            v.dxf.flags|=VSF_LOCK_ZOOM
            v.freeze(LAYER_CD)
            detail=paper.add_viewport(center=sheet(s.panel+DET_X+SW/(2*DS),DET_Y-CROP/(2*DS)),
                            size=(SW/DS,CROP/DS),
                            view_center_point=(off+SOUTH[2]+SW/2,CROP/2),view_height=CROP,
                            dxfattribs={'layer':'VIEWPORTS'})
            detail.dxf.flags|=VSF_LOCK_ZOOM
            for key in ('A-FURN','A-HATCH','A-GLAZ','A-CUT','A-GUIDE'):
                detail.freeze(key)
            ms.add_text(('a  窗洞原位' if not s.index else 'b  窗洞与挑板上移 300 mm'),
                 height=275,dxfattribs={'style':'BEAM_CN','layer':'A-NOPLOT'}).set_placement(
                 (off+W/2,D+520),align=TextEntityAlignment.MIDDLE_CENTER)
        for mark in self.items:
            r=self.routes.get(id(mark))
            layer=mark.layer
            if r:
                s,detail=r
                if detail and layer!='A-MEASURE':continue
                target=ms
                factor=DS if detail else PS
                shift=s.index*DX_SHIFT+(SOUTH[2] if detail else 0)
                origin_x=s.panel+(DET_X if detail else PLAN_X)
                origin_y=DET_Y if detail else PLAN_Y
                if detail:layer=LAYER_CD
                if layer=='A-HATCH':
                    # A native DXF hatch stores the actual four-corner contour
                    # of every non-empty table/beam intersection. CAD users
                    # can inspect its area in model mm² independently.
                    if s.index not in hatched:
                        for desk in DESKS:
                            for pane,lo,hi,u0,u1 in s.pieces(desk):
                                h=ms.add_hatch(dxfattribs={'layer':LAYER_CH if desk==C_DESK else 'A-HATCH',
                                                          'lineweight':18})
                                h.set_pattern_fill('ANSI31',scale=132/(2**.5*3.175))
                                h.dxf.true_color=int(COL['O'],16)
                                h.pattern.lines[0].base_point=ezdxf.math.Vec2(shift,0)
                                h.paths.add_polyline_path([(lo+shift,u0),(hi+shift,u0),
                                                         (hi+shift,u1),(lo+shift,u1)],is_closed=True)
                        hatched.add(s.index)
                    continue
                if mark.title=='C 桌轮廓':layer=LAYER_C
                if mark.dim:
                    if s.index not in detail_dimensions:
                        dx=s.index*DX_SHIFT+C_DESK.x1
                        dy=max(C_DESK.y0,s.near)
                        baseline=dx+3.15*DS
                        dim=ms.add_linear_dim(base=(baseline,C_DESK.y1),
                            p1=(dx,C_DESK.y1),p2=(dx,dy),angle=90,text='<>',
                            dimstyle='BEAM_40',dxfattribs={'layer':LAYER_CD})
                        dim.render()
                        entity=dim.dimension
                        entity.dxf.text_midpoint=(baseline+1.83*DS,(C_DESK.y1+dy)/2)
                        block=doc.blocks.get(entity.dxf.geometry)
                        block.delete_all_entities()
                        detail_dimensions[s.index]=block
                    target=detail_dimensions[s.index]
            else:
                target=paper
            if mark.kind=='path':
                coords,c,w,d,closed,fill=mark.attrs
                pts=[position(q) for q in coords]
                if fill:
                    ent=target.add_hatch(color=7,dxfattribs=attrs(layer,fill,.09))
                    ent.paths.add_polyline_path(pts,is_closed=True)
                if c:
                    a=attrs(layer,c,w,d)
                    if d and target is ms:
                        # Dash vertices avoid dependence on CAD drivers applying
                        # paper-space line-type scaling to model-space paths.
                        a.pop('linetype',None)
                        segs=[]
                        dash=[v*PS for v in PAT[d]]
                        step=0;remaining=dash[step]
                        for u,v in zip(pts,pts[1:]):
                            size=dist(u,v);q=0
                            def interp(t):
                                return tuple(u[k]+(v[k]-u[k])*t/size for k in (0,1))
                            while q<size-1.e-8:
                                n=min(size-q,remaining)
                                if step%2==0:segs.append(target.add_line(interp(q),interp(q+n),dxfattribs=a))
                                remaining-=n;q+=n
                                if remaining<1.e-8:
                                    step=(step+1)%len(dash);remaining=dash[step]
                        doc.groups.new('SHADE_'+str(s.index+1),description='水平挑板投影').set_data(segs)
                    elif len(pts)==2:target.add_line(*pts,dxfattribs=a)
                    else:target.add_lwpolyline(pts,close=closed,dxfattribs=a)
            elif mark.kind=='text':
                assert target is paper or layer==LAYER_CD
                x,y,txt,fs,anchor,c,bold,rot=mark.attrs
                style='BEAM_'+('CN' if has_han(txt) else 'LAT')+('_B' if bold else '')
                align={'west':TextEntityAlignment.MIDDLE_LEFT,'center':TextEntityAlignment.MIDDLE_CENTER,
                       'east':TextEntityAlignment.MIDDLE_RIGHT}[anchor]
                a=attrs(layer,c,.15);a['style']=style
                mult=1 if target is paper else DS
                obj=target.add_text(txt,height=round(mult*fs*BP*(.748 if has_han(txt) else .716),5),
                                    rotation=rot,dxfattribs=a)
                obj.set_placement(position((x,y)),align=align)
            elif mark.kind=='circle':
                assert target is paper
                x,y,r,c,w,fill=mark.attrs
                if fill:
                    hatch=target.add_hatch(color=7,dxfattribs=attrs(layer,fill,.09))
                    hatch.paths.add_edge_path().add_arc(position((x,y)),r,0,360)
                if c:target.add_circle(position((x,y)),r,dxfattribs=attrs(layer,c,w))
        ms.dxf.extmin=(-100,-825,0)
        ms.dxf.extmax=(DX_SHIFT+W+100,D+850,0)
        doc.set_modelspace_vport(height=18300,center=((DX_SHIFT+W)/2,D/2))
        path=DEST/'beam.dxf'
        doc.saveas(path)
        verify=ezdxf.readfile(path)
        audit=verify.audit()
        assert not (audit.errors or audit.fixes),[(a.code,a.message) for a in audit.errors+audit.fixes]
        paper=verify.layouts.get(name)
        views=[v for v in paper.viewports() if v.dxf.id>1]
        assert sorted(round(v.dxf.view_height/v.dxf.height) for v in views)==[40,40,150,150]
        assert all(v.dxf.flags & VSF_LOCK_ZOOM for v in views)
        labels=Counter(q.dxf.text for q in paper.query('TEXT'))
        labels.update(q.dxf.text for q in verify.modelspace().query('TEXT') if q.dxf.layer==LAYER_CD)
        dimensions=list(verify.modelspace().query('DIMENSION'))
        assert len(dimensions)==2
        for dim,s in zip(dimensions,STATES):
            assert abs(dim.get_measurement()-s.analysis(C_DESK)['sunlit_depth_m']*1000)<1.e-6
            labels.update(t.dxf.text for t in dim.virtual_entities() if t.dxftype()=='TEXT')
        assert len([h for h in verify.modelspace().query('HATCH') if not h.dxf.solid_fill])==16
        assert labels==Counter(m.attrs[2] for m in self.items if m.kind=='text')
        assert len([e for e in verify.modelspace().query('LWPOLYLINE') if e.dxf.layer==LAYER_C])==2
        print('beam',len(self.items),'ink items,',len(verify.modelspace()),'model entities,',
              len(views),'viewports',WIDTH,'x',self.h,'mm')


@dataclass(frozen=True)
class Map:
    state:State
    detail:bool=False
    @property
    def scale(self):return DS if self.detail else PS
    def x(self,u):
        return self.state.panel+(DET_X+(u-SOUTH[2])/DS if self.detail else PLAN_X+u/PS)
    def y(self,v):
        return (DET_Y if self.detail else PLAN_Y)-v/self.scale
    def at(self,u,v):return self.x(u),self.y(v)

def sunlight(p,s,g):
    for i,(a,b,u,v) in enumerate(s.bands):
        if g.detail and i!=2:continue
        top=min(v,CROP if g.detail else D)
        with p.group('A-UNDER',f'第 {i+1} 窗投影'):
            p.rect(g.x(a),g.y(top),g.x(b),g.y(u),'',.10,fill='J')
        with p.group('A-LIGHT',f'第 {i+1} 窗直射带边界'):
            p.line(g.x(a),g.y(u),g.x(b),g.y(u),'O',.214)
            if top==v:p.line(g.x(a),g.y(v),g.x(b),g.y(v),'O',.214)
            # Continuous lateral limits are the true projections of the jambs.
            for xx in (a,b):
                p.line(g.x(xx),g.y(u),g.x(xx),g.y(top),'T',.105)

def hatch_patch(p,g,a,b,u,v):
    # One clipping operation in actual model mm. The same strokes therefore
    # coincide exactly in the 1:150 plan and the 1:40 window detail.
    step=132.
    for j in range(ceil((a-v)/step),1+floor((b-u)/step)):
        k=j*step
        xx0,xx1=max(a,k+u),min(b,k+v)
        if xx1-xx0>3.0:
            p.line(*g.at(xx0,xx0-k),*g.at(xx1,xx1-k),'O',.19)

def furniture(p,s,g):
    for desk in DESKS:
        if g.detail and desk!=C_DESK:continue
        name='C 桌' if desk==C_DESK else f'第{desk.i+1}排第{desk.j+1}列'
        with p.group('A-HATCH',name+'受照部分'):
            for pane,a,b,u,v in s.pieces(desk):
                hatch_patch(p,g,a,b,u,v)
        with p.group('A-FURN',name+'轮廓'):
            p.rect(g.x(desk.x0),g.y(desk.y1),g.x(desk.x1),g.y(desk.y0),'K',
                   .245 if desk==C_DESK else (.228 if desk.mark=='A' else .171))
        if not g.detail:
            with p.group('A-FURN',name+'座椅'):
                def chair(u,v):return g.at(desk.x+u,desk.y+v)
                p.path([chair(535,-170),chair(298,-170),chair(255,-124),
                        chair(255,124),chair(298,170),chair(535,170)],'G',.129)
                p.path([chair(503,-177),chair(559,-135),chair(559,135),
                        chair(503,177)],'G',.234)
                p.line(*chair(490,-125),*chair(490,125),'T',.11)

def shell(p,g):
    with p.group('A-CUT','教室净边界'):
        for x in (0,W):p.line(*g.at(x,0),*g.at(x,D),'K',.45)
        for a,b in zip([0]+[u+SW for u in SOUTH],list(SOUTH)+[W]):
            p.line(*g.at(a,0),*g.at(b,0),'K',.56)
        for a,b in zip([0,DOORS[0]+DW]+[u+NW for u in NORTH]+[DOORS[1]+DW],
                       [DOORS[0]]+list(NORTH)+[DOORS[1],W]):
            p.line(*g.at(a,D),*g.at(b,D),'K',.42)
    with p.group('A-GLAZ','窗洞及门洞'):
        for a in SOUTH:
            p.line(*g.at(a,0),*g.at(a+SW,0),'B',.248)
            for xx in (a,a+SW):
                p.line(*g.at(xx,-58),*g.at(xx,58),'K',.171)
        for a in NORTH:
            p.line(*g.at(a,D),*g.at(a+NW,D),'G',.164)
            p.line(*g.at(a,D-51),*g.at(a+NW,D-51),'T',.107)
            p.line(*g.at(a+NW/2,D-65),*g.at(a+NW/2,D+13),'K',.182)
        for a in DOORS:p.line(*g.at(a,D),*g.at(a+DW,D),'T',.122)
    with p.group('A-FURN','西墙黑板'):
        p.line(*g.at(62,1700),*g.at(62,5900),'K',.456)
    with p.group('A-GUIDE','出挑 600 mm'):
        p.path([g.at(0,0),g.at(0,-SHADE),g.at(W,-SHADE),g.at(W,0)],'G',.153,'dash')

def scale_bar(p,x,y):
    with p.group('A-KEY','平面图示比例尺'):
        p.label(x,y,'1:150',7.27,'west','I')
        x+=10.17
        a=1000/PS
        for i in range(3):
            p.rect(x+a*i,y-.45,x+a*(i+1),y+.45,'K',.14,fill='K' if i!=1 else '')
        for i in range(4):
            u=x+a*i
            p.line(u,y-.70,u,y+.68,'K',.14)
            p.label(u,y-2.10,str(i),6.75)
        p.label(x+3*a+1.55,y-2.10,'m',6.85,'west')

def plan(p,s):
    g=Map(s)
    x=s.panel
    title='窗洞原位' if not s.index else '窗洞与挑板上移 300'
    p.head(x,0,'ab'[s.index],title,f'窗台 {s.sill}，窗头 {s.head}')
    with p.viewport(s):
        sunlight(p,s,g)
        furniture(p,s,g)
        shell(p,g)
    with p.group('A-ANNO','教室参照方向'):
        p.label(g.x(400),g.y(4410),'黑板',6.93,c='G',rot=90)
        p.label(g.x(1590),g.y(6550),'室内净尺寸',7.04,c='G')
        p.label(g.x(1590),g.y(5890),f'{W}×{D}',7.46,c='I')
        p.label(x+67.18,11.33,'北',7.18,c='K')
        p.arrow((x+67.18,23.03),(x+67.18,13.83),'K',.168,2.02)
    with p.group('A-MEASURE','直射近界与远界'):
        for v,text in ((s.near,'近界'),(s.far,'远界')):
            y=g.y(v)
            p.label(x+2.81,y,text,7.15,c='O')
            p.line(x+5.80,y,g.x(SOUTH[0]),y,'O',.128,'fine')
    with p.group('A-VIEW','A、C 桌下缘索引'):
        for d in DESKS:
            if d.mark not in ('A','C'):continue
            u,v=g.at(d.x,d.y0)
            p.line(u,v,u,64.36,'B',.173)
            p.label(u,66.34,d.mark,8.37,c='B',bold=True)
    scale_bar(p,x+.44,66.80)
    with p.group('A-HEAD','图面分隔'):
        p.line(x,69.19,x+PANEL,69.19,'L',.14)

def local_detail(p,s):
    g=Map(s,True)
    x=s.panel
    with p.viewport(s,True):
        sunlight(p,s,g)
        furniture(p,s,g)
    d=C_DESK
    y0,y1=g.y(d.y0),g.y(d.y1)
    stop=g.y(max(s.near,d.y0))
    lit_length=s.analysis(d)['sunlit_depth_m']*1000
    assert abs((stop-y1)*DS-lit_length)<1.e-7
    l,r=g.x(SOUTH[2]),g.x(SOUTH[2]+SW)
    a,b=g.x(d.x0),g.x(d.x1)
    with p.group('A-HEAD','C 桌局部图标题'):
        p.label(l,72.67,'C 桌局部平面',7.82,'west','I',True)
        p.label(r,72.67,'1:40',7.40,'east','G')
    with p.group('A-GLAZ','第三窗洞口投影'):
        p.line(l,DET_Y,r,DET_Y,'B',.25)
        for u in (l,r):
            p.line(u,DET_Y-.75,u,DET_Y+.70,'K',.21)
        p.line(l-.73,DET_Y,l,DET_Y,'K',.47)
        p.line(r,DET_Y,r+.73,DET_Y,'K',.47)
    with p.viewport(s,True),p.group('A-MEASURE','C 桌与直射带相交的进深'):
        p.label((l+r)/2,100.20,'第三窗',7.17,c='B')
        # These two figures are absolute distances from the window, not
        # independent dimension chains or inferred sensor heights.
        for yy,value in ((y0,d.y0),(y1,d.y1)):
            p.line(l+.86,yy,a-.44,yy,'G',.117)
            p.label((l+a)/2,yy-1.48,str(value),7.0,c='G')
        center=g.at(d.x,d.y)
        elbow=(a-.74,center[1]+1.77)
        p.line(l+.58,elbow[1],*elbow,'B',.139)
        p.arrow(elbow,center,'B',.176,1.31)
        p.label((l+a)/2,elbow[1]+1.47,'桌心 710',6.82,c='B')
        p.dim=s.index+1
        at=b+3.15
        p.line(at,y1,at,stop,'K',.15)
        for yy in (y1,stop):
            p.line(b+.38,yy,at+.87,yy,'K',.133)
            p.line(at-.72,yy+.72,at+.72,yy-.72,'K',.282)
        p.label(at+1.83,(y1+stop)/2,str(round(lit_length)),7.29,c='K',rot=90)
        p.dim=0
        p.label(r-3.66,g.y(s.near)-1.67,'近界',7.06,c='O')
    with p.group('A-HEAD','直射带及 C 桌进深'):
        a,b=x+.52,x+28.73
        p.label(a,72.67,'进深方向尺寸',7.75,'west','I',True)
        p.label(b,72.67,'mm',7.40,'east','G')
        p.line(a,75.38,b,75.38,'L',.12)
        p.line(a,84.03,b,84.03,'L',.092)
        p.line(a,92.57,b,92.57,'G',.15)
        for i,(label,value) in enumerate([('近界距窗',s.near),('远界距窗',s.far),
                                          ('C 桌受照进深',lit_length)]):
            v=(79.78,88.04,97.56)[i]
            p.label(a,v,label,7.54,'west','I',i==2)
            p.label(b,v,str(round(value)),8.24,'east','O' if i==2 else 'I',i==2)

def key(p):
    with p.group('A-KEY','图例'):
        y=108.53
        p.line(.64,105.08,144.96,105.08,'L',.14)
        p.rect(1.11,y-1.12,8.47,y+1.12,'',.10,fill='J')
        for v in (y-1.12,y+1.12):p.line(1.11,v,8.47,v,'O',.16)
        p.label(10.42,y,'桌面高度的直射带',7.36,'west','G')
        a,b=40.30,47.42
        p.rect(a,y-1.17,b,y+1.17,'K',.173,fill='J')
        for i in range(1,8):
            u=a+i*.90
            lo=max(a,u-1.17);hi=min(b,u+1.17)
            p.line(lo,y+u-lo,hi,y+u-hi,'O',.17)
        p.label(49.47,y,'桌面受照部分',7.36,'west','G')
        p.line(79.01,y,87.42,y,'G',.17,'dash')
        p.label(89.42,y,'挑板投影',7.36,'west','G')
        p.label(144.61,y,'尺寸单位 mm',7.36,'east','G')
        p.label(WIDTH/2,113.8,'A 桌位于窗间墙后，西缘距第二窗东缘 5 mm。C 桌正对第三窗，窗洞上移后桌心落在直射带外。',7.46,c='I')

def build():
    tabulate()
    p=Beam()
    for s in STATES:
        plan(p,s);local_detail(p,s)
    key(p)
    p.emit()

if __name__=='__main__':build()
