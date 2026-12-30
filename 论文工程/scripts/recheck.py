"""Independent checks on the numerical examples printed in Chapters 1 and 2.
Reads only delivered tables, no simulation or training data. NumPy is used
only for the independent posterior calculation in check_gp().
"""
from pathlib import Path
import csv, math
from collections import defaultdict
from fractions import Fraction as F
D=Path(__file__).resolve().parent.parent/'data'

def table(name):
    with (D/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def eq(x,y,atol=1e-8):
    if abs(float(x)-float(y))>atol:raise ValueError((x,y))

def check_literature():
    tt=table('litthermal_difference')
    for r in tt:eq(float(r['observed_neutral_degC'])-float(r['predicted_neutral_degC']),r['observed_minus_predicted_K'])
    trade=table('littrade')
    eq(float(trade[2]['PT_percent'])-float(trade[1]['PT_percent']),22.4)
    assert [int(r['wwr_B_percent']) for r in trade]==[60,20,20,80]
    for name in ['Zhengzhou','Anyang']:
        months=[r for r in table('climate') if r['station']==name]
        assert sum(int(r['hours']) for r in months)==8760 and len(months)==12
        for r in months:eq(float(r['GHI_daily_mean_kWh_m2_day'])*int(r['hours'])/24,r['GHI_month_kWh_m2'],.001)
    print('文献温差、方案对照、两站逐月汇总的单位与算术通过。')

def check_space():
    eq(.66*3+.41*2+.6*8,7.60)
    eq((7500-410*2-600*8)/3,627,.5)
    eq((7200-410*2-600*8)/3,527,.5)
    eq((7200-600*3-600*8)/2,300)
    eq(410*2+600*8+600*3,7420)
    eq((7.6-7.2)*8.7/40,.087)
    eq(3*.94+3.4,6.22)
    eq(7.6*8.7,66.12)
    eq(3*1.45*2.1,9.135)
    eq(.3*4.2/6.8*100,18.53,.005)
    eq(9.135/66.12*100,13.82,.005)
    eq((66.12/7.2-8.7)*6,2.9)
    for x,expected in [(3.8,36.2),(2.86,28.9)]:
        eq(math.degrees(math.atan(x/(5.90-.71))),expected,.05)
    for r in table('area_bound'):
        h,d=float(r['wall_height_m']),float(r['depth_m'])
        eq(20*d/h,r['wwr_for_WFR20_pct'],.00006)
        eq(30*h/d,r['WFR_wwr30_pct'],.00006)
    print('净尺寸、两种看板角、楼长增量及窗墙比换算通过。')

def check_sun():
    # An independent rectangular-intersection calculation, all lengths in metres.
    theta=math.radians(90-34.71667-23.44)
    seats={(int(r['row_from_board']),int(r['seat_from_window'])):(float(r['x_m']),float(r['y_m'])) for r in table('seat_layout')}
    windows=[(.725+2.9*k,2.175+2.9*k) for k in range(3)]
    expected=table('beam_desks')
    assert len(expected)==80 and len(seats)==40
    for case,(zs,zh) in enumerate(((.9,3.),(1.2,3.3)),1):
        d0,d1=(zs-.75)/math.tan(theta),(zh-.75)/math.tan(theta)-.6
        r=table('beam')[case-1]
        eq(d0,r['d0_m']);eq(d1,r['d1_m'])
        area=0.;hit=set();centers=set();sums=defaultdict(float)
        for (i,j),(x,y) in seats.items():
            overlap_x=sum(max(0,min(b,x+.2)-max(a,x-.2)) for a,b in windows)
            overlap_y=max(0,min(y+.3,d1)-max(y-.3,d0))
            a=overlap_x*overlap_y
            if a>1e-10:hit.add((i,j))
            if d0<=y<=d1 and any(u<=x<=v for u,v in windows):centers.add((i,j))
            area+=a;sums[j]+=a
            e,=[r0 for r0 in expected if int(r0['case'])==case and int(r0['row_from_board'])==i and int(r0['seat_from_window'])==j]
            eq(a,e['sunlit_area_m2'])
            assert bool(int(e['center_sunlit']))==((i,j) in centers) and bool(int(e['desk_sunlit']))==((i,j) in hit)
        assert hit=={(i,j) for i in (2,5) for j in (1,2,3,4)}
        assert centers=={(i,j) for i in (2,5) for j in range(case,case+3)}
        eq(area,r['total_sunlit_desk_area_m2'])
        eq(area,[1.562,1.668][case-1],.0005)
        eq(sums[1],[.480,.228][case-1],.0005)
        eq(sums[4],[.122,.480][case-1],.0005)
        print(f'工况 {case}　近界 {d0:.6f} m　远界 {d1:.6f} m　受晒 {len(hit)} 桌、{len(centers)} 桌心　共 {area:.6f} m²。')

def check_time():
    samples=table('thermal_example')
    for key,ratio in [('sequence_1',.5),('sequence_2',1)]:
        values=[(float(r[key]),float(r['duration_h'])) for r in samples]
        eq(sum(a*h for a,h in values),0)
        eq(sum(h for a,h in values if -1<=a<=1)/sum(h for a,h in values),ratio)
    rows=table('udi_example')
    assert len(rows)==24
    for r in rows:assert (r['class']=='useful') == (100<=float(r['illuminance_lx'])<=2000)
    for col in ['u','v']:
        assert sorted([int(float(r[col])*8) for r in table('lhs_example')])==list(range(8))
    print('热感觉均值、可接受时长、照度分类及样本分层通过。')

def check_gp():
    import numpy as np
    a=table('learners')
    pts=[r for r in a if r['synthetic_y']!='']
    x=np.array([float(r['x']) for r in pts]); y=np.array([float(r['synthetic_y']) for r in pts])
    all_x=np.array([float(r['x']) for r in a])
    cov=lambda t:np.exp(-.5*((x[:,None]-t[None,:])/.14)**2)
    c=cov(all_x)
    coeff=np.linalg.solve(cov(x)+.06**2*np.eye(len(x)),c)
    pred=y@coeff
    sd=np.sqrt(1-(coeff*c).sum(axis=0))
    for i,r in enumerate(a):
        eq(pred[i],r['posterior_mean']);eq(sd[i],r['latent_posterior_sd'])
        eq(pred[i]-2*sd[i],r['mean_minus_2sd']);eq(pred[i]+2*sd[i],r['mean_plus_2sd'])
    print(f'独立矩阵计算复核合成高斯过程曲线 {len(a)} 点。')

def check_choice():
    rows=table('frontier')
    cases={'P':(60,16,7600),'Q':(72,18,7900),'R':(80,24,8200),'S':(68,21,7500)}
    def loss(u,g,w):
        return F(80-u,20)*w+(1-w)*(g-16)/8
    def dom(a,b):
        return a[0]>=b[0] and a[1]<=b[1] and a[:2]!=b[:2]
    def front(ids):
        return {i for i in ids if not any(dom(cases[j],cases[i]) for j in ids)}
    assert front(cases)=={'P','Q','R'}
    assert front([i for i,v in cases.items() if v[2]<=7600])=={'P','S'}
    assert [i for i,v in cases.items() if v[2]<7600]==['S']
    assert [i for i,v in cases.items() if v[1]<=20]==['P','Q']
    for r in rows:
        w=F(int(r['w_numerator']),int(r['w_denominator']))
        ss={i:loss(v[0],v[1],w) for i,v in cases.items()}
        k=r['synthetic_candidate'];eq(r['weighted_loss'],ss[k])
        assert (ss[k]==min(ss.values()))==bool(int(r['minimum_loss_at_w']))
    for w,a,b in [(F(5,17),'P','Q'),(F(15,23),'Q','R')]:
        assert loss(*cases[a][:2],w)==loss(*cases[b][:2],w)
    eq(loss(72,18,F(2,5)),.31)
    eq(loss(72,F(96,5),F(2,5)),.4)
    eq(loss(68,21,F(3,4)),.60625)
    print('非支配集、阈值等号、权重分界和眩光复算反转点通过。')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Do not use python -O for checks.')
    for f in [check_literature,check_space,check_sun,check_time,check_gp,check_choice]:f()
