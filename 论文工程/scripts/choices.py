"""Analytical design examples. No optimisation data or school measurements."""
from ink import *

def lhs():
 f=Fig('lhs',81.9)
 n=8;order=[2,7,4,1,6,0,5,3]
 sets=[]
 for i,j in enumerate(order):
    u=(i+.5)/n;v=(j+.5)/n;s=.9+.4*u;h=1.4+1.5*v
    c=1.4+v*(3.3-s-1.4)
    sets.append([i+1,u,v,round(s,5),round(h,5),int(s+h<=3.3),round(c,6)])
 store_data('lhs_example',['id','u','v','sill_m','raw_height_m','valid','conditional_height_m'],sets)
 for i,t in enumerate(['独立分层后检验窗头高度','先限定可用净高再生成窗洞']):
    a=.7+74.6*i
    f.head(a,2.25,'ab'[i],t,69.4)
    x=a+9.0;y=14.0
    f.text(x,10,r'窗洞高 \(h_{\mathrm w}\)（m）',7.8,'west','Muted')
    X,Y=f.axis(x,y,57,43,.9,1.3,1.4,2.9,[.9,1,1.1,1.2,1.3],[1.4,1.7,2,2.3,2.6,2.9],7.45)
    f.poly([(X(.9),Y(2.4)),(X(1.3),Y(2.0)),(X(1.3),Y(2.9)),(X(.9),Y(2.9))],'ClayLite','none',op='fill opacity=.65')
    f.text(X(.924),Y(2.703),'窗头越界区',7.51,'west','Clay',True)
    # Independent and conditional strata are read against the same metric axes.
    for l in range(1,8):
        f.vl(X(.9+l/20),Y(1.4),Y(2.9),'Hair',.30,'densely dotted')
        f.seg((X(.9),Y(1.4+l*(1 if i else 1.5)/n)),(X(1.3),Y(1.4+l*(.6 if i else 1.5)/n)),'Hair',.33,'densely dotted')
    f.seg((X(.9),Y(2.4)),(X(1.3),Y(2)),'Ink',.73)
    for j,u,v,s,h,ok,c in sets:
        xx,yy=X(s),Y(c if i else h)
        # The same sample identifier on both panels traces its change in height.
        side=-1 if j==8 else 1
        label_offset=1.38 if (i and j==2) or (not i and j==3) else -1.45 if not i and j==8 else -.63
        f.text(xx+side*1.62,yy+label_offset,str(j),7.15,
               'west' if side>0 else 'east','Ink',False,'fill=white,inner sep=.13mm')
        if ok or i:f.circ((xx,yy),1.06,'Sea','white',.42)
        else:
            for sign in (1,-1):f.seg((xx-.90,yy-.90*sign),(xx+.90,yy+.90*sign),'Clay',.94)
    f.text(X(1.3),64.87,r'窗台高 \(z_{\mathrm s}\)（m）',7.9,'east','Muted')
    f.text(a+9.0,69.8,['可用组合 4 组','可用组合 8 组'][i],8.1,'west','Ink',True)
    for j,_,_,_,_,ok,_ in sets:
        xx=a+33.77+(j-1)*4.25
        f.hl(71.87,xx-1.63,xx+1.63,'Sea' if ok or i else 'Clay',.85)
        f.text(xx,69.15,str(j),7.55,c='Sea' if ok or i else 'Clay',bold=True)
        if not (ok or i):f.seg((xx-1.36,70.32),(xx+1.36,68.02),'Clay',.57)
 f.vl(72.79,1.4,71.85,'Hair',.32)
 f.hl(74,.7,144.5)
 f.dot((3,78.4),1.05,'Sea')
 f.text(6.1,78.4,'可用组合',7.9,'west')
 for s in [-1,1]:f.seg((35,78.4-s),(37,78.4+s),'Clay',1.0)
 f.text(39.8,78.4,'窗头越界',7.9,'west')
 f.hl(78.5,70.4,78.4,'Ink',.73)
 f.text(80.7,78.4,r'约束边界  \(z_{\mathrm s}+h_{\mathrm w}=3.30\,\mathrm{m}\)',7.9,'west')
 f.save()

def twins():
 # Visible angle to a window in a right section at a fixed eye height.
 f=Fig('twins',89)
 dist=5.50;eye=1.15;w=2.1
 states=[(.9,3.),(1.2,3.3)]
 rows=[]
 for i,(a,b) in enumerate(states):
    offset=73.9*i
    f.head(offset+.7,2.1,'ab'[i],['低窗台与较低窗头','整体上移 300 mm'][i],69.8)
    x=offset+9.8;y=44.4;q=7.38
    def p(s,z):return x+s*q,y-z*q
    def box(s,z,v,g,c):f.box(*p(s,z+g),v*q,g*q,c)
    # Profile with two lines of sight. Secondary rays retained for scale.
    bt=degrees(atan2(b-eye,dist));ab=degrees(atan2(a-eye,dist))
    rows.append([i+1,a,b,round(bt,4),round(ab,4),round(bt-ab,4),round((b-.75)/tan(radians(31.84333))-.6,4)])
    # Parallel rays from sill and overhang delimit the band at desk height.
    near=(a-.75)/tan(radians(31.84333))
    far=(b-.75)/tan(radians(31.84333))-.6
    f.poly([p(dist,eye),p(0,a),p(0,b)],'SkyLite')
    f.poly([p(dist,eye),p(0,eye),p(0,max(a,eye))],'SunLite')
    f.seg(p(.1,.75),p(7.49,.75),'Muted',.34,'densely dotted')
    for z in [a,b]:f.seg(p(dist,eye),p(0,z),'Sky',.69)
    f.seg(p(-.95,eye),p(dist+.43,eye),'Muted',.5,'densely dashed')
    f.line(arcpoints(p(dist,eye),q*2.0,180,180+bt,20),'Sun',.77)
    f.text(*p(2.93,eye+.405),r'\('+f'{bt:.1f}'+r'^\circ\)',7.7,c='Sun',op='fill=white,inner sep=.27mm')
    box(-.11,-.16,7.82,.16,'Ink');box(-.11,3.60,7.82,.16,'Ink')
    box(-.11,0,.22,a,'Ink');box(-.11,b,.22,3.6-b,'Ink')
    box(-.60,b,.60,.11,'Ink');box(7.49,0,.22,3.60,'Ink')
    # Slab line, exposed reveal, frame, ventilation sash and ceiling detail.
    for z in [-.039,.039]:f.seg(p(z,a),p(z,b),'Sky',.52)
    for h in (a,a+.69*(b-a),b):
        box(-.086,h-.037,.172,.074,'Ink')
    f.seg(p(-.15,a+.006),p(.15,a+.006),'Ink',.5)
    for z in [.087,3.52]:f.seg(p(.12,z),p(7.49,z),'Muted',.36)
    f.seg(p(-.60,b-.085),p(-.60,b+.19),'Ink',.47)
    f.circ(p(dist,eye),1.42,'white','Ink',.42)
    f.dot(p(dist,eye),.95,'Ink')
    for u in [1.0,2.76,4.86,6.5]:
        box(u-.30,.70,.60,.05,'Muted')
        f.seg(p(u,.7),p(u,0),'Muted',.49)
        f.seg(p(u-.2,.04),p(u+.2,.04),'Muted',.6)
        f.seg(p(u-.20,.59),p(u+.20,.59),'Muted',.34)
    # In-plane band on the classroom desk-height datum, with its projection limits.
    f.seg(p(near,.75),p(far,.75),'Sun',1.2)
    for v in (near,far):
        f.seg(p(v,.6),p(v,.9),'Sun',.6)
    f.arrow(p(-.6,b),p(far,.75),'Sun',.48,size=1.25)
    f.seg(p(near,.75),p(0,a),'Sun',.48)
    f.dim(p(0,0),p(dist,0),'5500',4.82)
    f.dim(p(0,a),p(0,b),'2100',-6.6)
    for u,txt,z in [(1.12,'窗台',a),(25.16,'窗头',b),(49.20,'挑板',.6)]:
        f.text(offset+u,10.95,txt,7.73,'west','Muted')
        f.text(offset+u+7.56,10.95,str(round(z*1000)),8.02,'west','Ink',True)
    for u in [21.72,45.76]:f.vl(offset+u,9.41,12.42,'Hair',.39)
    f.text(*p(dist,2.52),'视点高 1150',7.85,c='Muted')
    f.line([p(dist,2.14),p(dist,eye+.22)],'Muted',.36)
    f.hl(53.86,offset+.76,offset+70.03,'Muted',.55)
    for yline in [60.67,67.51]:
        f.hl(yline,offset+.76,offset+70.03,'Hair',.28)
    f.box(offset+.75,67.66,69.21,6.64,'SunLite!38!white')
    f.text(offset+1,57.25,'看向窗上缘的仰角',8.1,'west','Muted')
    f.text(offset+69.1,57.25,r'\('+f'{bt:.1f}'+r'^\circ\)',8.4,'east','Sky',True)
    f.text(offset+1,64.1,'竖向视角',8.1,'west','Muted')
    f.text(offset+69.1,64.1,r'\('+f'{bt-ab:.1f}'+r'^\circ\)',8.4,'east','Sky',True)
    f.text(offset+1,70.9,'冬至正午直射远界',8.1,'west','Muted')
    f.text(offset+69.1,70.9,str(round(rows[-1][-1]*1000))+' mm',8.4,'east','Sun',True)
 f.vl(72.69,1.05,74.29,'Hair',.34)
 f.hl(76,.65,144.99)
 f.seg((110.2,82.5),(117.4,82.5),'Sun',1.19)
 for v in (110.2,117.4):f.vl(v,81.66,83.34,'Sun',.68)
 f.text(119.36,82.5,'桌面直射带',7.9,'west','Sun')
 f.text(.8,82.5,'两窗洞宽、高及挑板出挑相同。灰色水平虚线为视平线，剖面尺寸单位为 mm。',8,'west','Muted')
 store_data('rise',['case','sill_m','head_m','up_deg','lower_deg','vertical_sweep_deg','winter_far_m'],rows)
 f.save()

def preference():
 f=Fig('preference',91.5)
 f.head(.6,2.3,'a','一次设计意见中的三项要求',144.4)
 f.text(.9,12.3,'“进深最多 7.60 米，先比较眩光较小的方案，靠走廊的同学也要看得清。”',8.75,'west','Ink',True)
 # three decision tracks
 for x,c,lab,m,sub in [(.9,'Sky','几何限制','进深不超过 7.60 m','数据含进深字段时可筛选'),
        (49.9,'Sea','相对偏好','眩光优先','权重由设计者核定'),
        (98.85,'Sun','局部要求','走廊侧座位的视觉条件','查桌面照度与看板视野')]:
    f.hl(19,x,x+45.2,c,1.0)
    # Three compact diagrams distinguish a hard bound, an order and a local check.
    if lab=='几何限制':
        a=x+22.15
        f.hl(24.53,a,a+21.10,'Muted',.35)
        f.hl(24.53,a,a+12.69,c,1.02)
        f.vl(a+12.69,21.02,26.96,c,.43,'densely dashed')
        f.circ((a+12.69,24.53),.85,c,'white',.38)
        for d in (-.83,.83):f.seg((a+17.25-d,23.69),(a+17.25+d,25.37),'Clay',.49)
    elif lab=='相对偏好':
        a=x+23
        for n,wid in enumerate((17.9,11.7,6.18)):
            f.hl(22.37+2.12*n,a,a+wid,c,.69)
            f.circ((a+wid,22.37+2.12*n),.65,c,'white',.36)
        f.vl(a,21.36,27.6,'Muted',.43)
    else:
        a=x+23.24
        f.box(a,20.84,19.7,7.55,'white','Ink',.42)
        f.box(a+14.75,20.97,4.75,7.29,'SunLite')
        f.vl(a+14.75,20.84,28.39,'Ink',.53)
        f.text(a+17.18,24.58,'廊',7.04,c='Sun',bold=True)
        for j in range(4):
            for k in range(2):f.box(a+1.04+3.37*j,21.94+k*2.96,2.29,2.03,c if j==3 else 'Pale','Muted',.28)
        f.vl(a+.51,22.47,26.7,'Ink',.75)
    f.text(x,24.4,lab,8.25,'west',c,True)
    f.text(x,31.7,m,8.2,'west')
    f.text(x,38.1,sub,7.78,'west','Muted')
    f.arrow((x+21.8,41.9),(x+21.8,46.6),c,.6,size=1.6)
 f.box(.95,47.1,94.1,8.3,'SeaLite')
 f.text(48,51.3,'结构化条件经人工确认后，在本地筛选、排序',8.15,c='Sea',bold=True)
 f.box(98.8,47.1,45.25,8.3,'SunLite')
 f.text(121.4,51.3,'保留为图纸复核事项',8.1,c='Sun',bold=True)
 f.head(.65,63.6,'b','复核时依次调取的记录',144.3)
 f.vl(48.01,55.64,59.15,'Sea',.57)
 f.vl(121.4,55.64,59.15,'Sun',.57)
 f.hl(59.15,48.01,121.4,'Muted',.49)
 f.arrow((84.7,59.15),(84.7,66.31),'Muted',.52,size=1.4)
 for i,(x,t,s) in enumerate([(.7,'原始意见','设计意图与字段'),(38.8,'确认条件','范围、阈值、权重'),(77.25,'本地重算','基准、得分、编号'),(116,'图纸核验','局部风险与修改')]):
    col=['Ink','Sky','Sea','Sun'][i]
    f.text(x,74.49,'0'+str(i+1),8.48,'west',col,True)
    f.vl(x+5.28,72.93,76.06,col,.49)
    f.text(x+7.05,74.49,t,8.43,'west','Ink',True)
    f.text(x,81.1,s,7.7,'west','Muted')
    if i<3:f.arrow((x+27.2,75.7),(x+34.5,75.7),'Muted',.53,size=1.43)
 f.hl(86.25,.6,144.8,'Muted',.49)
 f.save()

if __name__=='__main__':
    lhs();twins();preference()
