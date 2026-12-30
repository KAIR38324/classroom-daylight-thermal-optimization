"""Rebuild the two-station descriptive series from the archived CSWD EPWs.
Usage: python scripts/climate.py PATH_TO_EPW_FOLDER
Or explicitly fetch the published station files: python scripts/climate.py --download
The source archives are read in memory. No simulation results are generated.
"""
import sys, csv, math, io, hashlib, zipfile
from pathlib import Path
from urllib.request import urlopen
from collections import Counter
BASE=Path(__file__).resolve().parent.parent
DATA=BASE/'data'
ROOT='https://climate.onebuilding.org/WMO_Region_2_Asia/CHN_China/HA_Henan/'
SITES=('Zhengzhou.570830','Anyang.538980')
def read_epw(source, site):
    name='CHN_HA_'+site+'_CSWD'
    if source=='--download':
        with urlopen(ROOT+name+'.zip',timeout=45) as stream:
            raw=stream.read()
        with zipfile.ZipFile(io.BytesIO(raw)) as arc:
            data=arc.read(next(n for n in arc.namelist() if n.lower().endswith('.epw')))
    else:
        folder=Path(source)
        paths=(folder/(name+'.epw'),folder/(site+'.epw'))
        data=next(p for p in paths if p.is_file()).read_bytes()
    lines=data.decode('latin1').splitlines()
    header=lines[0].split(',');rows=list(csv.reader(lines[8:]))
    assert header[5]==site.split('.')[1] and header[4]=='CSWD'
    assert len(rows)==8760 and len(set((int(r[1]),int(r[2]),int(r[3])) for r in rows))==8760
    assert all(-70<float(r[6])<70 and 0<=float(r[13])<9999 for r in rows)
    for m,k in enumerate([31,28,31,30,31,30,31,31,30,31,30,31],1):
        assert sum(int(r[1])==m for r in rows)==24*k
    return header,rows,hashlib.sha256(data).hexdigest(),ROOT+name+'.zip'
def main(source):
    DATA.mkdir(exist_ok=True)
    rows=[];notes=[]
    for site in SITES:
        hd,series,digest,url=read_epw(source,site)
        notes.append([hd[1],hd[5],hd[6],hd[7],digest,url])
        for m in range(1,13):
            x=[line for line in series if int(line[1])==m]
            t=math.fsum(float(r[6]) for r in x)/len(x)
            g=math.fsum(float(r[13]) for r in x)/1000
            rows.append([hd[1],hd[5],m,len(x),f'{t:.6f}',f'{g:.3f}',f'{g*24/len(x):.6f}'])
    for filename,head,body in [
       ('climate.csv',['station','wmo','month','hours','T_mean_C','GHI_month_kWh_m2','GHI_daily_mean_kWh_m2_day'],rows),
       ('sources.csv',['station','wmo','latitude_N','longitude_E','sha256_epw','url'],notes)]:
        dest=DATA/filename
        buf=io.StringIO(newline='')
        writer=csv.writer(buf,lineterminator='\n');writer.writerow(head);writer.writerows(body)
        if dest.exists() and dest.read_text(encoding='utf-8')!=buf.getvalue():
            dest=dest.with_name(dest.stem+'_new.csv')
            print('Source changed, inspect before replacing existing data.',dest)
        dest.write_text(buf.getvalue(),encoding='utf-8',newline='')
    print('Validated two 8760-hour EPWs. Monthly dry-bulb means and irradiations are in data/.')
if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('Pass a folder of EPW files or --download')
    main(sys.argv[1])
