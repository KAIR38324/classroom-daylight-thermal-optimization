"""Reproduce all figures in a throwaway folder; keep thesis sources untouched.
Run python -B 图源复建检查.py with the same local XeLaTeX and Python setup.
"""
from pathlib import Path
import sys, tempfile, shutil, subprocess, csv, xml.etree.ElementTree as ET
import ezdxf

BASE = Path(__file__).resolve().parents[2] / '论文工程'
TASKS = ['architecture','envelope','intro','measures','choices','technical',
         'litplots','cadplates','litcad','beam','recheck','export_svg']

def run(name, path):
    job = subprocess.run([sys.executable,'-X','utf8','-B',str(path/'scripts'/(name+'.py'))],
                        cwd=path, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding='utf8', errors='replace')
    if job.returncode:
        raise RuntimeError(name+' failed\n'+job.stdout[-1600:])
    print(name+' OK', flush=True)

def dxf_summary(path):
    doc=ezdxf.readfile(path)
    audit=doc.audit()
    if audit.has_errors or audit.has_fixes:
        raise AssertionError((path.name,len(audit.errors),len(audit.fixes)))
    info={}
    for v in doc.modelspace():
        k=(v.dxf.layer,v.dxftype())
        info[k]=info.get(k,0)+1
    return doc.units,info

def svg_shape(path):
    s=path.read_text(encoding='utf-8')
    root=ET.fromstring(s)
    assert not any(e.tag.rsplit('}',1)[-1] in ('image','script','foreignObject') for e in root.iter())
    return root.get('viewBox'),len(list(root.iter()))

def main():
    if not __debug__:raise RuntimeError('Do not use python -O.')
    with tempfile.TemporaryDirectory(prefix='zzu-figure-check-') as folder:
        p=Path(folder).resolve()
        if p.parent!=Path(tempfile.gettempdir()).resolve() or not p.name.startswith('zzu-figure-check-'):
            raise ValueError('invalid temporary path')
        for d in ['data','figures','chapters','scripts','图纸']:(p/d).mkdir()
        for mask in ['*.cls','*.sty','setup.tex','chapters/*.tex','scripts/*.py',
                     'data/climate.csv','data/sources.csv','figures/palette.tex']:
            for src in BASE.glob(mask):shutil.copyfile(src,p/src.relative_to(BASE))
        for x in TASKS:run(x,p)
        diff=[]
        for sub,mask in [('figures','*.tex'),('data','*.csv'),('图纸','*.svg'),('图纸','*.dxf'),('图纸','*.html')]:
            found=sorted((p/sub).glob(mask))
            original={x.name for x in (BASE/sub).glob(mask)}
            assert original=={x.name for x in found}, (sub,original.symmetric_difference({x.name for x in found}))
            for f in found:
                org=BASE/f.relative_to(p)
                if f.suffix=='.dxf': ok=dxf_summary(f)==dxf_summary(org)
                elif f.suffix=='.svg':ok=svg_shape(f)==svg_shape(org)
                elif f.suffix=='.csv':
                    with f.open(encoding='utf-8-sig',newline='') as a,org.open(encoding='utf-8-sig',newline='') as b:
                        ok=list(csv.reader(a))==list(csv.reader(b))
                else:ok=f.read_text(encoding='utf8')==org.read_text(encoding='utf8')
                if not ok:diff.append(f.name)
            print(sub,mask,len(found),flush=True)
        if diff:raise AssertionError(diff)
        print('Regenerated figure TeX, tables and catalogue match. SVG geometry bounds and node counts verified. DXF layer, entity, unit and integrity checks passed.')

if __name__=='__main__':main()
