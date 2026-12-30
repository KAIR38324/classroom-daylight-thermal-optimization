"""Make the offline figure catalogue. Python 3.10+ and PyMuPDF. XeLaTeX on PATH.
The construction sheets keep native SVG text, groups and layers from cadplates.py.
Other drawings are exported as font-independent PDF paths from the very same
TikZ inputs as the thesis. Their editable text lives in the .tex and .py files.
"""
from pathlib import Path
import subprocess, re, html, sys, os
import xml.etree.ElementTree as ET
try:
    import pymupdf as fitz
except ImportError:
    import fitz
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'图纸'
D=None
CAD={'cadplan','cadsection','cadelevation','litobservations','litwindows','beam'}
OUT.mkdir(exist_ok=True)
def readtex(path):
    s=path.read_text(encoding='utf-8-sig')
    return re.sub(r'\\input\{([^}]+)\}',lambda m:readtex(ROOT/(m[1]+'.tex')),s)
arts=[]
for ch in [1,2]:
    s=readtex(ROOT/'chapters'/f'ch0{ch}.tex')
    rows=re.findall(r'\\art(?:\[[^]]+\])?\{([\w-]+)\}\{([^{}]+)\}',s)
    for i,(key,title) in enumerate(rows,1):
        arts.append((ch,i,key,title))
assert len(set(x[2] for x in arts))==len(arts)
def plotbook():
    text=r"""% Only an intermediate for SVG export.
\documentclass[master]{zzuthesis}
\usepackage{docutils}
\input{setup}
\begin{document}
\pagestyle{empty}
\centering
"""
    for ch,i,key,title in arts:
        text+='\\input{figures/'+key+'}\\par\\clearpage\n'
    text+='\\end{document}\n'
    (D/'vectors.tex').write_text(text,encoding='utf-8')
    cmd=['xelatex','-interaction=nonstopmode','-halt-on-error','-no-shell-escape','-output-directory='+D.name,D.name+'/vectors.tex']
    pr=subprocess.run(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if pr.returncode:
        sys.exit(pr.stdout.decode('utf-8','replace')[-900:])
    log=(D/'vectors.log').read_text(encoding='utf-8',errors='replace')
    if re.search(r'Overfull \\[hv]box|Missing character:',log):sys.exit('Review vectors.log')
def export():
    d=fitz.open(D/'vectors.pdf');assert len(d)==len(arts)
    for (ch,i,key,title),p in zip(arts,d):
        file=OUT/(key+'.svg')
        if key not in CAD:
            # Preserve the figure canvas, extending any ink that crosses its nominal boundary.
            src=(ROOT/'figures'/(key+'.tex')).read_text(encoding='utf-8')
            wh=re.search(r'bounding box\]\s*\(0,0\) rectangle \(([\d.]+),\s*([\d.]+)\)',src)
            if not wh:raise ValueError(key)
            unit=72/25.4
            w,h=map(float,wh.groups())
            left=(p.rect.width-w*unit)/2
            box=fitz.Rect(left,38*unit,left+w*unit,(38+h)*unit)
            for mode,rect in p.get_bboxlog():
                if mode in ('fill-text','stroke-text','fill-path','stroke-path'):
                    box.include_rect(rect)
            box=box+(-1.4,-1.4,1.4,1.4)
            p.set_cropbox(box)
            s=p.get_svg_image(text_as_path=True)
            s=re.sub(r'width="[^"]+" height="[^"]+"',f'width="{p.rect.width/unit:.4f}mm" height="{p.rect.height/unit:.4f}mm"',s,count=1)
            a=s.index('>',s.index('<svg'))+1
            s=s[:a]+'\n<title>'+html.escape(f'图 {ch}.{i}  {title}')+'</title>\n'+s[a:]
            file.write_text(s,encoding='utf-8')
        root=ET.parse(file).getroot()
        assert root.tag.endswith('svg') and len(root)>0
        assert not list(root.iter('{http://www.w3.org/2000/svg}image'))
    d.close()
def catalogue():
    # No third-party fonts, network requests or scripts.
    cards=[]
    refs={
       'room':['seat_layout'],'cadplan':['seat_layout'],'climate':['climate','sources'],
       'litthermal':['litthermal_difference','litthermal_seasons'],
       'litmodels':['litmodels'],'litdomain':['litdomain'],'littrade':['littrade'],
       'aperture':['area_bound'],'sun':['solar'],'udi':['udi_example'],'hours':['thermal_example'],
       'twins':['rise'],'learners':['learners'],'lhs':['lhs_example'],'frontier':['frontier'],
       'beam':['beam','beam_columns','beam_desks','beam_bands']}
    source={}
    for script,tags in {'architecture':'room','intro':'roles route corridors',
        'envelope':'climate aperture sun','litcad':'litwindows litobservations',
        'litplots':'littrade litmodels litdomain litthermal','cadplates':'cadplan cadsection cadelevation',
        'measures':'udi hours sight','choices':'lhs twins preference','technical':'learners frontier',
        'beam':'beam'}.items():
        for tag in tags.split():source[tag]=script
    localized={'beam':'总量','beam_columns':'各列','beam_bands':'窗洞投影','beam_desks':'逐桌',
        'litthermal_seasons':'季节','litthermal_difference':'温差','sources':'气象来源'}
    for ch,i,k,t in arts:
        acts='<a href="'+k+'.svg">SVG</a> <a href="../figures/'+k+'.tex">图源</a>'
        if k in CAD:acts+=' <a href="'+k+'.dxf">DXF</a>'
        links=[f'<a href="../scripts/{source[k]}.py">制图脚本</a>']
        assert (ROOT/'scripts'/(source[k]+'.py')).is_file()
        for item in refs.get(k,[]):
            assert (ROOT/'data'/(item+'.csv')).is_file()
            links.append(f'<a href="../data/{item}.csv">{localized.get(item,"数据")} CSV</a>')
        if k.startswith("lit") or k in ("roles","corridors"):
            links.append('<a href="../../研究档案/文献/文献索引.html">文献核对</a>')
        bottom='<footer>'+' '.join(links)+'</footer>'
        title=html.escape(t)
        cards.append(f"""<article id="{k}"><header><span>图 {ch}.{i}</span><h2>{title}</h2><nav>{acts}</nav></header>
<a href="{k}.svg"><img src="{k}.svg" alt="{title}"></a>{bottom}</article>""")
    markup="""<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>中小学教室光热性能优化设计研究 · 插图索引</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:2.7rem 4%;max-width:1530px;background:#eef1f2;color:#20333f;
font:16px/1.62 "Microsoft YaHei","PingFang SC",sans-serif}h1{font-size:1.65rem;margin:.4em 0}
h2{font-size:1rem;margin:0;font-weight:600}p{font-size:.93rem;color:#50626d;max-width:62em}
a{color:#155e7e;text-underline-offset:3px}nav{display:flex;gap:.8em;margin-left:auto;font-size:.86em}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,510px),1fr));gap:18px}
article{background:#fff;border:1px solid #d9e1e3;padding:20px}header{display:flex;flex-wrap:wrap;align-items:baseline;gap:.7em;padding-bottom:12px;border-bottom:1px solid #e5ecee;margin-bottom:19px}span{color:#007668;font-variant-numeric:tabular-nums}
footer{padding-top:10px;margin-top:auto;border-top:1px solid #e5ecee;font-size:.84rem;display:flex;flex-wrap:wrap;gap:.8em}article{display:flex;flex-direction:column}article>a{display:block;margin:auto 0 1em}img{width:100%;height:auto;display:block}article>a{cursor:zoom-in}@media print{article{break-inside:avoid;margin:0 0 1rem}nav{display:none}main{display:block}body{background:white}}
</style>
<h1>中小学教室光热性能优化设计研究 · 插图索引</h1>
<p>按论文顺序排列。点击图面可打开矢量原图。六张图附可分层编辑的 DXF。第二章平、立、剖三图以毫米为模型单位，图纸按 1∶100 绘制。直射范围分析图中平面按 1∶150 绘制，局部放大图为 1∶40。第一章两张文献分析图只示意空间关系，不供量取工程尺寸。其余图的可编辑文字和计算依据保留在图源、绘图脚本与数据表中。浏览器会按屏宽缩放，请以图中标注尺寸及比例尺为准。</p><main>"""
    (OUT/'插图索引.html').write_text(markup+'\n'.join(cards)+'</main></html>',encoding='utf-8')
if __name__=='__main__':
    import tempfile
    with tempfile.TemporaryDirectory(dir=ROOT,prefix='zzu-svg-') as folder:
        D=Path(folder).resolve()
        assert D.parent==ROOT and D.name.startswith('zzu-svg-')
        plotbook();export();catalogue()
    print(f'Validated {len(arts)} vector SVG figures, of which {len(CAD)} have CAD sources.')
