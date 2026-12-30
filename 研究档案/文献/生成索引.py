"""Generate the local searchable reading index from the archived references.
Library and project remain local. The index itself needs no server or network.
"""
import html, re, json, csv, collections
from pathlib import Path
from urllib.parse import urlparse

D=Path(__file__).resolve().parent
R=D.parent
P=R.parent/'论文工程'
def read(p): return p.read_text(encoding='utf-8-sig')
def esc(t):return html.escape(str(t),quote=True)
def text(t):
    return t.replace('{','').replace('}','').replace(r'\&','&').replace(r'\%','%').replace('--','–').strip()
def items(raw):
    for block in re.split(r'(?m)(?=^@\w+\{)',raw):
        m=re.match(r'@(\w+)\{([^,]+),',block)
        if m:
            kind,key=m.groups()
            f=dict((n.lower(),text(s)) for n,s in re.findall(r'(?s)(\w+)\s*=\s*\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}',block))
            yield key,kind,f

def safe_link(u):
    return u if urlparse(u).scheme in ('http','https') else ''

def anchor(u,s):
    return '<a rel="noreferrer noopener" target="_blank" href="'+esc(u)+'">'+esc(s)+'</a>'

LA={'chinese':'中文教室与设计研究','methods':'预测、优化与语言模型','core':'规范、模拟与气象','school':'教室与环境实证','design':'建筑设计与政策','supplement':'增补原文核对'}
TYPES={'article':'期刊','phdthesis':'博士论文','inproceedings':'会议','mastersthesis':'硕士论文','book':'专著','standard':'标准','online':'网络文献','dataset':'气象数据'}
records={};notes=collections.defaultdict(list)
for stem in LA:
    for k,kind,f in items(read(D/(stem+'.bib'))):
        assert k not in records,k
        assert f.get('title') and f.get('year'),(k,f)
        records[k]=(kind,stem,f)
    for ln in read(D/(stem+'.md')).splitlines():
        if ln.startswith('|') and re.match(r'\|\s*\x60\w+\x60',ln):
            cells=[a.strip() for a in ln.strip('|').split('|')]
            notes[cells[0].strip(chr(96))].append((stem,'　'.join(cells[1:])))
        elif ln.startswith(chr(96)+'cswd'+chr(96)):
            notes['cswd'].append((stem,'[气象资料来源](https://www.climate.onebuilding.org/sources/default.html)　郑州 570830 和安阳 538980 标准气象年。两站各 8 760 个小时，由逐时数据汇总得到本稿图 1.2 的月度值。仅作气候背景。'))
        elif ln.startswith('- '):
            for k in re.findall(r'\x60(\w+)\x60',ln):
                # The summary files occasionally mention a source alongside another.
                if k in records:
                    notes[k].append((stem,ln[2:]))
def annotation(k,stem):
    ll=[];links=[]
    for area,v in notes[k]:
        if k=='mtChen2026ZZ' and area=='methods':
            v='郑州教室分项代理、优化及语言偏好研究。南北向均有独立模型，南向进入论文报告的寻优与聚类。'
        if k=='zhWang2017Qinghai' and area=='supplement':v=v.split(chr(96)+'zhJiang')[0]
        if k=='zhJiang2022Luoyang' and area=='supplement':v=v.split(chr(96)+'zhJiang')[-1].split(chr(96))[-1]
        for title,url in re.findall(r'\[([^]]+)\]\((https?://(?:[^\s()]|\([^()]*\))+)\)',v):
            url=url.rstrip('。')
            if safe_link(url):links.append((title,url))
        v=re.sub(r'\[([^]]+)\]\((?:[^()\s]|\([^)]*\))*\)',r'\1',v)
        v=v.replace(chr(96),'').replace('**','')
        if area in ('design','chinese','core','school','methods') and '　' in v:
            v=v.split('　',1)[1]
        if v.strip():ll.append(v.strip())
    return ' '.join(ll),links

# Chapter numbers follow the actual order in each main chapter file.
sections=collections.defaultdict(list)
for ch in (1,2):
    sec=sub=0
    chtext=read(P/'chapters'/f'ch0{ch}.tex')
    for inc in re.findall(r'\\input\{([^}]+)\}',chtext):
        for line in read(P/(inc+'.tex')).splitlines():
            if line.startswith(r'\section{'):sec+=1;sub=0
            if line.startswith(r'\subsection{'):sub+=1
            where=f'{ch}.{sec}'+(f'.{sub}' if sub else '')
            for bit in re.findall(r'\\(?:cite|onlinecite)\{([^}]+)\}',line.split('%  ')[0]):
                for k in bit.split(','):
                    if where not in sections[k.strip()]:sections[k.strip()].append(where)

ix=R/'编译'/'文献编号.json'
if ix.is_file():order=json.loads(read(ix))
else:
    aux=read(P/'build/main.aux')
    order={k:int(id) for k,id in re.findall(r'\\bibcite\{([^}]+)\}\{\{(\d+)\}',aux)}
assert set(order)==set(sections)==set(k for k,t,r in items(read(P/'references.bib')))
assert sorted(order.values())==list(range(1,len(order)+1))
assert not set(sections)-set(records)
data=[];cards=[]
for k in sorted(records,key=lambda a:(order.get(a,1000),a)):
    kind,stem,f=records[k]
    yr=int(f['year'][:4])
    pos=order.get(k,0)
    lang='中文' if re.search('[一-鿿]',f['title']+f.get('journal','')) else '外文'
    loc='、'.join(sections[k])
    ana,links=annotation(k,stem)
    if not ana:print('核查卡需完善',k)
    title=f['title']
    authors=f.get('author',f.get('editor','')).split(' and ')
    display='、'.join(authors[:3])+(' 等' if len(authors)>3 else '')
    where='，'.join(x for x in [f.get('journal',f.get('booktitle',f.get('school',f.get('publisher','')))),str(yr),f.get('volume','')+('('+f['number']+')' if f.get('number') else ''),f.get('pages','')] if x)
    url=safe_link(f.get('url',''))
    doi=f.get('doi','')
    listed=collections.OrderedDict()
    if doi:listed['https://doi.org/'+doi]='DOI'
    if url:listed[url]='原文或题录'
    for a,u in links:
        if u not in listed:listed[u]=a if len(a)<12 else ('来源入口' if not listed else '补充入口')
    links_txt=' '.join(anchor(u,n) for u,n in list(listed.items())[:4])
    links_txt+=' <a href="'+stem+'.md">核查卡</a>'
    data.append([pos or '',k,lang,yr,TYPES[kind],LA[stem],title,' / '.join(authors),where,loc,doi,' | '.join(listed),ana])
    badge=f'[{pos}]' if pos else '备查'
    use='正文 '+loc if loc else '扩展阅读，未列入本次参考文献'
    region='综述' if any(i.startswith('1.2.') for i in sections[k]) else '其他'
    phase='至 1999 年' if yr<2000 else '2000–2009' if yr<2010 else '2010–2019' if yr<2020 else '2020–2024' if yr<2025 else '2025–2026'
    cards.append(f'''<article id="{k}" data-lang="{lang}" data-yr="{yr}" data-ref="{1 if pos else 0}" data-range="{phase}" data-scope="{region}" data-kind="{TYPES[kind]}">
<div class="n">{badge}</div><div class="body"><div class="meta">{esc(use)}　·　{lang}　·　{TYPES[kind]}　·　{esc(k)}</div>
<h3>{esc(title)}</h3><div class="origin">{esc(display)}　{esc(where)}</div>
<div class="evidence">{esc(ana)}</div><nav>{links_txt}</nav></div></article>''')
print('文献总数、引用、综述',len(data),len(order),sum(1 for k in sections if any(a.startswith('1.2.') for a in sections[k])))
print('正文语言分组',dict(collections.Counter(r[2] for r in data if r[0])))
with (D/'引文与证据.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow('正文序号 引用键 语种 年份 类型 来源组 题名 署名 出处 引用小节 DOI 链接 核查内容及边界'.split())
    for row in data:w.writerow([("'"+a if isinstance(a,str) and a.startswith(('=','+','-','@')) else a) for a in row])

def options(val):
    return ''.join('<option>'+esc(x)+'</option>' for x in val)
header="""<!doctype html><html lang="zh-Hans"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>普通教室光热性能与优化设计 · 文献核对</title>
<style>
:root{color-scheme:light;--ink:#20333f;--mute:#485e6a;--blue:#145a7e;--sea:#006e61;--paper:#fff}
*{box-sizing:border-box}
body{font:16px/1.75 "Microsoft YaHei",sans-serif;max-width:1200px;background:#f7f8f8;margin:auto;padding:42px 4vw;color:var(--ink)}
h1{font-size:clamp(21px,3vw,32px);font-weight:600;letter-spacing:.025em;margin:4px 0}
header{padding-bottom:12px;border-top:3px solid var(--ink);padding-top:18px}
header>span,.meta{color:var(--sea);font-size:.87rem;letter-spacing:.02em}
h3{margin:.36em 0;font-family:"Times New Roman","SimSun",serif;font-size:1.23rem;line-height:1.42;overflow-wrap:anywhere}
p,.origin{font-size:.95rem;color:var(--mute)}p{margin:6px 0}a{color:var(--blue);text-underline-offset:4px}
nav{display:flex;flex-wrap:wrap;gap:5px 20px;font-size:.87rem}
.tools{display:flex;gap:6px;flex-wrap:wrap;align-items:center;padding:12px 0;background:#f7f8f8;position:sticky;top:0;border-block:1px solid #b1bcc1;z-index:1}
input,select,button{background:white;color:var(--ink);border:1px solid #99abb6;border-radius:3px;padding:7px;font:inherit;font-size:.9rem}input{flex:auto;min-width:10em}
button{cursor:pointer;color:white;background:var(--blue);border-color:var(--blue)}article{display:grid;grid-template-columns:52px 1fr;column-gap:12px;background:#fff;border-bottom:1px solid #d9e0e3;padding:20px 20px 19px}
article[hidden]{display:none}.evidence{margin:9px 0;font-size:.96rem;overflow-wrap:anywhere}.n{color:var(--blue);font-weight:600;font-variant-numeric:tabular-nums}
#count{color:var(--mute);margin:9px 0;font-size:.9rem}article:target{outline:2px solid #178474;scroll-margin-top:146px}
@media(max-width:730px){.tools{position:static}article{grid-template-columns:1fr}.n{margin-bottom:.3em}}
@media print{body{background:white;font-size:10pt;padding:0}article{break-inside:avoid;padding:6px 0}.tools,nav{display:none}}
</style><header><span>建筑学 · 研究档案</span><h1>普通教室光热性能与优化设计文献核对</h1>
<p>方括号内编号与合并稿参考文献对应。选择“综述”可筛出第 1.2 节用到的来源。点击来源链接或 DOI 可查看题录或原文，核查卡保留原始摘记与适用边界。</p>
<p>编入正文 @@N@@ 条，另存备查 @@X@@ 条。范围为本次叙述性综述建立的记录，不据此估算领域发文量。语种按条目所载标题和刊名区分。</p>
<nav><a href="引文与证据.csv">导出表格</a><a href="../../论文工程/图纸/插图索引.html">查看图纸</a><a href="../../论文工程/references.bib">BibTeX</a></nav></header>
<div class="tools">
<input type="search" aria-label="检索" id="q" placeholder="作者、题名、编号、方法或地点">
<select aria-label="范围" id="scope"><option value="all">全部来源</option><option value="cited">正文引用</option><option value="综述">综述</option><option value="reserve">仅备查</option></select>
<select id="lang" aria-label="语种"><option value="">全部语种</option><option>中文</option><option>外文</option></select>
<select id="range" aria-label="年代"><option value="">全部年代</option>"""+options(['至 1999 年','2000–2009','2010–2019','2020–2024','2025–2026'])+"""</select>
<select id="kind" aria-label="类型"><option value="">全部类型</option>"""+options(TYPES.values())+"""</select>
<button id="reset" type="button">重置</button></div><div id="count" aria-live="polite"></div><main>"""
end="""</main>
<script>
const el=x=>document.getElementById(x),list=[...document.querySelectorAll("article")];
for(const item of list){item.searchText=(item.textContent+" "+[...item.querySelectorAll("a")].map(a=>a.getAttribute("href")).join(" ")).toLowerCase()}
function update(){
 const queries=el('q').value.trim().toLowerCase().split(/\\s+/), scope=el('scope').value;
 let n=0,nc=0,nr=0;
 for(const item of list){
 const d=item.dataset;
 const pass=queries.every(q=>item.searchText.includes(q))&&["lang","range","kind"].every(x=>!el(x).value||el(x).value===d[x])
   &&(scope==='all'||(scope==='综述'&&d.scope==='综述')||(scope==='cited'&&d.ref==='1')||(scope==='reserve'&&d.ref==='0'));
 item.hidden=!pass;if(pass){n++;nc+=Number(d.ref);nr+=Number(d.scope==='综述')}
 }
 el('count').textContent='当前 '+n+' 条　正文引用 '+nc+' 条　其中综述 '+nr+' 条';
}
document.querySelector('.tools').addEventListener('input',update);
el('reset').onclick=()=>{el('q').value='';for(const x of ['scope','kind','range','lang'])el(x).selectedIndex=0;update()};
update();
</script></html>"""
(D/'文献索引.html').write_text(header.replace('@@N@@',str(len(order))).replace('@@X@@',str(len(data)-len(order)))+'\n'.join(cards)+end,encoding='utf8')
