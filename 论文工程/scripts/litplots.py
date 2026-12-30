"""Figures redrawn from published numbers for the literature review only.
The keys in the CSVs correspond to references.bib. No observations from
the present case study are imported into these charts.
"""
from ink import *

def caption_band(f,x1,x2,y,h):
    """Keep the group and its unit on a single consistent ground."""
    f.box(x1,y,x2-x1,h,'Fog')
    f.hl(y+h,x1,x2,'Hair',.36)

def scale_rule(f,X,marks,y):
    f.hl(y,X(marks[0]),X(marks[-1]),'Muted',.52)
    for v in marks:
        f.vl(X(v),y,y+1.0,'Muted',.55)

def thermal():
    # Temperature differences are taken within a study only.
    pairs=[('zhWang2017Qinghai','青海','冬季',13.8,14.5),
           ('zhJiang2022Luoyang','洛阳','夏季',26.5,24.6)]
    seasons=[('litWu24','冬季',14.9,79.3),('litWu24','过渡季',19.2,81.8),('litWu24','夏季',25.7,71.9)]
    store_data('litthermal_difference',['source','location','season','observed_neutral_degC','predicted_neutral_degC','observed_minus_predicted_K'],
               [[k,a,b,c,d,round(c-d,1)] for k,a,b,c,d in pairs])
    store_data('litthermal_seasons',['source','season','neutral_degC','reported_acceptability_percent'],seasons)
    f=Fig('litthermal',62.7)
    f.head(.4,2.7,'a','两项调查中的热中性温度差',69.9)
    f.head(75.5,2.7,'b','衡阳同一所中学的季节差异',69.3)
    for a,b in [(.4,70.3),(75.5,144.8)]:caption_band(f,a,b,7.7,7.05)
    f.text(.7,11.25,'地点与季节',8,'west','Ink')
    f.text(48,11.25,r'现场值减预测值（K）',8,'center','Muted')
    f.text(75.9,11.25,'季节',8,'west','Muted')
    f.text(107,11.25,r'热中性温度（$^{\circ}$C）',8,'center','Muted')
    f.text(138.1,11.25,'可接受率',8,'center','Muted')
    X=lambda d:41.25+d*11.35
    T=lambda t:90.0+(t-12)*2.16
    f.box(X(-1),16,X(0)-X(-1),31.5,'SkyLite!49')
    f.box(X(0),16,X(2)-X(0),31.5,'ClayLite!37')
    scale_rule(f,X,[-1,0,1,2],47.5)
    for t in [-1,0,1,2]:
        xx=X(t)
        f.vl(xx,16,47.5,'Ink' if t==0 else 'Hair',.72 if t==0 else .38,'' if t==0 else 'densely dashed')
        f.text(xx,51.5,r'\('+('+' if t>0 else '')+str(t)+r'\)',7.7,c='Muted')
    for j,(key,city,s,a,b) in enumerate(pairs):
        y,co=23+j*17.5,['Sky','Clay'][j]
        d=round(a-b,1)
        f.text(.6,y-2.1,city+' · '+s,8.45,'west','Ink',True)
        f.text(.6,y+3.2,rf'{a:.1f} / {b:.1f} $^{{\circ}}$C',7.95,'west','Muted')
        f.hl(y,X(0),X(d),co,1.56)
        f.circ((X(0),y),.79,'white','Ink',.54)
        f.circ((X(d),y),1.57,co,'white',.62)
        f.text(X(d)+(1.15 if d<0 else -2.4),y-4.15,
               r'\('+f'{d:+.1f}'+r'\)',9.15,c=co,bold=True,
               op='fill='+('SkyLite!49' if d<0 else 'ClayLite!37')+',inner sep=.16mm')
    f.hl(31.65,.6,24.2,'Hair',.38)
    scale_rule(f,T,[12,16,20,24,28],47.5)
    for t in [12,16,20,24,28]:
        xx=T(t)
        f.vl(xx,16,47.5,'Pale',.62)
        f.text(xx,51.5,str(t),7.7,c='Muted')
    for j,(key,season,t,v) in enumerate(seasons):
        yy=20.5+j*11.5
        f.text(76,yy,season,8.2,'west','Ink')
        f.hl(yy,90,T(28),'Hair',.45)
        f.hl(yy,90,T(t),'Sea!65',.94)
        f.circ((T(t),yy),1.49,'Sea','white',.56)
        dx,anch=(-2.9,'east') if t>23 else (2.9,'west')
        f.text(T(t)+dx,yy,str(t),8.4,anch,'Sea',True,'fill=white,inner sep=.43mm')
        f.text(138.1,yy-1.1,str(v)+r'\%',8.25,'center','Ink',True)
        f.box(131.9,yy+1.75,12.4,.94,'Pale')
        f.box(131.9,yy+1.75,12.4*v/100,.94,'Sea')
    f.vl(128.5,16,47.5,'Hair',.38)
    f.hl(55.4,.5,70.3)
    f.hl(55.4,75.6,144.8)
    f.text(.6,59.5,'地名下依次列现场回归值与模型预测值。',7.85,'west','Muted')
    f.text(75.7,59.5,r'可接受率按各季问卷统计，短条全长为 100\%。',7.85,'west','Muted')
    f.save()

def models():
    # Chen et al. (2026), Tables 3 and 4. Keep their aggregation levels separate.
    data=[('UDI',.9094,.9616,.902,.023),('DGI',.9526,.9726,.894,.073),
          ('cEUI',.7740,.8597,.390,.041)]
    store_data('litmodels',['source','target','table_3_south_holdout_R2','table_3_north_holdout_R2','table_4_fivefold_mean_R2','table_4_fivefold_sd_R2'],
        [['mtChen2026ZZ',k,f'{s:.4f}',f'{n:.4f}',f'{v:.3f}',f'{sd:.3f}'] for k,s,n,v,sd in data])
    f=Fig('litmodels',64)
    f.head(.4,2.7,'a','固定留出测试集，按朝向列示',70.6)
    f.head(75.7,2.7,'b','五折交叉验证，按指标列示',69.2)
    for a,b in [(.4,71),(75.7,144.9)]:caption_band(f,a,b,7.7,7.05)
    f.dot((4.5,11.4),1.17,'Sky')
    f.text(7.3,11.4,'南向',8.1,'west','Muted')
    f.box(18.15,10.26,2.28,2.28,'white','Clay',.94)
    f.text(22.1,11.4,'北向',8.1,'west','Muted')
    f.text(70.2,11.4,r'决定系数 $R^2$',8.1,'east','Muted')
    f.hl(11.4,76.8,85.2,'Sea',.75)
    for v in [76.8,85.2]:f.vl(v,10.35,12.45,'Sea',.68)
    f.dot((81,11.4),1.15,'Sea')
    f.text(87.5,11.4,r'均值 $\pm$ 一个标准差',8.1,'west','Muted')
    f.text(144.3,11.4,r'决定系数 $R^2$',8.1,'east','Muted')
    X=lambda a:16.9+(a-.3)/.7*51.0
    Y=lambda a:89.5+(a-.3)/.7*52.4
    for a,b in [(.4,71),(75.7,144.9)]:f.box(a,28.35,b-a,12.9,'Fog')
    for mapper,tks in [(X,[.3,.4,.5,.6,.7,.8,.9,1.]),(Y,[.3,.4,.5,.6,.7,.8,.9,1.])]:
        for t in tks:
            xx=mapper(t)
            f.vl(xx,15.8,53.9,'Hair' if t==1 else 'Hair!48',.54 if t==1 else .36)
            f.text(xx,56.6,f'{t:.1f}',7.6,c='Muted')
        scale_rule(f,mapper,tks,53.8)
    for j,(k,s,n,v,sd) in enumerate(data):
        y=21.9+j*12.9
        ground='Fog' if j==1 else 'white'
        f.seg((X(s),y-2.46),(X(n),y+2.46),'Muted',.58)
        for x in [13.45,87.0]:f.text(x,y,k,8.42,'east','Ink',True)
        for t,z,cc in [(s,y-2.46,'Sky'),(n,y+2.46,'Clay')]:
            xx=X(t)
            if t==s:f.circ((xx,z),1.32,cc,'white',.52)
            else:f.box(xx-1.16,z-1.16,2.32,2.32,'white',cc,.91)
            off,an=(2.6,'west') if t<.68 else (-2.55,'east')
            f.text(xx+off,z,f'{t:.4f}',8.13,an,cc,True,'fill='+ground+',inner sep=.19mm')
        for u in [v-sd,v+sd]:f.vl(Y(u),y-1.58,y+1.58,'Sea',.92)
        f.hl(y,Y(v-sd),Y(v+sd),'Sea',1.10)
        f.circ((Y(v),y),1.33,'Sea','white',.46)
        x,a=(Y(v-sd)-2.4,'east') if v>.75 else (Y(v+sd)+2.4,'west')
        f.text(x,y,rf'{v:.3f} $\pm$ {sd:.3f}',8.12,a,'Sea',True,'fill='+ground+',inner sep=.28mm')
        if j<2:
            f.hl(y+6.45,.5,70.4,'Pale',.49)
            f.hl(y+6.45,75.7,144.7,'Pale',.49)
    f.text(.6,61.45,'原文表 3，每个朝向各建三个模型。',7.9,'west','Muted')
    f.text(75.8,61.45,'原文表 4，各项均未分列朝向。',7.9,'west','Muted')
    f.save()

if __name__=='__main__':
    thermal()
    models()

def domain():
    # Only the two wall ratios vary on the common horizontal scale. A line with
    # paired end caps means a stated range, not evenly sampled admissible values.
    data=[
       ('scSouth21','南京','中小学教室','B 侧','D 侧',20,80,20,80,10,
           '房间方位另作变量','两面外窗分别设挑板'),
       ('mtChen2026ZZ','郑州','中小学教室','南侧','北侧',20,30,15,30,None,
           '窗高、窗台和南窗间距','与教室尺寸共同变化'),
       ('mtMai2026Corridor','广州','高校教室','外侧','廊侧',20,50,20,50,5,
           '外廊宽度 2.0 至 2.8 m','外侧与廊侧分别设窗')]
    store_data('litdomain',['source','city','prototype','wall_1','wall_2','wwr1_min_pct','wwr1_max_pct','wwr2_min_pct','wwr2_max_pct','step_pct_points_if_listed'],[row[:10] for row in data])
    f=Fig('litdomain',76.6)
    f.box(.6,.25,144.4,6.75,'Fog')
    f.box(.6,31.25,144.4,17.6,'SkyLite!38')
    f.text(1,3,'研究对象',8.8,'west','Ink',True)
    f.text(26,3,'墙面',8.8,'west','Ink',True)
    f.text(71,3,r'各侧窗墙比的取值范围（\%）',8.8,'center','Ink',True)
    f.text(108,3,'同时涉及的设计条件',8.8,'west','Ink',True)
    f.hl(7,.6,145,'Ink',.6)
    X=lambda n:39.8+(n-10)*.854
    f.hl(14.4,X(10),X(80),'Muted',.48)
    for t in range(10,81,10):
        f.text(X(t),11,str(t),7.92,c='Muted')
        f.vl(X(t),13.35,14.4,'Muted',.52)
        f.vl(X(t),14.4,66,'Hair!60',.41)
    for t in range(15,80,10):f.vl(X(t),13.8,14.4,'Muted',.4)
    for i,(_,city,room,a,b,lo1,hi1,lo2,hi2,step,m,n) in enumerate(data):
        yy=22.45+i*17.6
        f.text(1,yy-2.65,city,8.6,'west','Ink',True)
        f.text(1,yy+3.1,room,7.85,'west','Muted')
        f.text(108,yy-2.75,m,8.0,'west','Ink')
        f.text(108,yy+3.1,n,8.0,'west','Ink')
        for j,(side,left,right,co) in enumerate(((a,lo1,hi1,'Sky'),(b,lo2,hi2,'Sea'))):
            y=yy-3.36+j*6.72
            f.text(26.6,y,side,8.2,'west',co,True)
            f.hl(y,X(left),X(right),co,1.22 if step is None else .74)
            if step is not None:
                for q in range(left,right+1,step):
                    if j==0:f.circ((X(q),y),1.18,co,'white',.35)
                    else:f.box(X(q)-.99,y-.99,1.98,1.98,'white',co,.81)
                f.text(X(left)-2.3,y,str(left),7.7,'east',co)
                f.text(X(right)+2.06,y,str(right),7.7,'west',co)
            else:
                for q in (left,right): f.vl(X(q),y-1.45,y+1.45,co,.92)
                f.text(X(right)+2.5,y,str(left)+' 至 '+str(right),7.95,'west',co,True,'fill=SkyLite!38,inner sep=.3mm')
        f.hl(yy+8.8,.6,145,'Hair' if i<2 else 'Ink',.35 if i<2 else .6)
    f.dot((2,71.5),.98,'Sky')
    f.box(5.1,70.6,1.8,1.8,'white','Sea',.8)
    f.text(9.5,71.5,'离散取值，符号区分同一研究中的两侧',7.85,'west','Muted')
    f.hl(71.5,78,86,'Ink',1.03)
    for x in (78,86):f.vl(x,70.2,72.8,'Ink',.86)
    f.text(88.9,71.5,'原表给出上下界，未据此推定步长',7.85,'west','Muted')
    f.save()

def trade():
    # Xu et al. (2021), Table 6. Original units, no re-normalization.
    rows=[('基准',60,60,0,0,2433,33.9,88.0),
          ('能耗优先',20,50,2,.1,1622.2,59.3,80.7),
          ('热舒适优先',20,60,2,.1,2072.3,81.7,71.1),
          ('采光优先',80,80,.1,.1,2389,72.3,92.2)]
    store_data('littrade',['source','scheme','wwr_B_percent','wwr_D_percent','projection_B_m','projection_D_m','TES_kWh','PT_percent','DI_percent'],
        [['scSouth21']+list(r) for r in rows])
    f=Fig('littrade',74.6)
    f.box(.55,.2,144.35,12.1,'Fog')
    f.text(.8,3,'南京教室',8.6,'west','Ink',True)
    f.text(.8,8.2,'原文方案',7.9,'west','Muted')
    for x,s,u in [(26.6,'窗墙比',r'B / D（\%）'),(46.7,'出挑长度','B / D（m）'),(72.7,'年能耗','TES（kWh）'),(102.6,'热舒适时长',r'PT（\%）'),(131.5,'采光时长',r'DI（\%）')]:
        f.text(x,3,s,8.55,'center','Ink',True)
        f.text(x,8.2,u,7.9,c='Muted')
    f.hl(12.3,.55,144.9,'Ink',.64)
    for x in [56.8,87.7,117.5]:f.vl(x,12.3,62.4,'Pale',.46)
    for i,(s,b,d,l1,l2,e,t,u) in enumerate(rows):
        y=18.55+12.55*i
        if i==0:f.box(.55,y-5.94,144.35,11.96,'SkyLite!47')
        f.text(.8,y,s,8.06,'west','Ink',i>0)
        f.text(26.6,y,f'{b} / {d}',8.22)
        f.text(46.7,y,f'{l1:.1f} / {l2:.1f}',8.13)
        for j,(mid,val,mn,mx,col) in enumerate([(72.7,e,1500,2500,'Sky'),(102.6,t,0,100,'Clay'),(131.5,u,0,100,'Sea')]):
            m=mid-12.1;w=24.2;x=m+(val-mn)*w/(mx-mn)
            baseline=m+(rows[0][j+5]-mn)*w/(mx-mn)
            f.hl(y+2,m,m+w,'Hair',.53)
            for v in (.25,.5,.75):
                f.vl(m+w*v,y+1.38,y+2.62,'Hair',.4)
            if i:
                f.hl(y+2,baseline,x,col,1.35)
                f.vl(baseline,y+.58,y+3.42,'Ink',.67)
            f.vl(m,y+1.2,y+2.8,'Hair',.49)
            f.vl(m+w,y+1.2,y+2.8,'Hair',.49)
            f.circ((x,y+2),1.23,'Muted' if i==0 else col,'white',.43)
            if i==j+1:f.circ((x,y+2),1.96,'none',col,.64)
            q=max(mid-6.4,min(mid+6.4,x))
            f.text(q,y-2.48,f'{val:.1f}',8.1,'center',col if i==j+1 else 'Ink',i==j+1)
            if i==3:
                for pos,k in [(m,mn),(m+w,mx)]: f.text(pos,65.8,str(k),7.55,c='Muted')
        f.hl(y+6.28,.55,144.9,'Pale' if i<3 else 'Ink',.4 if i<3 else .64)
    f.circ((2.65,71),1.67,'none','Ink',.61)
    f.dot((2.65,71),.91,'Ink')
    f.text(6.4,71,'四案中该列最优值',7.95,'west','Muted')
    f.vl(38,69.52,72.48,'Ink',.67)
    f.hl(71,38,44,'Sky',1.28)
    f.text(46,71,'与基准的差距',7.95,'west','Muted')
    f.text(144.8,71,'年能耗取小值，两项时长占比取大值。',7.95,'east','Muted')
    f.save()

if __name__=='__main__':
    domain()
    trade()
