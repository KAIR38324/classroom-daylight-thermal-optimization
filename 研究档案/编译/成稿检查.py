"""Validate the fixed two-chapter PDF, its PDF links and the literature ledger.
Run build.py --record and 生成索引.py before this. No external services needed.
"""
from pathlib import Path
import re, json, csv, collections, hashlib, sys
import pymupdf as fitz
import pikepdf
import numpy as np

D=Path(__file__).resolve().parent
BASE=D.parents[1]
P=BASE/'论文工程'
checkpath=BASE/'面向光热性能权衡的中小学教室优化设计研究_前两章.pdf'
def read(f): return f.read_text(encoding='utf-8-sig')
def load(f): return json.loads(read(D/f))
def clean(s):return re.sub(r'\s+', '',s)
def require(z,s):
    if not z:raise RuntimeError(s)
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def check():
    audit=load('编译核对.json')
    digest=hashfile(checkpath)
    require(audit['sha256']==digest,'PDF 已变化，请同步编译核对记录。')
    require(all(audit[k]==0 for k in ['Overfull','undefined','Missing character','multiply defined','Warning']),'日志需检查')
    order=load('文献编号.json')
    with (BASE/'研究档案/文献/引文与证据.csv').open(encoding='utf-8-sig',newline='') as io:rows=list(csv.DictReader(io))
    recorded={rec['引用键']:int(rec['正文序号']) for rec in rows if rec['正文序号'].isdigit()}
    used=[v for v in rows if v['引用键'] in recorded]
    lit=[v for v in used if '1.2.' in v['引用小节']]
    require(recorded==order and len(set(recorded.values()))==len(order),'文献编号与索引不一致')
    require(set(re.findall(r'(?m)^@\w+\{([^,]+),',read(P/'references.bib')))==set(order),'参考文献库变化')
    require(len({r['引用键'] for r in rows})==len(rows),'索引有重复引用键')
    doi=[r['DOI'].lower().strip() for r in rows if r['DOI']]
    require(len(set(doi))==len(doi),'索引中有重复 DOI')
    with pikepdf.open(checkpath) as document:
        messages=document.check_pdf_syntax()
        require(not messages,'PDF 结构诊断 '+str(messages[:2]))
        require('/AA' not in document.Root and '/AcroForm' not in document.Root,'检测到动作或交互表单')
        require(not document.is_encrypted and not document.attachments,'加密或附件')
        require('/JavaScript' not in document.Root.get('/Names',{}),'PDF 附有脚本')
    with fitz.open(checkpath) as d:
        meta=d.metadata
        require(not meta.get('author') and not d.get_xml_metadata() and not d.embfile_count(),'作者或额外元数据')
        toc=d.get_toc()
        start={z.split()[0]:v for h,z,v in toc if h<=2}
        b1=start['1'];b2=start['2'];refs=start['参考文献']
        require(1<b1<b2<refs<=len(d) and all(1<=v<=len(d) for h,z,v in toc),'章起始位置')
        require([t for h,t,v in toc if re.match(r'^\d+ ',t) and h==1]==['1 绪论','2 教室光热性能与优化设计的理论基础'],'章节标题')
        names=d.resolve_names()
        require({a[5:] for a in names if a.startswith('cite.')}==set(order),'PDF 文献目标不完整')
        require(all(0<=v.get('page',-1)<len(d) for v in names.values()),'无效内部目标')
        fontlist={}; internal=0;external=set();radiance=[];refs_at={};printed=[];spans=[]
        visuals={'figure':[],'table':[]}
        for p in d:
            k=p.number+1
            require(abs(p.rect.width-595.276)<.4 and abs(p.rect.height-841.89)<.4 and p.rotation==0, f'第{k}页纸型')
            require(not p.get_images(full=True) and not p.get_image_info(),f'第{k}页有栅格图像')
            require(p.first_annot is None and p.first_widget is None,f'第{k}页含批注或表单')
            text=p.get_text()
            printed.append(text)
            if k>=b1:
                require(text.strip().splitlines()[-1].strip()==str(k-b1+1),f'第{k}页页码')
            if k>=refs:
                for idx in re.findall(r'(?m)^\s*\[(\d+)\]\s*$',text):
                    require(int(idx) not in refs_at,'重复参考文献编号 '+idx)
                    refs_at[int(idx)]=p.number
            for f in p.get_fonts(full=True):fontlist[f[0]]=f[3]
            for a in p.get_links():
                if a['kind']==fitz.LINK_URI:
                    require(k>=refs and a['uri'].startswith('https://'),'请核对外链')
                    external.add(a['uri'])
                else:
                    require(a['kind'] in [fitz.LINK_GOTO,fitz.LINK_NAMED] and 0<=a.get('page',-1)<len(d),'失效或未知类型链接')
                    t=a.get('nameddest')
                    if t:
                        require(t in names and names[t]['page']==a['page'], '链接目标不一致 '+t)
                        key=t.split('.')[0]
                        if k<b1 and key in visuals and t not in visuals[key]:visuals[key].append(t)
                    internal+=1
            pix=p.get_pixmap(dpi=144,colorspace=fitz.csGRAY,alpha=False,annots=False)
            data=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width)
            ink=int((data<220).sum())
            require(ink>1000 and all(m.min()>245 for m in (data[:28,:],data[-28:,:],data[:,:28],data[:,-28:])),f'第{k}页疑似空白或触及页边')
            radiance.append(ink)
            spans += [w for w in p.get_text('words') if w[0]<0 or w[1]<0 or w[2]>p.rect.width or w[3]>p.rect.height]
        require(not spans,'文字框超出页面')
        require(all(d.extract_font(x)[3] for x in fontlist),'缺少嵌入字库')
        require(set(refs_at)==set(range(1,len(order)+1)) and all(names['cite.'+k]['page']==refs_at[v] for k,v in order.items()),'条目编号与引文跳转页不符')
        scan=clean('\n'.join(printed)+str(meta)+str(toc)+str(external))
        leak=re.search(r'wxid_|郑州大学|MOO_daylight|dgi-claude-code-handoff|[a-z]:[\\/]{1,2}Users[\\/]|@(?:qq|163|gmail)\.|论文工程|\.docx|待核实|待补充|待插图|TODO|\?\?|\ufffd',scan,re.I)
        private_terms=BASE/'.local-only'/'pdf-identity-terms.txt'
        if private_terms.is_file():
            terms=[clean(t).casefold() for t in read(private_terms).splitlines() if clean(t)]
            require(not any(t in scan.casefold() for t in terms),'请核对本机指定的身份线索。')
        require(not leak,'出现身份线索或占位符，请检查')
        counts={}
        for kind,targets in visuals.items():
            typ='图' if kind=='figure' else '表'
            pages=[names[t]['page']+1 for t in targets]
            require(set(targets)=={k for k in names if k.startswith(kind+'.')},'目录目标不全 '+kind)
            nums=collections.Counter()
            for k in pages:
                ch=1 if k<b2 else 2
                nums[ch]+=1
                require((typ+str(ch)+'.'+str(nums[ch])) in clean(printed[k-1]),'图表目录与题注所在页不符 '+str(k))
            counts[typ]={'第一章':nums[1],'第二章':nums[2],'综述':sum(start['1.2']<=n<start['1.3'] for n in pages),'页序':pages}
        sheets = [k for k in counts['图']['页序'] if k>=b2]
        samples = {'2.1':[(87,0),(0,76),(14.5,0)],'2.2':[(91,0),(0,36),(14.5,0)],
                   '2.4':[(76,0),(0,36)],'2.14':[(58,0),(0,76/1.5),(0,15)]}
        checks=0
        for number,expected in samples.items():
            page=d[sheets[int(number.split('.')[1])-1]-1]
            lines=[it for path in page.get_drawings() for it in path['items'] if it[0]=='l']
            mm=[(abs(a.x-b.x)*25.4/72,abs(a.y-b.y)*25.4/72) for _,a,b in lines]
            for w,h in expected:
                require(any(abs(w-i)<.01 and abs(h-j)<.01 for i,j in mm),'图纸缩放异常 '+number)
                checks+=1
        eq=[z for z in names if z.startswith('equation.')]
        for em in eq:
            v=names[em]['page']
            require('('+em[len('equation.'):]+')' in clean(printed[v]),'公式页码 '+em)
        def languages(seq):return dict(collections.Counter(a['语种'] for a in seq))
        return {'sha256':digest,'PDF总页数':len(d),'A4及144dpi灰度渲染通过':len(radiance),
                'PDF起始页':{k:start[k] for k in ['1','1.2','1.3','2','2.5','参考文献']},
                '书签':len(toc),'有效内部链接':internal,'参考文献中不同外部网址':len(external),
                '内嵌字体资源':len(fontlist),'栅格图片':0,'附件批注及表单':0,
                'PDF属性署名':meta.get('author') or '空','结构诊断条数':len(messages),
                '公式':len(eq),'图表':counts,'工程图纸面线长抽查':checks,'题录总数':len(rows),'登记DOI':len(doi),
                '实引':len(used),'已引语种':languages(used),'综述去重':len(lit),'综述语种':languages(lit),
                '核对文献着陆页':len(refs_at),'未解析引用和缺字':0,'溢出':audit['Overfull'],'松排提示':audit['loose_boxes']}

if __name__=='__main__':
    rec=check()
    print(json.dumps(rec,ensure_ascii=False))
    if '--record' in sys.argv:
        (D/'成稿检查.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
