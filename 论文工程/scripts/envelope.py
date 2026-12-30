"""Published weather summaries and analytical aperture / shade studies."""
from ink import *

def climate():
 f=Fig('climate',64.8)
 with (DATA/'climate.csv').open(encoding='utf-8-sig') as stream:tab=list(csv.DictReader(stream))
 for j,(title,col,yl,yh,yt) in enumerate([
   (r'月平均干球温度（\(^\circ\mathrm{C}\)）','T_mean_C',-5,30,[-5,0,5,10,15,20,25,30]),
   (r'月内日均水平面总辐照量（\(\mathrm{kWh/m^2}\)）','GHI_daily_mean_kWh_m2_day',0,6,[0,1,2,3,4,5,6])]):
    a=.65+74.8*j
    f.head(a,2.1,'ab'[j],title,69.3)
    m=(7,6)[j]
    # Highlight only the peak month. Its value is labelled for each station.
    axis_x=a+7.80
    dx=60/11.50
    p0=axis_x+(m-.75)*dx
    f.box(p0-.5*dx,12.45,dx,35.0,'SkyLite!52!white')
    X,Y=f.axis(axis_x,12.45,60,35.0,.75,12.25,yl,yh,range(1,13),yt,7.55)
    for boundary in [3.5,6.5,9.5]: f.vl(X(boundary),12.45,47.45,'Hair!60!white',.28,'densely dotted')
    # Line style plus open square versus solid round markers.
    ss=[]
    for station,c,op in [('Zhengzhou','Sky',''),('Anyang','Sun','dash pattern=on 1.25mm off .85mm')]:
        vals=[float(row[col]) for row in tab if row['station']==station]
        assert len(vals)==12
        pts=[(X(i+1),Y(v)) for i,v in enumerate(vals)]
        f.line(pts,c,1.18 if not op else .99,op)
        ss.append((vals,pts))
    for x,y in ss[1][1]:
        f.box(x-1.00,y-1.00,2.00,2.00,'white','Sun',.74)
    for x,y in ss[0][1]:
        f.circ((x,y),.79,'Sky','white',.18)
    x=X(m)
    f.vl(x,ss[1][1][m-1][1]+1.54,47.45,'Sky',.41,'densely dotted')
    f.text(x,8.96,f'{m} 月',7.85,c='Sky',bold=True)
    for r,(pre,c) in enumerate([('郑州','Sky'),('安阳','Sun')]):
        txt=pre+' '+format(ss[r][0][m-1],'.1f' if j==0 else '.2f')
        xx=x+(-1 if r==0 else 1)*14.4
        f.text(xx,8.97,txt,7.88,c=c,bold=True)
    f.text(a+68.3,55.35,'月份',7.4,'east','Muted')
    f.hl(57.88,a,a+69.3,'Hair',.36)
 f.legend(8.45,61.76,'Sky','郑州   570830','line',8.24)
 f.legend(48.55,61.76,'Sun','安阳   538980','dash',8.24)
 f.box(94.8,60.02,4.48,3.26,'SkyLite')
 f.vl(97.04,60.02,63.28,'Sky',.42,'densely dotted')
 f.text(101,61.78,'两站峰值月份',7.95,'west','Muted')
 f.save()

def solar():
 f=Fig('sun',98.8)
 lat=34.71667
 top=3.0;desk=.75;lower=.90;dep=.60
 f.head(.5,2.2,'a','遮阳板外缘与桌面直射边界',144.5)
 data=[]
 for i,(delta,t) in enumerate([(23.44,'夏至'),(0,'春、秋分'),(-23.44,'冬至')]):
    a=1.3+49.7*i
    angle=90-lat+delta;phi=radians(angle)
    d=max(0,(top-desk)/tan(phi)-dep);sh=min(top-lower,dep*tan(phi))
    din=(lower-desk)/tan(phi)
    data.append([t,delta,round(angle,4),dep,round(sh,4),round(din,4),round(d,4),int(d>din)])
    f.text(a,10.1,t,8.45,'west','Ink',True)
    f.text(a+43.2,10.1,r'\(\alpha='+f'{angle:.1f}'+r'^\circ\)',8.4,'east','Muted')
    f.hl(13.4,a,a+43.2,'Pale',.43)
    scale=6.1
    def p(y,h):return a+12+y*scale,40.7-h*scale
    def wall(y1,z1,y2,z2,c):
        u,v=p(y1,z2)
        f.box(u,v,(y2-y1)*scale,(z2-z1)*scale,c)
    # Highlights are the geometric footprint of a parallel ray bundle, not irradiance.
    wall(0,0,5.,3.6,'Fog')
    if d>din:
        f.poly([p(0,top-sh),p(d,desk),p(din,desk),p(0,lower)],'SunLite')
        for q in (.25,.5,.75):
            f.seg(p(0,lower+q*(top-sh-lower)),p(din+q*(d-din),desk),'Sun!50!white',.27)
        f.seg(p(din,desk),p(d,desk),'Sun',1.7)
        f.seg(p(0,lower),p(din,desk),'Sun',.45)
    wall(-.10,0,.10,lower,'Ink');wall(-.10,top,.1,3.60,'Ink')
    wall(-.1,-.13,5.,0,'Ink');wall(-.10,3.60,5.,3.73,'Ink')
    f.seg(p(0,lower),p(0,top),'Sky',.77)
    f.seg(p(.075,lower),p(.075,top),'Sky',.23)
    for hh in (lower,top):wall(-.085,hh-.035,.145,hh+.035,'Ink')
    wall(0,3.32,.36,3.60,'Ink')
    wall(.10,0,.35,.08,'Hair')

    f.seg(p(0,top),p(0,top-sh),'Muted',1.6)
    wall(-dep,top,0,top+.105,'Ink')
    f.seg(p(.13,desk),p(5.,desk),'Sky',.53,'dash pattern=on .9mm off .65mm')
    run=min(1.22,1.50/tan(phi))
    f.arrow(p(-dep-run,top+run*tan(phi)),p(-dep,top),'Sun',.79,size=1.6)
    f.seg(p(-dep,top),p(max(-dep,min(d,5)) if d>0 else -.11, desk if d>0 else top-(dep-.11)*tan(phi)),'Sun',.7)
    for k in [1.0,2.7,4.4]:
        wall(k-.32,desk-.064,k+.32,desk,'Muted')
        for off in (-.23,.23):f.seg(p(k+off,.03),p(k+off,desk-.06),'Muted',.34)
        f.seg(p(k-.27,.08),p(k+.27,.08),'Muted',.3)
        f.seg(p(k-.29,.51),p(k+.29,.51),'Hair',.28)
    # A baseline projection ties the sight ray to the dimension below.
    if d>din:
        f.seg(p(d,desk),p(d,0),'Sun',.52,'densely dashed')
        f.circ(p(d,desk),.70,'Sun','white',.27)
        f.circ(p(din,desk),.57,'white','Sun',.4)
    f.circ(p(-dep,top),.55,'Sun','white',.26)
    if d>din:
        f.dim(p(0,0),p(d,0),f'{d:.2f} m',4.13,7.8,'Sun')
    else:
        f.text(a+22,44.8,'窗洞全部遮蔽',7.75,c='Sun')
    if i<2:f.vl(a+46.4,8.6,46.25,'Pale',.63)
 f.head(.5,53.25,'b','遮阳板出挑对桌面直射最远点的影响',92.9)
 f.box(8+82.6*.50-1.65,62.1,3.3,27.3,'SkyLite!55!white')
 X,Y=f.axis(8,62.1,82.6,27.3,0,1.2,0,4,[0,.2,.4,.6,.8,1,1.2],[0,1,2,3,4],7.55)
 f.text(8,59.5,r'远界位置 \(d_1\)（m）',7.55,'west','Muted')
 f.text(90.7,97.1,r'出挑 \(P\)（m）',7.75,'east','Muted')
 for row,c,style in zip(data,['Sea','Sky','Sun'],['dotted','dashed','']):
    a=radians(row[2])
    pts=[(X(t/100),Y((top-desk)/tan(a)-t/100 if t/100 < (top-lower)/tan(a) else 0.0)) for t in range(121)]
    f.line(pts,c,1.0,style)
    f.circ(pts[60],1.09,c,'white',.36)
    if row[-1]:
        f.text(X(.6)+2.85,pts[60][1]-2.72,format(row[6],'.2f')+' m',7.6,'west',c,True,'fill=white,inner sep=.21mm')
 f.vl(X(.60),Y(0),Y(4),'Muted',.38,'densely dashed')
 f.text(X(.60),59.6,r'\(P=0.60\ \mathrm m\)',7.65,c='Ink')
 f.text(98,53.25,'剖面条件',8.6,'west','Ink',True)
 f.hl(56.73,98,144.6,'Hair',.38)
 for idx in (0,2,4):f.box(97.45,59.55+idx*5.1,47.6,5.1,'Fog')
 for k,(n,v) in enumerate([('纬度',r'\(34.72^\circ\mathrm{N}\)'),('窗上缘','3.00 m'),('窗台','0.90 m'),('桌面','0.75 m'),('图 a 出挑','0.60 m')]):
    f.text(98,62+k*5.1,n,7.95,'west','Muted')
    f.text(144.25,62+k*5.1,v,7.95,'east','Ink')
 f.hl(85.7,98,144.6)
 for i,(t,c,st) in enumerate([('夏至','Sea','dotted'),('二分','Sky','dashed'),('冬至','Sun','')]):
    x=97+i*16.25
    f.seg((x,92.3),(x+5.5,92.3),c,1.02,st)
    f.text(x+7.1,92.4,t,7.7,'west')
 f.save()
 store_data('solar',['season','declination_deg','sun_altitude_deg','projection_m','shade_height_m','desk_near_m','desk_far_index_m','beam_on_desk'],data)

def opening():
 f=Fig('aperture',95.2)
 f.head(.5,2.4,'a','同一房间中的两种面积基准',62.3)
 f.head(68,2.4,'b','仅计主采光侧窗洞时的面积比',77)
 # Ratio study, upper bound with wwr = 0.30
 g=5.55;x=7.4;y=33.3
 f.text(x,10.2,'主采光立面',8.1,'west','Ink',True)
 f.hatchrect(x,y-3.6*g,8.7*g,3.6*g,'Fog','Hair!72!white',2.15)
 f.hl(y+.39,x-.65,x+8.7*g+.65,'Ink',.65)
 f.hl(y-3.60*g-.27,x-.47,x+8.7*g+.47,'Ink',.6)
 for xx in (0.0,2.9,5.8,8.7):
    f.vl(x+xx*g,y-3.60*g-.85,y+.86,'Muted',.34,'densely dotted')
 f.box(x,y-3.6*g,8.7*g,3.6*g,'none','Ink',.6)
 for xo in [.725,3.625,6.525]:
    f.box(x+xo*g,y-3.0*g,1.45*g,2.1*g,'SkyLite','Sky',.62)
    f.box(x+xo*g+.37,y-3.0*g+.37,1.45*g-.74,2.1*g-.74,'none','Sky',.24)
    f.hl(y-.9*g+.21,x+xo*g-.35,x+(xo+1.45)*g+.35,'Ink',.54)
    f.vl(x+(xo+.725)*g,y-3.0*g,y-.9*g,'Sky',.45)
    f.hl(y-2.53*g,x+xo*g,x+(xo+1.45)*g,'Sky',.42)
 f.dim((x,y),(x,y-3.6*g),'3.60',-4.2,7.75)
 f.dim((x,y),(x+8.7*g,y),'8.70',4.1,7.75)
 f.text(31.6,43.3,r'窗洞面积 \(9.135\ \mathrm{m^2}\)',8.25,c='Sky',bold=True)
 f.text(31.6,48.3,r'窗墙比 \(9.135 / 31.32 = 29.17\%\)',8.25,c='Ink')
 q=x+3.6; s=4.6;v=87
 f.box(q,v-7.6*s,8.70*s,7.6*s,'SeaLite!61!white','Ink',1.08)
 for j in range(1,8):
    f.hl(v-j*7.6*s/8,q+.25,q+8.70*s-.25,'Sea!25!white',.22)
 for j in range(1,10):
    f.vl(q+j*8.70*s/10,v-7.6*s+.26,v-.22,'Sea!25!white',.22)
 f.box(q+4.35*s-13.8,v-3.83*s-5.68,27.6,11.36,'white','none')
 for xo in (1.78,3.60,5.42):
    f.hl(v-7.6*s,q+xo*s,q+(xo+1.5)*s,'white',.68)
 for xo in (.30,7.50):
    f.hl(v-7.6*s,q+xo*s,q+(xo+.90)*s,'white',1.28)
    f.vl(q+xo*s,v-7.6*s,v-6.70*s,'Muted',.38)
    f.line(arcpoints((q+xo*s,v-7.6*s),.9*s,0,90,12),'Hair',.3)
 f.vl(q+.54,v-5.9*s,v-1.7*s,'Ink',.75)
 f.dim((q,v),(q,v-7.6*s),'7.60',-4.15,7.75)
 f.dim((q,v),(q+8.70*s,v),'8.70',4.02,7.75)
 f.text(q+4.35*s,v-4.5*s,r'地面 \(66.12\ \mathrm{m^2}\)',8.2,c='Sea',bold=True)
 f.text(q+4.35*s,v-3.14*s,r'窗地比 \(13.82\%\)',8.2,c='Ink')
 for xo in [.725,3.625,6.525]:
    f.hl(v,q+xo*s,q+(xo+1.45)*s,'Sky',1.9)
 f.text(61.4,92.7,'m',7.6,'east','Muted')
 # x=depth; y=window-wall ratio required to reach 20% window-to-floor ratio
 X,Y=f.axis(77.8,16,64.1,54.6,6.8,9,20,60,[6.8,7.2,7.6,8,8.4,9],[20,30,40,50,60],7.55)
 f.text(68.3,10.7,r'所需窗墙比（\(\%\)）',8.2,'west','Muted')
 f.text(142.4,78.9,r'进深 \(D\)（m）',7.85,'east','Muted')

 f.vl(X(7.6),Y(30),Y(42.22),'Sky',.55,'densely dashed')
 f.hl(Y(42.22),X(6.8),X(7.6),'Sky',.55,'densely dashed')
 f.hl(Y(30),X(6.8),X(9),'Muted',.7,'densely dashed')
 f.text(X(7.90),Y(24.85),r'参照线  窗墙比 \(30\%\)',7.8,c='Ink')
 for h,c,ls in [(3.0,'Sun','dashed'),(3.6,'Sky',''),(4.2,'Sea','dotted')]:
    f.seg((X(6.8),Y(20*6.8/h)),(X(9),Y(20*9/h)),c,1.1,ls)
    for dd in [6.8,7.2,7.6,8.,8.4,9.]:
        xx,yy=X(dd),Y(20*dd/h)
        if h==3.6:f.circ((xx,yy),.80,c,'white',.26)
        elif h==3.0:f.box(xx-.70,yy-.70,1.40,1.40,'white',c,.55)
        else:f.poly([(xx,yy-.95),(xx+.9,yy+.68),(xx-.9,yy+.68)],'white',c,.5)
    dx=8.34
    f.text(X(dx),Y(20*dx/h)-3.33,r'\(H_{\mathrm f}='+str(h)+r'\ \mathrm{m}\)',7.7,'center',c,op='fill=white,inner sep=.32mm,rotate='+fmt(degrees(atan((20/h)*54.6/40/(64.1/2.2)))))
 f.circ((X(7.6),Y(20*7.6/3.6)),1.83,'white','Sky',.66)
 f.circ((X(7.6),Y(20*7.6/3.6)),1.05,'Sky','white',.24)
 f.line([(X(7.6),Y(20*7.6/3.6)),(X(7.34),Y(50)),(X(6.9),Y(50))],'Sky',.47)
 f.text(X(6.88),Y(52.9),r'\(42.22\%\)',7.95,'west','Sky',True)
 f.vl(65.4,7.7,92.4,'Pale',.6)
 f.text(68,85,r'基准窗地面积比为 \(1{:}5\)。',7.9,'west')
 f.text(68,90.8,'三条线分别对应三种墙面计算高度。',7.9,'west')
 f.save()
 store_data('area_bound',['depth_m','wall_height_m','wwr_for_WFR20_pct','WFR_wwr30_pct'],
 [[d,h,round(20*d/h,4),round(30*h/d,4)] for h in (3.0,3.6,4.2) for d in (6.8,7.2,7.6,8,8.4,9)])

if __name__=='__main__':
    climate();solar();opening()
