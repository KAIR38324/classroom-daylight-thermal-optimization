"""Two self-contained teaching examples, with no measured or thesis dataset.

Run with python -B scripts/technical.py.  Only the Python standard library and
the adjacent ink.py drawing primitives are used.  All lengths are printed mm.
"""
from fractions import Fraction as F
from itertools import combinations
from math import exp, fsum, hypot, sqrt
from ink import Fig, store_data


LEFT, RIGHT, SPAN = .65, 75.45, 69.3
TOP, HEIGHT = 16.5, 39.5
BOTTOM = TOP + HEIGHT


def two_panels(name, title_a, title_b):
    f = Fig(name, 82.2)
    for x, tag, title in [(LEFT, 'a', title_a), (RIGHT, 'b', title_b)]:
        f.head(x, 2.1, tag, title, SPAN)
        f.box(x, 7.28, SPAN, 6.78, 'Fog')
        f.hl(14.06, x, x+SPAN, 'Hair', .36)
        f.hl(68.3, x, x + SPAN, 'Hair', .42)
    return f


def precision_axes(f, X, Y, xmin, xmax, yvals, xminor):
    """Major ordinate marks and midway abscissa ticks for reading a printed chart."""
    for value in yvals:
        f.hl(Y(value), X(xmin)-.90, X(xmin), 'Muted', .49)
    for value in xminor:
        f.vl(X(value), BOTTOM, BOTTOM+.59, 'Muted', .47)
    f.hl(BOTTOM, X(xmin), X(xmax), 'Muted', .55)


class SignedTick(float):
    """Use a mathematical minus instead of a text hyphen on signed axes."""
    def __str__(self):
        return f'{self:g}'.replace('-', r'\(-\)')


# Synthetic observations, indexed by hundredths of the unit interval.
# Independent observation errors: N(0, NOISE_SD**2).
SAMPLES = {6: .04, 16: .49, 28: .76, 41: .42, 70: -.71, 81: -.30, 93: .56}
SCALE = .14
NOISE_SD = .06


def kernel(x, z):
    """Squared exponential prior covariance, mean 0 and variance 1."""
    return exp(-.5 * ((x - z) / SCALE)**2)


def inner(a, b):
    return fsum(x * y for x, y in zip(a, b))


def cholesky(A):
    """Return the lower factor of a real positive definite matrix."""
    L = []
    for i, row in enumerate(A):
        current = []
        for j in range(i):
            current.append((row[j] - inner(current, L[j])) / L[j][j])
        current.append(sqrt(row[i] - inner(current, current)))
        L.append(current)
    return L


def solve_lower(L, b):
    result = []
    for row, bi in zip(L, b):
        result.append((bi - inner(row, result)) / row[-1])
    return result


def posterior():
    """Compute the posterior of latent f(x), excluding new observation noise.

    A = K(X,X) + NOISE_SD^2 I = L L^T, u = L^{-1} y, v = L^{-1} K(X,x).
    Mean = v^T u.  Variance = k(x,x) - v^T v.
    """
    train = [i / 100 for i in SAMPLES]
    L = cholesky([[kernel(x, z) + (NOISE_SD**2 if x == z else 0)
                   for z in train] for x in train])
    u = solve_lower(L, SAMPLES.values())
    table = []
    csv_rows = []
    for i in range(201):
        x = i / 200
        v = solve_lower(L, [kernel(x, z) for z in train])
        mean = inner(v, u)
        var = kernel(x, x) - inner(v, v)
        assert 0 <= var <= 1
        sd = sqrt(var)
        lo, hi = mean - 2 * sd, mean + 2 * sd
        assert -1.5 <= lo <= hi <= 1.5
        table.append((x, mean, lo, hi))
        csv_rows.append([x, SAMPLES.get(i / 2, ''), 0, 'squared_exponential',
                         1, SCALE, NOISE_SD, *[f'{t:.12f}' for t in (mean, sd, lo, hi)]])
    store_data('learners',
               ['x', 'synthetic_y', 'prior_mean', 'kernel', 'kernel_variance',
                'length_scale', 'observation_noise_sd', 'posterior_mean',
                'latent_posterior_sd', 'mean_minus_2sd', 'mean_plus_2sd'], csv_rows)
    return table


def connection(f, a, b, ra, rb, highlight):
    """Trim arrow ends to the node circumferences."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = hypot(dx, dy)
    ux, uy = dx / length, dy / length
    start = a[0] + ux * ra, a[1] + uy * ra
    end = b[0] - ux * (rb + .32), b[1] - uy * (rb + .32)
    if highlight:
        f.seg(start, end, 'white', 1.72)
        f.arrow(start, end, 'Sky', .97, size=1.46)
    else:
        f.arrow(start, end, 'Hair!89', .45, size=1.18)


def neural_network(f):
    """4-5-1 is only an illustration of feed-forward computation."""
    inputs = [(17.4, y) for y in (21.4, 31.2, 41.0, 50.8)]
    hidden = [(39.6, y) for y in (19.7, 27.9, 36.1, 44.3, 52.5)]
    output = (61.2, 36.1)
    for x, title in [(17.4, '设计输入'), (39.6, '隐层特征'), (61.2, '单项预测')]:
        f.text(x, 10.7, title, 8.12, c='Sea' if x<20 else 'Sky' if x<50 else 'Ink',bold=True)
    for x in [28.5,50.4]:
        f.arrow((x-2.12,10.7),(x+2.12,10.7),'Muted',.63,size=1.17)
    for j in (0, 1, 3, 4, 2):  # Highlight h_3 and its incident edges last.
        for z in inputs:
            connection(f, z, hidden[j], 2.85, 2.85, j == 2)
        connection(f, hidden[j], output, 2.85, 3.6, j == 2)
    for i, (pos, feature) in enumerate(zip(inputs, ('进深', '窗台高', '窗墙比', '遮阳出挑')), 1):
        f.text(12.7, pos[1], feature, 8.05, 'east', 'Muted')
        f.circ(pos, 2.85, 'SeaLite', 'Sea', .72)
        f.text(*pos, rf'\(x_{i}\)', 8.8)
    for j, pos in enumerate(hidden, 1):
        f.circ(pos, 2.85, 'Sky' if j == 3 else 'SkyLite', 'Sky', .72)
        f.text(*pos, rf'\(h_{j}\)', 8.8, c='white' if j == 3 else 'Ink')
    f.circ(output, 3.6, 'Ink')
    f.text(*output, r'\(\hat y\)', 10.4, c='white')
    f.text(61.2, 44.4, r'\(U\) 或 \(R\)', 8.36, c='Muted')
    f.box(LEFT, 57.68, SPAN, 8.61,'SkyLite!42')
    f.text(35.3, 62, r'\(h_j=\phi\bigl(b_j+\sum_i W_{ji}x_i\bigr)'
                       r'\qquad \hat y=b_0+\sum_j v_j h_j\)', 8.7)
    f.text(LEFT, 73.7, r'输入和节点数仅为示意。深色线连接隐层节点 \(h_3\)。', 7.95, 'west')
    f.text(LEFT, 79.2, '输出为 UDI 或热环境可接受时长占比。', 7.95, 'west')


def gaussian_process(f, table):
    left, width = 84.7, 58.3
    X = lambda x: left + x * width
    Y = lambda y: BOTTOM - (y + 1.5) / 3 * HEIGHT
    f.text(RIGHT, 10.7, r'响应 \(f\)', 8.15, 'west')
    f.circ((89.2, 10.7), 1.08, 'Clay', 'white', .45)
    f.text(91.2, 10.7, '训练点', 7.85, 'west')
    f.seg((103.4, 10.7), (108.4, 10.7), 'Sky', 1.04)
    f.text(109.9, 10.7, '后验均值', 7.85, 'west')
    f.box(125.2, 9.42, 4.8, 2.56, 'Sky!20', 'Sky!62', .42)
    f.text(131.4, 10.7, r'\(\mu\pm2\sigma\)', 8.25, 'west')
    lower = [(X(x), Y(lo)) for x, _, lo, _ in table]
    upper = [(X(x), Y(hi)) for x, _, _, hi in table]
    f.poly(lower + upper[::-1], 'Sky!20')
    f.axis(left, TOP, width, HEIGHT, 0, 1, -1.5, 1.5,
           [0, .2, .4, .6, .8, 1], [SignedTick(i / 2) for i in range(-3, 4)], 7.76)
    precision_axes(f,X,Y,0,1,[i/2 for i in range(-3,4)],[.1,.3,.5,.7,.9])
    f.hl(Y(0), X(0), X(1),'Muted',.49,'dash pattern=on 1.35mm off .75mm')
    for curve in (lower, upper):
        f.line(curve, 'Sky!64', .50)
    # Rug marks project the seven synthetic training points onto the input axis.
    for i in SAMPLES:
        f.vl(X(i/100), BOTTOM-1.38, BOTTOM-.18, 'Clay', .95)
    mid=max((t for t in table if .41<t[0]<.7),key=lambda z:z[3]-z[2])
    xm,ym=X(mid[0]),Y(mid[1])
    upper_y=Y(mid[3])
    f.hl(upper_y,xm-.80,xm+.80,'Sky',.66)
    f.vl(xm,ym,upper_y,'Sky',.67,'densely dashed')
    f.text(xm-1.12,upper_y+3.73,r'\(2\sigma\)',8.28,'east','Sky',
           op='fill=Sky!20,inner sep=.09mm')
    f.line([(X(x), Y(m)) for x, m, _, _ in table], 'Sky', 1.19)
    for i, y in SAMPLES.items():
        f.circ((X(i / 100), Y(y)), 1.12, 'Clay', 'white', .62)
    f.text(left + width / 2, 64.1, r'无量纲输入 \(x\)', 8.1)
    f.text(RIGHT, 73.7, '取 7 个合成样本，先验均值为 0，方差为 1。', 7.95, 'west')
    f.text(RIGHT, 79.2, '平方指数核长度尺度 0.14，观测噪声标准差 0.06。', 7.95, 'west')


def learners():
    f = two_panels('learners', '人工神经网络（ANN）的前向计算',
                   '高斯过程回归（GPR）的后验分布')
    neural_network(f)
    gaussian_process(f, posterior())
    f.save()


# Each row contains UDI (%), DGI and thermal acceptability (%).
# These four candidates are illustrative.  No empirical data are used.
CASES = {'P': (60, 16, 75), 'Q': (72, 18, 75), 'R': (80, 24, 75), 'S': (68, 21, 75)}
COLORS = {'P': 'Sky', 'Q': 'Sea', 'R': 'Clay', 'S': 'Muted'}
PATTERNS = {'P': '', 'Q': 'dash pattern=on 2.2mm off .8mm',
            'R': 'dash pattern=on 2.5mm off .82mm on .45mm off .82mm'}


def criterion_losses():
    U, D, T = zip(*CASES.values())
    assert len(set(T)) == 1
    return {key: (F(max(U) - u, max(U) - min(U)), F(d - min(D), max(D) - min(D)))
            for key, (u, d, _) in CASES.items()}


CRITERIA = criterion_losses()


def loss(key, w):
    a, b = CRITERIA[key]
    return w * a + (1 - w) * b


def winners(w):
    scores = {k: loss(k, w) for k in CASES}
    return [k for k, s in scores.items() if s == min(scores.values())]


def frontier_data():
    """Compute all ties exactly, retaining only those on the lower envelope."""
    dominated = {k: [q for q, (a, b) in CRITERIA.items()
                     if a <= x and b <= y and (a < x or b < y)]
                 for k, (x, y) in CRITERIA.items()}
    assert dominated == {'P': [], 'Q': [], 'R': [], 'S': ['Q']}
    eligible = [k for k, d in dominated.items() if not d]
    assert CRITERIA == {'P': (1, 0), 'Q': (F(2, 5), F(1, 4)),
                        'R': (0, 1), 'S': (F(3, 5), F(5, 8))}
    breaks = []
    for p, q in combinations(eligible, 2):
        a, b = CRITERIA[p]
        c, d = CRITERIA[q]
        slope_diff = a - b - c + d
        if slope_diff:
            w = (d - b) / slope_diff
            if 0 < w < 1 and {p, q}.issubset(winners(w)):
                breaks.append(w)
    breaks.sort()
    assert breaks == [F(5, 17), F(15, 23)]
    assert winners(F(1, 2)) == ['Q']  # P and R also cross, above the envelope.
    bounds = [F(0), *breaks, F(1)]
    best = [winners((l + r) / 2)[0] for l, r in zip(bounds, bounds[1:])]
    assert best == eligible
    rows = []
    for w in sorted({F(i, 20) for i in range(21)}.union(breaks)):
        for k, case in CASES.items():
            rows.append([k, *case, int(k in eligible), *map(float, CRITERIA[k]),
                         w.numerator, w.denominator, f'{float(w):.12f}',
                         f'{float(loss(k, w)):.12f}', int(k in winners(w))])
    store_data('frontier',
               ['synthetic_candidate', 'UDI_pct', 'DGI', 'thermal_acceptable_pct',
                'nondominated', 'UDI_loss', 'DGI_loss', 'w_numerator', 'w_denominator',
                'daylight_weight_w', 'weighted_loss', 'minimum_loss_at_w'], rows)
    return bounds, best


def symbol(f, x, y, key, r=1.27):
    c = COLORS[key]
    if key == 'P':
        f.circ((x, y), r, c, 'white', .52)
    elif key == 'Q':
        f.box(x - r, y - r, 2 * r, 2 * r, c, 'white', .52)
    elif key == 'R':
        f.poly([(x, y - 1.34 * r), (x - 1.19 * r, y + r), (x + 1.19 * r, y + r)],
               c, 'white', .52)
    else:
        f.seg((x - r, y - r), (x + r, y + r), c, 1.18)
        f.seg((x - r, y + r), (x + r, y - r), c, 1.18)


def candidate_panel(f):
    left, width = 8, 60
    # The shaded quadrant is the region weakly worse than Q in both criteria.
    f.box(left, TOP, width * (72 - 56) / 28, HEIGHT * (26 - 18) / 12, 'SeaLite')
    X, Y = f.axis(left, TOP, width, HEIGHT, 56, 84, 14, 26,
                  range(56, 85, 4), range(14, 27, 2), 7.76)
    precision_axes(f,X,Y,56,84,range(14,27,2),range(58,84,4))
    for t in range(60,84,4):
        f.vl(X(t),TOP,BOTTOM,'Hair!53',.36,'densely dotted')
    f.text(LEFT, 10.7, 'DGI（越小越好）', 8.1, 'west')
    f.legend(39.8, 10.7, 'SeaLite', 'Q 支配的区域', fs=8.03)
    f.box(39.8,9.48,4.4,2.44,'none','Sea',.48,'densely dashed')
    f.text(55.7,50.5,'改善方向',7.9,'east','Muted',False,'fill=white,inner sep=.35mm')
    f.arrow((57.1,47.5),(64.35,53.5),'Muted',.78,size=1.82)
    f.line([(X(56), Y(18)), (X(72), Y(18)), (X(72), Y(26))], 'Sea', .65,
           'dash pattern=on 1.4mm off .8mm')
    f.arrow((X(68) + 1.6, Y(21) + 1.85), (X(72) - 1.65, Y(18) - 1.9),
            'Sea', .72, size=1.75)
    labels = {'P': (2.45, .0, 'west'), 'Q': (2.45, .0, 'west'),
              'R': (0, 4.37, 'center'), 'S': (-2.45, .0, 'east')}
    for key, (u, d, _) in CASES.items():
        x, y = X(u), Y(d)
        symbol(f, x, y, key)
        dx, dy, anchor = labels[key]
        f.text(x + dx, y + dy, f'{key} ({u}, {d})', 8.15, anchor, COLORS[key], True,
               'fill='+('SeaLite' if key=='S' else 'white')+',inner sep=.35mm')
    f.text(left + width / 2, 64.1, r'UDI（\%，越大越好）', 8.1)
    f.text(LEFT, 73.7, 'Q 比 S 的 UDI 高 4 个百分点，DGI 低 3。', 7.95, 'west')
    f.text(LEFT, 79.2, r'热环境可接受时长占比均为 75\%，不计权。', 7.95, 'west')


def weight_panel(f, bounds, best):
    left, width = 83.5, 59.5
    ticks = [0, .2, .4, .6, .8, 1]
    X, Y = f.axis(left, TOP, width, HEIGHT, 0, 1, 0, 1, ticks, ticks, 7.76)
    precision_axes(f,X,Y,0,1,ticks,[.1,.3,.5,.7,.9])
    # A light fill ends exactly at the analytical lower envelope.
    for key,l,r in zip(best,bounds,bounds[1:]):
        x0,x1=X(float(l)),X(float(r))
        f.poly([(x0,BOTTOM),(x0,Y(float(loss(key,l)))),
                (x1,Y(float(loss(key,r)))),(x1,BOTTOM)],COLORS[key]+'Lite!78')
    f.hl(Y(.2),X(0),X(1),'Hair!55',.36)
    f.hl(BOTTOM,X(0),X(1),'Muted',.55)
    f.text(RIGHT+.53, 10.7, '归一化损失（低者优先）', 8.0, 'west')
    for i, key in enumerate(best):
        x = 107.6 + 12.55 * i
        f.seg((x, 10.7), (x + 7.2, 10.7), COLORS[key], .88, PATTERNS[key])
        symbol(f, x + 3.6, 10.7, key, .94)
        f.text(x + 8.5, 10.7, key, 8.1, 'west', COLORS[key], True)
    for w in bounds[1:-1]:
        x = X(float(w))
        f.vl(x, TOP + 5.02, BOTTOM, 'Muted', .68, 'densely dashed')
        f.text(x, TOP + 2.1, rf'\(w={w.numerator}/{w.denominator}\)', 8.2)
    for key in best:
        f.seg((X(0), Y(float(loss(key, F(0))))), (X(1), Y(float(loss(key, F(1))))),
              COLORS[key], .84, PATTERNS[key])
    # Bold portions and the aligned labels identify the minimum loss.
    for key, l, r in zip(best, bounds, bounds[1:]):
        x0, x1 = X(float(l)), X(float(r))
        f.seg((x0, Y(float(loss(key, l)))), (x1, Y(float(loss(key, r)))),
              COLORS[key], 1.79)
        f.box(x0, 70.35, x1 - x0, 5.75, COLORS[key] + 'Lite')
        f.text((x0 + x1) / 2, 73.2, key + ' 优先', 8.23, c=COLORS[key], bold=True)
    for w in bounds[1:-1]:
        f.circ((X(float(w)), Y(float(loss(winners(w)[0], w)))), 1.02, 'white', 'Ink', .85)
    for key, x, y in [('P', .945, .851), ('Q', .919, .465), ('R', .055, .851)]:
        f.text(X(x), Y(y), rf'\(L_{{\mathrm{{{key}}}}}\)', 8.3, c=COLORS[key])
    f.text(left + width / 2, 64.1, r'采光权重 \(w\)（眩光权重为 \(1-w\)）', 8.1)
    f.text(left + width / 2, 79.2, '粗线为最低损失，圆圈处两方案并列最优。', 7.95)


def frontier():
    f = two_panels('frontier', '四个假设方案的非支配关系', '采光权重与方案选择')
    bounds, best = frontier_data()
    candidate_panel(f)
    weight_panel(f, bounds, best)
    f.save()


if __name__ == '__main__':
    learners()
    frontier()
