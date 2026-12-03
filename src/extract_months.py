"""Build month-end observations from the local archived daily CSVs (read only)."""
from pathlib import Path
import re, zipfile, io, csv, gzip, sys
from concurrent.futures import ProcessPoolExecutor

HERE = Path(__file__).resolve().parents[1] / 'data'
PATTERN = re.compile(r'(?:(?:600|601|603|605|688)\d{3}\.SH|(?:000|001|002|003|300|301)\d{3}\.SZ)\.csv$')
def init(source):
    global archive
    archive = zipfile.ZipFile(source)
def extract(member):
    blob=archive.read(member)
    try: txt=blob.decode('utf-8-sig')
    except UnicodeDecodeError: txt=blob.decode('gb18030')
    rows=csv.reader(io.StringIO(txt)); h=next(rows)
    idx=[h.index(k) for k in ['交易日','收盘价','复权因子','总市值（万元）','市净率','成交量（手）']]
    code=Path(member).stem
    end={}
    for row in rows:
        day=row[idx[0]]
        if not ('19991201'<=day<='20251231') or day[:6] in end and day<=end[day[:6]][1]:continue
        try: price=float(row[idx[1]])*float(row[idx[2]]); vol=float(row[idx[5]])
        except ValueError:continue
        if price<=0 or vol<=0:continue
        end[day[:6]]=(code,day,price,row[idx[3]],row[idx[4]])
    return [end[k] for k in sorted(end)]
if __name__=='__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python src/extract_months.py <daily-stock-csv-archive.zip>')
    SOURCE = Path(sys.argv[1])
    with zipfile.ZipFile(SOURCE) as z:
        names=sorted(n for n in z.namelist() if PATTERN.fullmatch(Path(n).name))
    with gzip.open(HERE/'month_ends.csv.gz','wt',encoding='utf-8',newline='') as f, ProcessPoolExecutor(max_workers=5,initializer=init,initargs=(SOURCE,)) as pool:
        w=csv.writer(f); w.writerow(['code','date','adjusted_close','cap_wan','pb'])
        for rows in pool.map(extract,names,chunksize=16):w.writerows(rows)
    print('Archive members processed:',len(names))
