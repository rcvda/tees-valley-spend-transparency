import sqlite3, sys, os, re
WHOLE=sys.argv[1]; SLUG=sys.argv[2]; OUTDIR=sys.argv[3]
ELECTIONS=[2007,2011,2015,2019,2023,2027]
os.makedirs(OUTDIR, exist_ok=True)
def term_start(fy):
    y=int(fy[:4]); ts=ELECTIONS[0]
    for e in ELECTIONS:
        if e<=y: ts=e
    return ts
src=sqlite3.connect(WHOLE); c=src.cursor()
fys=[r[0] for r in c.execute("SELECT DISTINCT fy FROM payments WHERE fy IS NOT NULL ORDER BY fy")]
groups={}
for fy in fys:
    ts=term_start(fy)
    groups.setdefault(f"{SLUG}-{ts}-{ts+4}",[]).append(fy)
cols="council,stream,fy,month,payment_date,supplier,amount,directorate,service,category,description,trans_no,source_file"
coldef="council TEXT,stream TEXT,fy TEXT,month TEXT,payment_date TEXT,supplier TEXT,amount REAL,directorate TEXT,service TEXT,category TEXT,description TEXT,trans_no TEXT,source_file TEXT"
made=[]
for label,fylist in groups.items():
    out=os.path.join(OUTDIR,label+".db")
    if os.path.exists(out): os.remove(out)
    d=sqlite3.connect(out); dc=d.cursor()
    dc.execute(f"CREATE TABLE payments(id INTEGER PRIMARY KEY,{coldef})")
    ph=",".join(["?"]*len(fylist)); qm=",".join(["?"]*len(cols.split(",")))
    rowsrc=c.execute(f"SELECT {cols} FROM payments WHERE fy IN ({ph})",fylist).fetchall()
    dc.executemany(f"INSERT INTO payments({cols}) VALUES({qm})",rowsrc)
    d.commit()
    dc.executescript("CREATE VIRTUAL TABLE payments_fts USING fts5(supplier,service,directorate,category,description,content='payments',content_rowid='id');INSERT INTO payments_fts(rowid,supplier,service,directorate,category,description) SELECT id,supplier,service,directorate,category,description FROM payments;")
    d.commit()
    n=dc.execute("SELECT count(*) FROM payments").fetchone()[0]
    tot=dc.execute("SELECT round(sum(amount),0) FROM payments").fetchone()[0]
    yrs=len(fylist); d.close()
    made.append((label,n,tot,os.path.getsize(out)/1e6,yrs,",".join(fylist)))
src.close()
for label,n,tot,mb,yrs,fl in sorted(made):
    print(f"  {label+'.db':26} {mb:6.1f}MB  {yrs}fy  rows={n:>7}  £{tot:,.0f}")
