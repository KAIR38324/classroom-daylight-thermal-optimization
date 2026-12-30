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
 for j in range(6):f.text(20.2+13.05*j,10.5,r'\(t_{'+str(j+1)+r'}\)',8.25,c='Muted')
 f.text(.7,10.45,'桌位',7.9,'west','Muted')
 for i,row in enumerate(dat):
    y=17.85+8.05*i
    f.text(.7,y,['近窗','次近','次远','远窗'][i],8.21,'west')
    counts=[0,0,0]
    for j,v in enumerate(row):
        x=20.2+13.05*j
        k=category(v);counts[k]+=1
        f.box(x-6.13,y-3.58,12.26,7.16,['SkyLite','Fog','SunLite'][k])
        f.text(x,y,str(v),8.05,'center',['Sky','Ink','Sun'][k],k!=1)
    x=98.35
    for k,m in enumerate(counts):
        if not m:continue
        w=46.3*m/6
        f.box(x,y-2.86,w,5.72,['Sky','Sea','Sun'][k])
        if k!=1:f.hatchrect(x+.13,y-2.71,w-.26,5.42,'none','white',2.2 if k==0 else 3.3)
        if k==1:f.text(x+w/2,y,('100' if m==6 else str(round(100*m/6,1)))+r'\%',7.7,'center','white',True)
        x+=w
 f.hl(47.7,.65,144.95)
 for x,c,t in [(1,'Sky',r'不足 \(E<100\)'),(45,'Sea',r'有效 \(100\leq E\leq 2000\)'),(105,'Sun',r'过高 \(E>2000\)')]:
    f.legend(x,53,c,t,fs=8)
 f.text(.9,62.4,'近窗与远窗的有效时长相同，前者有两次高于上限，后者有两次低于下限。',8.1,'west','Muted')
 f.save()

def view():
 f=Fig('sight',72.8)
 f.head(.7,2.2,'a','看板时的平面视线',70.2)
 f.head(76,2.2,'b','视点与窗洞所张立体角',68.8)
 x=9.4;y=60;q=6.02
 def p(a,b):return x+q*a,y-q*b
 f.box(*p(0,7.6),q*8.7,q*7.6,'white','Ink',.84)
 f.seg(p(.12,1.7),p(.12,5.90),'Ink',1.78)
 f.text(5.1,37,'书写板',8.0,c='Muted',op='rotate=90')
 a,b=p(5.28,.71),p(5.28,6.89)
 m=p(0,3.8)
 w1,w2=p(.725,0),p(2.175,0)
 for pos,c,fc,tag in [(b,'Sky','SkyLite','B'),(a,'Sun','SunLite','A')]:
    f.poly([pos,w1,w2],fc,c,.48)
    f.arrow(pos,m,c,.8,size=1.72)
    f.seg(pos,p(0,6.89 if tag=='B' else .71),c,.4,'dashed')
    f.node(pos,tag,c,2.25,7.9)
 f.dot(m,1.1,'Ink')
 for ax in [.725,3.625,6.525]:
    f.seg(p(ax,0),p(ax+1.45,0),'white',1.06)
    f.seg(p(ax,0),p(ax+1.45,0),'Sky',.56)
    f.seg(p(ax,-.15),p(ax+1.45,-.15),'Sky',.43)
 f.text(18.4,65,'同一窗洞',7.65,c='Sky')
 f.text(49.2,65,'南向外窗',7.65,c='Muted')
 # Perspective fan, eye on left, true aperture and an interior cone cut.
 eye=(83.75,42.3)
 quad=[(117,23.8),(140.5,13.1),(140.5,42.5),(117,53.2)]
 f.poly(quad,'SkyLite','Sky',.78)
 for g,h in [(0,1),(1,2),(2,3),(3,0)]:
    f.poly([eye,quad[g],quad[h]],'SunLite','Sun',.44,'fill opacity=.44')
 f.poly(quad,'none','Sky',.7)
 for z in (.50,):f.seg(interp(quad[0],quad[1],z),interp(quad[3],quad[2],z),'Sky',.5)
 f.seg(interp(quad[0],quad[3],.24),interp(quad[1],quad[2],.24),'Sky',.46)
 cut=[interp(eye,p,.38) for p in quad]
 f.poly(cut,'SunLite','Sun',.53)
 f.text(101,38.4,r'\(\omega\)',10,c='Ink')
 f.dot(eye,1.05,'Ink')
 f.arrow(eye,(131.8,60.4),'Ink',.73,size=1.75)
 f.text(82.8,47.5,'视点',8.0,c='Muted')
 f.text(121.0,62.85,'看板视向',7.95,c='Ink')
 f.text(125.5,11.0,r'光源亮度 \(L_{\mathrm s}\)',7.9,c='Sky')
 f.text(77,68.9,r'视向变化时，位置修正后的 \(\Omega\) 随之改变。',7.8,'west','Muted')
 f.save()

def acceptable():
 f=Fig('hours',64.6)
 f.head(.6,2.1,'a','给定热感觉区间下的时段分类',91.8)
 f.head(97.5,2.1,'b','两种汇总方式',47.5)
 X,Y=f.axis(10,13,80,36,.5,8.5,-2,2,range(1,9),[-2,-1,0,1,2],7.52)
 f.box(X(.5),Y(1),80,18,'SeaLite','none',op='fill opacity=.6')
 for j in [-1,1]:f.hl(Y(j),X(.5),X(8.5),'Sea',.55,'densely dashed')
 v=[-1.4,-.6,.5,1.5,1.2,.4,-.3,-1.3]
 w=[-.7,-.5,.3,.9,.8,.4,-.5,-.7]
 assert abs(sum(v))<1e-6 and abs(sum(w))<1e-6
 store_data('thermal_example',['interval','sequence_1','sequence_2','duration_h'],[(i+1,a,b,1) for i,(a,b) in enumerate(zip(v,w))])
 for vv,c,op in [(v,'Sun',''),(w,'Sky','densely dashed')]:
    pts=[(X(i+1),Y(t)) for i,t in enumerate(vv)]
    f.line(pts,c,.81,op)
    for x,y in pts:
        if c=='Sun':f.circ((x,y),.91,c,'white',.24)
        else:f.box(x-.82,y-.82,1.64,1.64,'white',c,.66)
 f.text(10,9.1,'aPMV',8.05,'west','Muted')
 f.text(90.1,57,'等长课时',7.9,'east','Muted')
 for j,(c,t,style,pr) in enumerate([('Sun','序列一','line',r'50\%'),('Sky','序列二','dash',r'100\%')]):
    y=12+j*21
    f.legend(97.9,y,c,t,style,8.15)
    f.text(98.2,y+6.5,'平均值',7.8,'west','Muted')
    f.text(144,y+6.5,'0.00',8.22,'east')
    f.text(98.2,y+12.45,'区间内占比',7.8,'west','Muted')
    f.text(144,y+12.45,pr,8.4,'east',c,True)
    f.hl(y+16.56,98,144,'Hair',.39)
 f.text(98.2,56.6,r'区间取 \([-1,1]\)',8.1,'west','Sea')
 f.text(.8,62.0,'同一运行模式下的假设序列，折线仅用于辨认变化次序。',7.8,'west','Muted')
 f.save()

if __name__=='__main__':
    udi();view();acceptable()
