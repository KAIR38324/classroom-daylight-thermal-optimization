"""Compile this anonymous two-chapter edition from a clean local work folder.
Usage: python -B build.py
The optional PyMuPDF check adds PDF inspection to the TeX log and citation checks.
"""
from pathlib import Path
import os, re, shutil, subprocess, tempfile, hashlib, sys, json

ROOT = Path(__file__).resolve().parent
TARGET = ROOT.parent / "面向光热性能权衡的中小学教室优化设计研究_前两章.pdf"

def run_process(args):
    r = subprocess.run(args, cwd=ROOT, env={**os.environ,'max_print_line':'750'},
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    msg = r.stdout.decode("utf-8","replace")
    if r.returncode:
        raise RuntimeError("命令执行失败 " + " ".join(args) + "\n" + msg[-2600:])
    return msg

def validate(d):
    log=(d/'main.log').read_text(encoding='utf8',errors='replace')
    bib=(d/'main.blg').read_text(encoding='utf8',errors='replace')
    flags=[s for s in log.splitlines() if re.search(
        r'^!|Overfull \\[vh]box|Missing character:|undefined (?:references|citations)|'
        r'(?:Citation|Reference) .* undefined|multiply defined|Rerun to get|Label\(s\) may have changed|'
        r'Citation\(s\) may have changed|^.*? Error:|LaTeX Font Warning:',s,re.I)]
    flags.extend(s for s in bib.splitlines() if re.search(r'Warning--|error message|^I couldn.t',s))
    if flags:
        raise RuntimeError("排版日志仍有问题\n"+"\n".join(flags[:10]))
    aux=(d/'main.aux').read_text(encoding='utf8')
    citations={k for chunk in re.findall(r'\\citation\{([^}]+)\}',aux) for k in chunk.split(',')}
    labels=re.findall(r'\\bibcite\{([^}]+)\}\{\{(\d+)\}',aux)
    if not citations or set(k for k,v in labels)!=citations:
        raise RuntimeError('引文与参考文献没有一一对应')
    pdf=d/'main.pdf'
    if not pdf.exists() or pdf.stat().st_size<40960 or pdf.read_bytes()[:5]!=b'%PDF-':
        raise RuntimeError("输出文件不可读")
    try:
        import pymupdf as fitz
    except ImportError:
        try:import fitz
        except ImportError:fitz=None
    if fitz is not None:
        with fitz.open(pdf) as f:
            if f.metadata.get("author") or f.embfile_count() or f.needs_pass:
                raise RuntimeError("匿名属性或附件待检查")
            toc=f.get_toc()
            pages=[p.get_text() for p in f]
            body="\n".join(pages)
            if any(s in body for s in ('??','\ufffd','TODO','待核实','此处插图')):
                raise RuntimeError("存在未解析引用、缺失字符或临时说明")
            if any(p.first_annot is not None or p.first_widget is not None for p in f):
                raise RuntimeError("文中仍有评注或表单")
            if len({v for _,v,_ in toc if v.startswith(('1 ','2 '))})!=2:
                raise RuntimeError("目录章数与节选范围不符")
            if any((not 0<=a.get('page',-1)<len(f)) for p in f for a in p.get_links() if a['kind'] in [1,4]):
                raise RuntimeError("存在失效的内部链接")
            refstart=next(i for n,t,i in toc if t.strip()=='参考文献')
            indices=[int(m) for m in re.findall(r'(?m)^\s*\[(\d+)\]\s*$',"\n".join(pages[refstart-1:]))]
            if indices!=list(range(1,len(citations)+1)):
                raise RuntimeError(f"文献编号需检查。可识别编号数 {len(indices)}，引用数 {len(citations)}")
            print(f"复核通过，共 {len(f)} 页，实际引用 {len(citations)} 条。",flush=True)
    else:print("未安装 PyMuPDF，已检查编译日志和引文键。")
    return pdf

def main():
    if not all(shutil.which(t) for t in ('xelatex','bibtex')):
        sys.exit("需安装带中文支持的 TeX Live，确保 xelatex 与 bibtex 在 PATH 中。")
    with tempfile.TemporaryDirectory(prefix='zzu-build-',dir=ROOT) as path:
        d=Path(path).resolve()
        if d.parent!=ROOT or not d.name.startswith('zzu-build-'):raise ValueError(d)
        args=['xelatex','-interaction=nonstopmode','-halt-on-error','-file-line-error',
              '-no-shell-escape','-output-directory='+d.name,'main.tex']
        for i,cmd in enumerate([args,['bibtex',d.name+'/main'],args,args],1):
            print(f"[{i}/4] {cmd[0]}",flush=True)
            msg=run_process(cmd)
        if 'Rerun to get' in msg or 'may have changed' in msg:
            run_process(args)
        pdf=validate(d)
        if '--check' in sys.argv:
            print("仅验证，保留原有交付文件。")
            return
        if '--record' in sys.argv:
            rec=ROOT.parent/'研究档案'/'编译'
            rec.mkdir(parents=True,exist_ok=True)
            aux=(d/'main.aux').read_text(encoding='utf8')
            order={k:int(v) for k,v in re.findall(r'\\bibcite\{([^}]+)\}\{\{(\d+)\}',aux)}
            report={t:sum(1 for row in (d/'main.log').read_text(encoding='utf8',errors='replace').splitlines() if t in row)
                    for t in ('Overfull','Underfull','undefined','Warning','Missing character','multiply defined')}
            lows=[line for line in (d/'main.log').read_text(encoding='utf8',errors='replace').splitlines()
                  if line.startswith('Underfull ')]
            report["loose_boxes"]={"line":sum("\\hbox" in s for s in lows),
                                   "page":sum("\\vbox" in s for s in lows)}
            report.update({'engine':run_process(['xelatex','--version']).splitlines()[0],
                'bib':run_process(['bibtex','--version']).splitlines()[0],
                'references':len(order),'sha256':hashlib.sha256(pdf.read_bytes()).hexdigest()})
        if TARGET.is_symlink() or TARGET.resolve().parent!=ROOT.parent:
            raise ValueError("目标必须位于本工程的上级目录。")
        try:
            os.replace(pdf, TARGET)
        except PermissionError as ex:
            raise RuntimeError("PDF 可能正在被阅读器独占，已有文件未改动。请关闭阅读器后重试。") from ex
    if '--record' in sys.argv:
        for name,values in [('文献编号',order),('编译核对',report)]:
            (rec/(name+'.json')).write_text(json.dumps(values,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(str(TARGET))
    print(hashlib.sha256(TARGET.read_bytes()).hexdigest())

if __name__=='__main__':main()
