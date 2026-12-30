import sqlite3, sys, os, re
WHOLE=sys.argv[1]; SLUG=sys.argv[2]; OUTDIR=sys.argv[3]
ELECTIONS=[2007,2011,2015,2019,2023,2027]
OPEN_TERM_START=2023   # current administration (until May 2027)
os.makedirs(OUTDIR, exist_ok=True)
def term_start(fy):
    y=int(fy[:4]); ts=ELECTIONS[0]
    for e in ELECTIONS:
        if e<=y: ts=e
    return ts
src=sqlite3.connect(WHOLE); c=src.cursor()
fys=[r[0] for r in c.execute("SELECT DISTINCT fy FROM payments WHERE fy IS NOT NULL ORDER BY fy")]
groups={}  # label -> list of fys ; open term split per-fy
for fy in fys:
    ts=term_start(fy)
    if ts>=OPEN_TERM_START:
        groups[f"{SLUG}-{fy}"]=[fy]          # per-FY for open term
    else:
        groups.setdefault(f"{SLUG}-admin-{ts}-{ts+4}",[]).append(fy)
cols="council,stream,fy,month,payment_date,supplier,amount,directorate,service,category,description,trans_no,source_file"
made=[]
for label,fylist in groups.items():
    out=os.path.join(OUTDIR,label+".db")
    if os.path.exists(out): os.remove(out)
    d=sqlite3.connect(out); dc=d.cursor()
    dc.executescript(f"""CREATE TABLE payments(id INTEGER PRIMARY KEY,{cols.replace('council','council TEXT').replace('stream','stream TEXT').replace('fy','fy TEXT').replace('month','month TEXT').replace('payment_date','payment_date TEXT').replace('supplier','supplier TEXT').replace('amount','amount REAL').replace('directorate','directorate TEXT').replace('service','service TEXT').replace('category','category TEXT').replace('description','description TEXT').replace('trans_no','trans_no TEXT').replace('source_file','source_file TEXT')});""")
    qmarks=",".join("?"*(len(cols.split(","))))
    ph=",".join(["?"]*len(fylist))
    rowsrc=c.execute(f"SELECT {cols} FROM payments WHERE fy IN ({ph})",fylist).fetchall()
    dc.executemany(f"INSERT INTO payments({cols}) VALUES({qmarks})",rowsrc)
    d.commit()
    dc.executescript("""CREATE VIRTUAL TABLE payments_fts USING fts5(supplier,service,directorate,category,description,content='payments',content_rowid='id');
    INSERT INTO payments_fts(rowid,supplier,service,directorate,category,description) SELECT id,supplier,service,directorate,category,description FROM payments;""")
    d.commit()
    n=dc.execute("SELECT count(*) FROM payments").fetchone()[0]
    tot=dc.execute("SELECT round(sum(amount),0) FROM payments").fetchone()[0]
    d.close()
    made.append((label,n,tot,os.path.getsize(out)/1e6,",".join(fylist)))
src.close()
for label,n,tot,mb,fl in sorted(made):
    print(f"  {label+'.db':42} {mb:6.1f}MB  rows={n:>7}  £{tot:,.0f}  [{fl}]")
