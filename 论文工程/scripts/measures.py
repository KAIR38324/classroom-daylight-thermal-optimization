"""Examples for metric definitions. Synthetic input, no school observations."""
from ink import *

def udi():
 f=Fig('udi',66.7)
 f.head(.5,2.25,'a','同一排各课桌的天然光照度（lx）',92.8)
 f.head(98,2.25,'b','各区间的时长比例',47)
 # Six equal time intervals. First and fourth columns share a UDI percentage.
 dat=[[580,1300,2600,3100,1850,460],
      [385,690,1300,1910,920,330],
      [155,360,770,1020,540,90],
      [70,140,220,280,175,65]]
 def category(v):return 0 if v<100 else 2 if v>2000 else 1
 store_data('udi_example',['desk','interval','illuminance_lx','class'],
  [(t,j+1,v,['low','useful','high'][category(v)]) for t,row in zip('ABCD',dat) for j,v in enumerate(row)])
 f.box(.55,7.08,92.75,6.15,'Fog')
 for i in range(7):
    xx=98.35+46.3*i/6
    f.vl(xx,12.45 if i%3 else 11.65,13.88,'Muted',.52)
    if i%3==0:f.text(xx,9.25,str(round(100*i/6))+r'\%',7.75,['west','center','east'][i//3],'Muted')
 f.hl(13.88,98.35,144.65,'Muted',.53)
 for j in range(6):f.text(20.2+13.05*j,10.5,r'\(t_{'+str(j+1)+r'}\)',8.25,c='Muted')
 f.text(.7,10.45,'桌位',7.9,'west','Muted')
 for i,row in enumerate(dat):
    y=17.85+8.05*i
    f.text(.7,y,['近窗','次近','次远','远窗'][i],8.35,'west','Ink',i in [0,3])
    if i<3: f.hl(y+4.02,.7,11.4,'Pale',.5)
    counts=[0,0,0]
    for j,v in enumerate(row):
        x=20.2+13.05*j
        k=category(v);counts[k]+=1
        f.box(x-6.13,y-3.58,12.26,7.16,['SkyLite','SeaLite!43','SunLite'][k])
        if k!=1:
            # Edge and direction distinguish low and high even when printed in grey.
            d=1 if k==0 else -1
            col='Sky' if k==0 else 'Sun'
            f.hl(y+3.23*d,x-5.77,x+5.77,col,.72)
            f.poly([(x-4.8,y+.69*d),(x-5.53,y-.53*d),(x-4.07,y-.53*d)],col)
        f.text(x+(.50 if k!=1 else 0),y,str(v),8.3,'center',['Sky','Ink','Sun'][k],k!=1)
    x=98.35
    for k,m in enumerate(counts):
        if not m:continue
        w=46.3*m/6
        f.box(x,y-2.86,w,5.72,['Sky','Sea','Sun'][k])
        if k==0:f.hatchrect(x+.13,y-2.71,w-.26,5.42,'none','white',2.2)
        elif k==2:
            for q in range(1,round(w/1.75)):f.vl(x+1.75*q,y-2.6,y+2.6,'white',.37)
        if k==1:f.text(x+w/2,y,('100' if m==6 else str(round(100*m/6,1)))+r'\%',8.22,'center','white',True)
        if x>98.45:f.vl(x,y-2.88,y+2.88,'white',.68)
        x+=w
 f.hl(47.7,.65,144.95)
 for x,c,t in [(1,'Sky',r'不足 \(E<100\)'),(45,'Sea',r'有效 \(100\leq E\leq 2000\)'),(105,'Sun',r'过高 \(E>2000\)')]:
    f.legend(x,53,c,t,fs=8.24)
    if c=='Sky':f.hatchrect(x+.1,51.9,4.2,2.2,'none','white',1.6)
    if c=='Sun':
        for q in [1,2.2,3.4]:f.vl(x+q,51.95,54.05,'white',.36)
 f.hl(57.9,.65,144.95,'Pale',.47)
 f.text(.9,62.4,'近窗与远窗的有效时长相同，前者有两次高于上限，后者有两次低于下限。',8.1,'west','Muted')
 f.save()

def view():
 f=Fig('sight',72.8)
 f.head(.7,2.2,'a','看板时的平面视线',70.2)
 f.head(76,2.2,'b','视点与窗洞所张立体角',68.8)
 x=9.4;y=60;q=6.02
 def p(a,b):return x+q*a,y-q*b
 f.box(*p(0,7.6),q*8.7,q*7.6,'white','Ink',.84)
 # Same 5 x 8 desk positions as the architectural plan, at a quieter line weight.
 for j in range(5):
    for k in range(8):
        xx,yy=p(3.4+.94*j,.71+.60*k+.66*(k//2))
        f.box(xx-.2*q,yy-.3*q,.4*q,.6*q,'Fog','Hair!76',.35)
 f.text(9.4,10.35,'面向书写板',7.95,'west','Muted')
 f.text(61.75,10.35,'座位参照点 A、B',7.95,'east','Muted')
 f.seg(p(.12,1.7),p(.12,5.90),'Ink',1.78)
 f.text(5.1,37,'书写板',8.0,c='Muted',op='rotate=90')
 a,b=p(5.28,.71),p(5.28,6.89)
 m=p(0,3.8)
 w1,w2=p(.725,0),p(2.175,0)
 for pos,c,fc,tag in [(b,'Sky','SkyLite','B'),(a,'Sun','SunLite','A')]:
    f.poly([pos,w1,w2],fc,c,.68)
 for pos,c,tag in [(b,'Sky','B'),(a,'Sun','A')]:
    f.seg(pos,p(0,6.89 if tag=='B' else .71),'Muted',.45,'densely dashed')
    f.seg(pos,m,'white',1.74)
    f.arrow(pos,m,c,1.0,size=1.8)
    f.node(pos,tag,c,2.28,8.25)
 f.dot(m,1.1,'Ink')
 for ax in [.725,3.625,6.525]:
    f.seg(p(ax,0),p(ax+1.45,0),'white',1.06)
    f.seg(p(ax,0),p(ax+1.45,0),'Sky',.56)
    f.seg(p(ax,-.15),p(ax+1.45,-.15),'Sky',.43)
 f.hl(61.75,w1[0],w2[0],'Sky',.92)
 for xx in [w1[0],w2[0]]:f.vl(xx,60.95,62.52,'Sky',.52)
 f.text(18.4,65.2,'同一窗洞',8.05,c='Sky',bold=True)
 f.text(49.2,65.2,'南向外窗',8.05,c='Muted')
 f.arrow((66.65,24.1),(66.65,17),'Ink',.62,size=1.68)
 f.text(66.65,13.72,'北',7.95)
 # Perspective fan, eye on left, true aperture and an interior cone cut.
 eye=(83.75,42.3)
 quad=[(117,23.8),(140.5,13.1),(140.5,42.5),(117,53.2)]
 f.poly(quad,'SkyLite','Sky',.78)
 for g,h in [(0,1),(1,2),(2,3),(3,0)]:
    f.poly([eye,quad[g],quad[h]],'SunLite','Sun',.44,'fill opacity=.44')
 f.poly(quad,'SkyLite','Sky',.87)
 for z in (.50,):f.seg(interp(quad[0],quad[1],z),interp(quad[3],quad[2],z),'Sky',.5)
 f.seg(interp(quad[0],quad[3],.24),interp(quad[1],quad[2],.24),'Sky',.46)
 # Map the aperture to a sphere centred on the eye, then project its boundary.
 # The affine camera maps the local x,y,z directions onto the paper.
 def unit_section(u,v):
    r=(1+(.43*u)**2+(.44*v)**2)**.5
    x=45+u*11.75
    y=-9.15-u*5.35+14.7*v
    return eye[0]+.385*x/r,eye[1]+.385*y/r
 cut=[]
 for k in range(4):
    for j in range(24):
        t=-1+2*j/24
        cut.append(unit_section(*[(t,-1),(1,t),(-t,1),(-1,-t)][k]))
 f.poly(cut,'SunLite','Sun',.77)
 centre=interp(quad[0],quad[2],.5)
 f.seg(eye,interp(eye,centre,.237),'Sun',.5,'densely dashed')
 f.seg(interp(eye,centre,.461),centre,'Sun',.5,'densely dashed')
 f.text(99.55,38.67,r'\(\omega\)',10.5,c='Ink',op='fill=SunLite,inner sep=.18mm')
 f.arrow(eye,(131.8,60.4),'Ink',.92,size=1.86)
 f.line(arcpoints(eye,9.15,-11.49,20.64,26),'Sky',.78)
 f.circ(eye,1.26,'Ink','white',.37)
 f.text(82.8,47.5,'视点',8.0,c='Muted')
 f.text(121.0,62.85,'看板视向',7.95,c='Ink')
 f.text(125.5,11.0,r'光源亮度 \(L_{\mathrm s}\)',8.1,c='Sky')
 f.text(77.1,18.2,'立体角',8.05,'west','Sun')
 f.line([(81,21.3),(81,24.1),unit_section(0,-1)],'Sun',.52)
 f.dot(unit_section(0,-1),.55,'Sun')
 f.hl(66.0,76.1,144.75,'Hair',.38)
 f.text(77,68.9,r'视向变化时，位置修正后的 \(\Omega\) 随之改变。',7.8,'west','Muted')
 f.save()

class SignedTick(float):
 def __str__(self):
    return f'{self:g}'.replace('-',r'\(-\)')

def acceptable():
 f=Fig('hours',64.6)
 f.head(.6,2.1,'a','给定热感觉区间下的时段分类',91.8)
 f.head(97.5,2.1,'b','两种汇总方式',47.5)
 f.box(10,22,80,18,'SeaLite!67')
 X,Y=f.axis(10,13,80,36,.5,8.5,-2,2,range(1,9),[SignedTick(x) for x in range(-2,3)],7.95)
 for i in range(1,9):
    f.vl(X(i),Y(-2),Y(2),'Hair!48',.34,'densely dotted')
 f.hl(Y(0),10,90,'Muted',.52)
 for j in [-2,-1,0,1,2]:f.hl(Y(j),9.05,10,'Muted',.48)
 for j in [-1,1]:f.hl(Y(j),X(.5),X(8.5),'Sea',.55,'densely dashed')
 v=[-1.4,-.6,.5,1.5,1.2,.4,-.3,-1.3]
 w=[-.7,-.5,.3,.9,.8,.4,-.5,-.7]
 assert abs(sum(v))<1e-6 and abs(sum(w))<1e-6
 store_data('thermal_example',['interval','sequence_1','sequence_2','duration_h'],[(i+1,a,b,1) for i,(a,b) in enumerate(zip(v,w))])
 for vv,c,op in [(v,'Sun',''),(w,'Sky','densely dashed')]:
    pts=[(X(i+1),Y(t)) for i,t in enumerate(vv)]
    f.line(pts,'white',1.77)
    f.line(pts,c,1.01,op)
    for j,(x,y) in enumerate(pts):
        if c=='Sun':
            f.circ((x,y),1.09,c,'white',.46)
            if abs(y-Y(0))>9:f.circ((x,y),1.64,'none',c,.56)
        elif v[j]==w[j]:
            f.circ((x,y),1.44,'Sun','white',.37)
            f.box(x-.76,y-.76,1.52,1.52,'white',c,.56)
        else:f.box(x-.93,y-.93,1.86,1.86,'white',c,.83)
 f.text(10,9.1,'aPMV',8.05,'west','Muted')
 f.box(32.8,8.07,4.8,2.26,'SeaLite','Sea',.34)
 f.text(39.0,9.17,'给定区间',7.78,'west','Muted')
 f.circ((67.3,9.17),1.26,'white','Sun',.54)
 f.dot((67.3,9.17),.75,'Sun')
 f.text(70,9.17,'区间外课时',7.78,'west','Muted')
 f.text(90.1,57,'等长课时',7.9,'east','Muted')
 for j,(c,t,style,pr) in enumerate([('Sun','序列一','line',r'50\%'),('Sky','序列二','dash',r'100\%')]):
    y=12+j*21
    f.box(97.65,y-2.54,47.02,5.07,c+'Lite!62')
    f.legend(97.9,y,c,t,style,8.15)
    for q,val in enumerate((v,w)[j]):
        x=122.5+q*2.72
        f.box(x,y-1.14,2.14,2.28,c if -1<=val<=1 else 'white',c,.38)
    f.text(98.2,y+6.5,'平均值',7.8,'west','Muted')
    f.text(144,y+6.5,'0.00',8.22,'east')
    f.text(98.2,y+12.45,'区间内占比',7.8,'west','Muted')
    f.text(144,y+12.45,pr,8.4,'east',c,True)
    f.hl(y+16.56,98,144,'Hair',.39)
 f.text(98.2,56.6,r'实心格表示落在 \([-1,1]\) 内',7.95,'west','Muted')
 f.text(.8,62.0,'同一运行模式下的假设序列，折线仅表示先后次序。第 6 课时两序列均为 0.4。',7.8,'west','Muted')
 f.save()

if __name__=='__main__':
    udi();view();acceptable()
