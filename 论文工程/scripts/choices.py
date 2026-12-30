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
    for l in range(1,8):
        f.vl(X(.9+l/20),Y(1.4),Y(2.9),'Hair',.30,'densely dotted')
        f.seg((X(.9),Y(1.4+l*(1 if i else 1.5)/n)),(X(1.3),Y(1.4+l*(.6 if i else 1.5)/n)),'Hair',.33,'densely dotted')
    f.seg((X(.9),Y(2.4)),(X(1.3),Y(2)),'Ink',.73)
    for j,u,v,s,h,ok,c in sets:
        xx,yy=X(s),Y(c if i else h)
        if ok or i:f.circ((xx,yy),1.12,'Sea','white',.36)
        else:
            for sign in (1,-1):f.seg((xx-1,yy-1*sign),(xx+1,yy+1*sign),'Clay',1.0)
    f.text(X(1.3),64.87,r'窗台高 \(z_{\mathrm s}\)（m）',7.9,'east','Muted')
    f.text(a+10.1,69.8,['可用组合 4 组','可用组合 8 组'][i],8.1,'west','Ink',True)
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
    f.poly([p(dist,eye),p(0,a),p(0,b)],'SkyLite')
    f.poly([p(dist,eye),p(0,eye),p(0,max(a,eye))],'SunLite')
    for z in [a,b]:f.seg(p(dist,eye),p(0,z),'Sky',.69)
    f.seg(p(-.95,eye),p(dist+.43,eye),'Muted',.5,'densely dashed')
    f.line(arcpoints(p(dist,eye),q*2.0,180,180+bt,20),'Sun',.77)
    f.text(*p(2.93,eye+.405),r'\('+f'{bt:.1f}'+r'^\circ\)',7.7,c='Sun',op='fill=white,inner sep=.27mm')
    box(-.11,-.16,7.82,.16,'Ink');box(-.11,3.60,7.82,.16,'Ink')
    box(-.11,0,.22,a,'Ink');box(-.11,b,.22,3.6-b,'Ink')
    box(-.60,b,.60,.11,'Ink');box(7.49,0,.22,3.60,'Ink')
    for z in [-.039,.039]:f.seg(p(z,a),p(z,b),'Sky',.52)
    f.dot(p(dist,eye),.95,'Ink')
    for u in [1.0,2.76,4.86,6.5]:
        box(u-.30,.70,.60,.05,'Muted')
        f.seg(p(u,.7),p(u,0),'Muted',.38)
    f.dim(p(0,0),p(dist,0),'5500',4.82)
    f.dim(p(0,a),p(0,b),'2100',-6.6)
    for z in [a,b]:
        f.line([p(.13,z),p(.44,z+.15),p(1.38,z+.15)],'Muted',.42)
        f.text(*p(1.6,z+.15),str(round(z*1000)),7.35,'west','Ink',op='fill=white,inner sep=.10mm')
    f.text(*p(dist,2.52),'视点高 1150',7.85,c='Muted')
    f.line([p(dist,2.14),p(dist,eye+.22)],'Muted',.36)
    f.text(offset+1,57.25,'看向窗上缘的仰角',8.1,'west','Muted')
    f.text(offset+69.1,57.25,r'\('+f'{bt:.1f}'+r'^\circ\)',8.4,'east','Sky',True)
    f.text(offset+1,64.1,'竖向视角',8.1,'west','Muted')
    f.text(offset+69.1,64.1,r'\('+f'{bt-ab:.1f}'+r'^\circ\)',8.4,'east','Sky',True)
    f.text(offset+1,70.9,'冬至正午直射远界',8.1,'west','Muted')
    f.text(offset+69.1,70.9,str(round(rows[-1][-1]*1000))+' mm',8.4,'east','Sun',True)
 f.hl(76,.65,144.99)
 f.text(.8,82.5,'两窗洞宽、高及挑板出挑相同。虚线为视平线，剖面尺寸单位为 mm。',8,'west','Muted')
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
    f.text(x,24.4,lab,8.25,'west',c,True)
    f.text(x,31.7,m,8.2,'west')
    f.text(x,38.1,sub,7.78,'west','Muted')
    f.arrow((x+21.8,41.9),(x+21.8,46.6),c,.6,size=1.6)
 f.box(.95,47.1,94.1,8.3,'SeaLite')
 f.text(48,51.3,'结构化条件经人工确认后，在本地筛选、排序',8.15,c='Sea',bold=True)
 f.box(98.8,47.1,45.25,8.3,'SunLite')
 f.text(121.4,51.3,'保留为图纸复核事项',8.1,c='Sun',bold=True)
 f.head(.65,63.6,'b','复核时依次调取的记录',144.3)
 for i,(x,t,s) in enumerate([(.7,'原始意见','设计意图与字段'),(38.8,'确认条件','范围、阈值、权重'),(77.25,'本地重算','基准、得分、编号'),(116,'图纸核验','局部风险与修改')]):
    f.text(x,74.49,t,8.43,'west','Ink',True)
    f.text(x,81.1,s,7.7,'west','Muted')
    if i<3:f.arrow((x+27.2,75.7),(x+34.5,75.7),'Muted',.53,size=1.43)
 f.hl(86.25,.6,144.8)
 f.save()

if __name__=='__main__':
    lhs();twins();preference()
