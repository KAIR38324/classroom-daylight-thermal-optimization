"""Introductory sectional comparisons, sequence of design decisions and research structure."""
from ink import *

def corridors():
 f=Fig('corridors',78.5)
 for i,(a,t,d1,d2) in enumerate([(0,'开敞外廊','临空，廊板遮挡天空','廊侧墙直接接触室外空气'),
                                    (0,'封闭单廊','光线经过两道窗','走廊形成相邻热区'),
                                    (0,'双面布房内廊','端部或相邻房间借光','对面教室影响走廊边界')]):
    y=2.0+26*i
    if i:f.hl(y-2,.5,145.1,'Hair',.38)
    f.head(.55,y+3.65,'abc'[i],t,24.95)
    x=36.3;z=y+18.3;q=3.68
    def p(u,h):return x+q*u,z-h*q
    def box(u,h,w,hg,c):f.box(*p(u,h+hg),w*q,hg*q,c)
    # Identical section depth and sill reference for all three comparisons.
    box(0,0,7.60,3.60,'SkyLite!40!white')
    box(7.6,0,2.43,3.6,'SunLite!56!white')
    if i==2:box(10.03,0,7.60,3.6,'Fog')
    f.poly([p(0,3),p(3.85,.75),p(.33,.75),p(0,.9)],'SkyLite')
    f.poly([p(7.60,2.80),p(5.65,.75),p(7.6,1.28)],'SunLite')
    for m in [0,7.60,10.03]+([17.63] if i==2 else []):
        f.seg(p(m,-.32),p(m,-1.14),'Hair',.36)
        f.seg(p(m-.125,-.96),p(m+.125,-.70),'Ink',.51)
    f.seg(p(0,-.83),p(10.03 if i<2 else 17.63,-.83),'Muted',.31)
    f.seg(p(7.6,-.83),p(10.03,-.83),'Sun',.97)
    f.seg(p(0,.75),p(7.60,.75),'Hair',.34,'densely dashed')
    wid=10.03 if i!=2 else 17.63
    box(-.09,-.22,wid+.18,.22,'Ink')
    box(-.09,3.60,wid+.18,.22,'Ink')
    for u in ([0,7.6] if not i else ([0,7.60,10.03] if i==1 else [0,7.60,10.03,17.63])):
        lo,hi=(.90,3.) if u in (0,17.63) or (u==10.03 and i==1) else (1.28,2.80)
        box(u-.11,0,.22,lo,'Ink');box(u-.11,hi,.22,3.6-hi,'Ink')
        for dx in (-.05,.05): f.seg(p(u+dx,lo),p(u+dx,hi),'Sky',.36)
        for v in [lo,hi,lo+.69*(hi-lo)]:
            box(u-.102,v-.035,.204,.07,'Ink')
        box(u-.16,lo-.04,.32,.06,'Ink')
    if not i:
        f.seg(p(wid-.11,0),p(wid-.11,1.22),'Muted',.66)
        f.seg(p(wid-.26,1.22),p(wid+.11,1.22),'Ink',.46)
    for u in (.71,1.31,2.57,3.17,4.43,5.03,6.29,6.89):
        for m in ([u] if i<2 else [u,17.63-u]):
            f.seg(p(m-.30,.75),p(m+.30,.75),'Muted',.58)
            f.seg(p(m,.16),p(m,.75),'Muted',.36)
            f.seg(p(m-.15,.03),p(m+.15,.03),'Muted',.43)
            f.seg(p(m,.03),p(m,.16),'Muted',.36)
    f.arrow(p(-1.8,3.05),p(1.44,1.58),'Sky',.69,size=1.55)
    if i<=1:
        f.arrow(p(11.54,3.15),p(6.35,1.69),'Sun',.7,size=1.6)
        f.seg(p(7.6,3.54),p(10.05,3.54),'Ochre',.8)
        f.text(*p(12,2.90),'室外',7.3,'west','Muted')
    else:
        f.arrow(p(12.17,2.9),p(6.31,1.78),'Sun',.63,'densely dashed',1.36)
        f.arrow(p(19.3,3.10),p(16.3,1.75),'Muted',.64,size=1.45)
        f.text(*p(13.82,1.79),'邻室',7.3,c='Muted',op='fill=Fog,inner sep=.28mm')
    f.text(*p(3.7,2.11),'普通教室',7.6,c='Sky',bold=True)
    f.text(*p(8.8,.8),'廊',7.55,c='Sun')
    f.text(5.5,y+13.2,'主窗',7.45,'west','Sky')
    f.arrow((13.1,y+13.2),(24.5,y+13.2),'Sky',.68,size=1.56)
    f.vl(109.2,y+.4,y+20.5,'Hair',.37)
    # Two keyed leaders distinguish light path and adjacent thermal boundary.
    for k,(t1,txt,col) in enumerate([('光',d1,'Sky'),('热',d2,'Sun')]):
        yt=y+6.5+k*7.3
        f.text(111.35,yt,t1,7.7,'west',col,True)
        f.vl(115.62,yt-1.49,yt+1.49,col,.52)
        f.text(117.05,yt,txt,7.5,'west','Ink')
 f.save()

def modes():
 # A–D depict intervention points, not performance ratings of real projects.
 f=Fig('roles',105.4)
 for x,y,k,title in [(.5,2.6,'a','生成模拟模型'),(75.5,2.6,'b','修改已有参数'),(.5,55.2,'c','限定后续搜索的范围'),(75.5,55.2,'d','在已有窗型中作选择')]:
    f.head(x,y,k,title,69.5)
    f.hl(y+35.62,x,x+69.5,'Pale',.49)
    f.vl(x+.24,y+42.9,y+46.56,'Sea',1.04)
 f.vl(72.79,.6,103.1,'Hair',.34)
 f.hl(51.56,.5,145.1,'Hair',.4)
 # Geometry and load records are different parts of an input model.
 f.text(.9,10.9,'“北侧设外廊，南侧开三樘窗。”',8.25,'west')
 x,y=3.5,16
 f.box(x,y,28,6.25,'Fog','Hair',.48)
 f.text(x+14,y+3.1,'北侧外廊',7.55)
 f.box(x,y+6.25,28,12.55,'SkyLite','Ink',.75)
 # Drawing conventions for the north gallery, doors and three south openings.
 f.hl(y+1.1,x,x+28,'Muted',.32)
 for sx in [1,9.65,18.3,27]:
    f.box(x+sx-.19,y+.07,.38,1.06,'Ink')
 for u in [x+1.3,x+23.7]:
    f.hl(y+6.25,u,u+3,'white',1.25)
    f.vl(u,y+6.25,y+3.28,'Ink',.39)
    f.line(arcpoints((u,y+6.25),2.97,-90,0,12),'Muted',.33)
 for u in [x+2.35,x+5.18,x+20.8,x+23.63]:
    for v in [y+8.15,y+10.45,y+13.26,y+15.56]:
        f.box(u,v,1.55,1.8,'white','Muted',.32)
 f.text(x+14,y+12.1,'教室',7.85)
 f.arrow((32.9,21.6),(32.9,17.78),'Ink',.42,size=1.16)
 f.text(32.9,15.93,'N',6.7,c='Ink',bold=True)
 for v in [2.6,11.5,20.4]:
    f.hl(y+18.8,x+v,x+v+5,'white',1.7)
    for dy in [-.285,.285]:f.hl(y+18.8+dy,x+v,x+v+5,'Sky',.63)
 f.arrow((35.4,25.4),(41.2,25.4),'Sky',.72,size=1.7)
 f.text(44,19.3,'房间与朝向',8,'west','Sky',True)
 f.text(44,25.45,'邻接边界',8,'west')
 f.text(44,31.6,'三处窗洞',8,'west')
 f.text(1,41.3,'据描述生成墙面、开口和相邻空间。',7.98,'west','Muted')
 f.text(2.85,47.3,'核对模型中的相对位置与开口数。',7.98,'west','Muted')
 # Section, both overhangs measured from the same facade plane.
 f.text(75.9,10.9,'“南窗挑板再伸出 200 毫米。”',8.25,'west')
 f.box(102,16.5,17.2,1.5,'Pale','Ink',.68)
 f.box(102,18,1.7,4.2,'Pale','Ink',.68)
 f.box(102,32.1,1.7,3.8,'Pale','Ink',.68)
 f.box(102,35.9,17.2,1.18,'Pale','Ink',.68)
 for a in (102.52,103.07):f.vl(a,22.2,32.1,'Sky',.53)
 f.box(90,21,12,1.15,'Pale','Ink',.52)
 f.box(86,21,4,1.15,'SunLite','Clay',.7)
 f.hatchrect(86.12,21.12,3.76,.91,'SunLite','Clay',.76)
 f.vl(102,14.87,35.88,'Muted',.38,'densely dashed')
 f.vl(90,19.72,22.29,'Clay',.55,'densely dashed')
 f.hl(30.4,104.34,118.9,'Hair',.3,'densely dashed')
 for tx in [108.8,115]:
    f.hl(30.4,tx-2.08,tx+2.08,'Muted',.74)
    f.vl(tx,30.5,35.92,'Muted',.47)
    f.hl(35.67,tx-1.46,tx+1.46,'Muted',.55)
 f.hl(25.02,102.11,103.52,'Ink',.46)
 f.line([(88,20.95),(85.4,17.8),(76.8,17.8)],'Clay',.46)
 f.text(76.8,15.75,'增量',7.7,'west','Clay')
 f.dim((86,22.2),(102,22.2),'800',11.2,7.7)
 f.dim((90,22.2),(102,22.2),'600',5.8,7.7)
 f.text(121.5,21.2,'出挑变化',8.05,'west','Clay',True)
 f.text(121.5,27.1,'洞高不变',7.85,'west')
 f.text(121.5,33,'单位  mm',7.55,'west','Muted')
 f.text(75.9,41.3,'只改变指定构件的尺寸，重新计算。',7.98,'west','Muted')
 f.text(77.75,47.3,'核对挑板起算面及未改动的条件。',7.98,'west','Muted')
 # The design domain can contract before the next generation is drawn.
 f.text(.9,63.7,'“下一轮把南窗窗墙比控制在 0.40 以内。”',8.16,'west')
 f.text(1,70.7,'原范围',7.75,'west','Muted')
 f.text(1,78.4,'调整后',7.75,'west','Sea')
 X=lambda k:17+(k-.2)*120
 f.hatchrect(X(.4),74.76,X(.6)-X(.4),5.96,'Fog','Hair',1.55)
 for v in (.2,.3,.5,.6):f.vl(X(v),67.59,81.6,'Hair',.28,'densely dotted')
 for y,hi,col in [(70.7,.6,'Muted'),(78.4,.4,'Sea')]:
    f.hl(y,X(.2),X(hi),col,1.0)
    for t in (.2,hi):f.vl(X(t),y-1.44,y+1.44,col,.68)
 f.vl(X(.4),66.7,81.42,'Clay',.54,'dashed')
 for i in range(5):
    xx=X(.2+.1*i)
    f.text(xx,85.3,f'{.2+.1*i:.2f}',7.45,c='Muted')
    f.vl(xx,81,82,'Hair',.45)
    if i==2:f.hl(88.21,xx-3.08,xx+3.08,'Clay',.77)
 f.hl(81.3,X(.2),X(.6),'Hair',.42)
 f.text(1,93.7,'按新界限生成下一批候选。',7.98,'west','Muted')
 f.text(2.85,99.6,'核对可调区间及其他几何约束。',7.98,'west','Muted')
 # The existing candidates keep their geometry. Only their eligibility changes.
 f.text(75.9,63.7,'“现有三案中，窗墙比不超过 0.40 的留下。”',8.1,'west')
 for j,(x,t) in enumerate([(76.6,1.77),(100.1,3.30),(123.6,4.83)]):
    w=20.4
    co='Muted' if j==0 else 'Sea'
    f.box(x,69,w,12.9,'Fog',co,.54)
    f.hl(81.96,x-.55,x+w+.55,'Ink',.66)
    f.hl(69.77,x,x+w,co,.27)
    ww=(w-3.6-2*t)/3
    for i in range(3):
       u=x+1.8+i*(ww+t)
       f.box(u,70.29,ww,10.32,'white' if j==0 else 'SeaLite!68!white',co,.54)
       f.vl(u+ww/2,73.5,80.61,co,.31)
       f.hl(80.76,u-.19,u+ww+.19,'Muted',.39)
       f.hl(73.5,u,u+ww,co,.31)
    f.text(x+10.2,86.55,['0.52  排除','0.40  保留','0.28  保留'][j],7.8,c=co,bold=j>0)
 f.text(75.9,93.7,'按已有方案的窗墙比筛选，留下两案。',7.98,'west','Muted')
 f.text(77.75,99.6,'核对墙面范围和临界值是否计入。',7.98,'west','Muted')
 f.save()

def stage_diagram(f,index,x,y,c):
    """A miniature of the evidence produced at each design stage."""
    if index==0:
        # Two studies and a common line of comparison.
        for i in range(2):
            xx=x+7.8*i
            f.box(xx,y-4.2,5.65,8.4,'white','Muted',.48)
            f.hl(y-2.7,xx+.92,xx+4.21,c,.63)
            for j in range(3):
                f.hl(y-1.3+1.18*j,xx+.92,xx+(4.82 if j!=2 else 3.46),'Hair',.35)
            f.hl(y+2.63,xx+.92,xx+4.8-1.65*i,c,.72)
    elif index==1:
        f.poly([(x+1.5,y-2.8),(x+9.2,y+1.55),(x+1.5,y+.15)],'SkyLite')
        f.hl(y-4.04,x+1.5,x+13.47,'Ink',.64)
        f.hl(y+3.6,x+1.5,x+13.47,'Ink',.64)
        f.vl(x+1.5,y-4.04,y-2.8,'Ink',.72)
        f.vl(x+1.5,y+.15,y+3.6,'Ink',.72)
        f.vl(x+1.5,y-2.8,y+.15,c,.39)
        f.hl(y+1.55,x+2.55,x+13.48,'Hair',.38,'densely dashed')
        f.arrow((x,y-3.65),(x+9.2,y+1.55),c,.57,size=1.29)
        f.hl(y+1.55,x+7.6,x+10.8,'Muted',.57)
        f.vl(x+9.2,y+1.55,y+3.56,'Muted',.4)
    elif index==2:
        f.box(x,y-4.4,13.5,8.8,'white','Ink',.61)
        f.box(x+.12,y-4.22,13.26,2.09,'SunLite')
        f.hl(y-2.15,x,x+13.5,'Ink',.55)
        for xx in (x+1.21,x+5.39,x+9.57):
            f.hl(y+4.4,xx,xx+2.72,c,1.07)
            for dy in [-.78,.72,2.22]:
                f.box(xx,y+dy,2.09,.85,'Fog','Muted',.26)
    elif index==3:
        f.line([(x,y-4.1),(x,y+4.1),(x+13.65,y+4.1)],'Muted',.4)
        for u,v in [(5,-1.8),(10,-3.6),(12,-1.5),(6.5,-2.8),(12.7,.83),(8,.5)]:
            f.circ((x+u,y+v),.42,'white','Hair',.4)
        seq=[(x+u,y+v) for u,v in [(1,-3.2),(2.37,-.3),(4.54,1.62),(7.08,2.36),(11.65,2.87)]]
        f.line(seq,c,.65)
        for q in seq:f.dot(q,.49,c)
    elif index==4:
        for i in range(2):
            xx=x+7.39*i
            f.box(xx,y-3.25,6,6.5,'white','Muted',.48)
            for j in range(2):
                f.box(xx+.83+2.48*j,y-1.43-.84*i,1.85,3.3,'SeaLite',c,.4)
                f.hl(y-.3-.84*i,xx+.83+2.48*j,xx+2.68+2.48*j,c,.36)
        f.hl(y-2.36,x-.35,x+13.85,c,.32,'densely dashed')
    elif index==5:
        f.line([(x+1,y-3.68),(x+1,y+3.68)],'Muted',.46)
        for i,dx in enumerate([12.85,9.7,11.4]):
            h=y-3.18+i*3.18
            f.hl(h,x+1,x+dx,c,.59)
            f.circ((x+dx,h),.66,'white',c,.62)

def route():
 f=Fig('route',123.25)
 f.text(.7,2.9,'研究环节',8.9,'west','Ink',True)
 f.text(37.6,2.9,'主要工作与判断依据',8.9,'west','Ink',True)
 f.text(105.8,2.9,'阶段成果',8.9,'west','Ink',True)
 f.hl(7,.6,145,'Ink',.72)
 f.hl(7,.6,31,'Sky',1.22)
 f.hl(7,103.7,134,'Sea',1.22)
 left=5.25
 rows=[
 ('01','提出问题','文献比较','教室光热需求与方案决策','辨别性能预测与设计取舍的差别','研究问题','适用的设计阶段'),
 ('02','建立依据','理论推导','采光、视野与热平衡','把设计改动写成有边界的评价问题','变量与指标','空间及时间条件'),
 ('03','提取原型','调查与实测','平面类型、尺度与使用方式','区分主窗朝向及走廊组织','教室原型','场地及运行条件'),
 ('04','预测与寻优','模拟与建模','设计采样及光热模拟','分项预测并比较非支配方案','候选集','性能与几何参数'),
 ('05','设计比选','案例与平台','确认偏好与筛选条件','比较平、立、剖面并复核性能','备选方案','选择理由与代价'),
 ('06','结论与讨论','证据归纳','归纳可重复的设计判断','辨认迁移至其他校舍的限制','设计方法','适用条件与局限')]
 for i,(num,t,st,ln1,ln2,r1,r2) in enumerate(rows):
    y=7.4+i*16.15;c='Sea' if i in (3,4) else 'Sky'
    if i in (3,4):f.box(33.5,y,100.45,16.15,'SeaLite!27!white')
    else:f.box(104.35,y,29.55,16.15,'SkyLite!26!white')
    f.vl(33.6,y+2.46,y+13.69,c,.61)
    stage_diagram(f,i,82.34,y+8.02,c)
    if i<5:f.arrow((left,y+11.88),(left,y+20.15),'Muted',.57,size=1.45)
    f.node((left,y+7.9),num,c,3.78,8.25)
    for x,title,nt in [(11.15,t,st),(36.05,ln1,ln2),(106.6,r1,r2)]:
        f.text(x,y+5.18,title,8.5,'west',c if x==11.15 else 'Ink',x!=36.05)
        f.text(x,y+11.15,nt,7.82,'west','Muted')
    f.arrow((97.8,y+8.0),(103.12,y+8.0),c,.64,size=1.45)
    if i!=5:f.hl(y+16.15,10.55,134.3,'Hair',.34)
 f.arrow([(135,79.9),(140.96,79.9),(140.96,47.6)],(135,47.6),'Sea',.65,'densely dashed',1.7)
 f.text(140.96,63.75,'超出原型条件',7.7,'center','Sea',False,'rotate=90,fill=white,inner sep=.85mm')
 f.hl(104.3,.65,145,'Ink',.72)
 f.text(.8,110.95,'设计反馈',8.4,'west','Sea',True)
 f.arrow((16.12,111.05),(24.76,111.05),'Sea',.68,'densely dashed',size=1.45)
 f.arrow([(17.2,111.2),(17.2,117.95)],(24.76,117.95),'Sky',.68,size=1.45)
 f.text(27.15,110.95,'修改设计',8.28,'west','Sea',True)
 f.text(27.15,117.95,'调整偏好',8.28,'west','Sky',True)
 f.text(43.75,110.95,'若入选窗型与结构或视线冲突，先改尺寸，再计算性能。',8.3,'west')
 f.text(43.75,117.95,'只改变偏好时，保留同一批候选，重新核对筛选与排序。',8.3,'west')
 for y,c,stage in ((111.05,'Sea','04'),(117.95,'Sky','05')):
    f.arrow((119.31,y),(129.82,y),c,.58,size=1.34)
    f.circ((134.29,y),2.85,'white',c,.6)
    f.text(134.29,y,stage,7.48,c=c,bold=True)
 f.save()

if __name__=='__main__':
    corridors();modes();route()
