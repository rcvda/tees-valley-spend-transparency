import os, sys, csv, re, sqlite3, glob
from datetime import datetime, timedelta

BASE=sys.argv[1]; COUNCIL_DIR=sys.argv[2]; COUNCIL_NAME=sys.argv[3]; OUT=sys.argv[4]
SPEND=os.path.join(BASE,COUNCIL_DIR,"Spend")
EXCLUDE=("_transparency-bulk-download","_original-publisher-exports","_remap-superseded","_normalise-log","_pre-","_admin","_session-logs")
def norm(s): return re.sub(r'[^a-z0-9]','',(s or '').lower())
MAP={
 'payment_date':['datepaid','paymentdate','transactiondate','transdate','date','updated'],
 'supplier':['supplier','suppliername','suppliernameredacted','suppliernamet','organisationname','companyname'],
 'amount':['postedamount','amount','netamount','netvalue','itemamount','invoicelinevaluenetofvat','invoicelineamount','paidamount'],
 'directorate':['directorate','directoratet','servicedivision','servicedivisiont','organisationunit','directorateservicewhereexpenditureincurred','directotate','department'],
 'service':['service','servicet','servicelabel','servicelabelt','servicearea'],
 'category':['expenditurecategory','expenditurecatagoryt','expendituretype','expenditureproclasscategorylevel1','balsheetlevel1'],
 'description':['description','narrative','expenditureproclasscategorylevel2'],
 'trans_no':['transno','transactionnumber','documentno'],
}
CODE_HEADERS={'expenditurecode','costcentre','account','accountcode','transno','transactionnumber','documentno','supplierid','organisationcode','ledgeryear','ledgerperiod'}
FMTS=("%Y-%m-%d %H:%M:%S","%Y-%m-%d","%d/%m/%Y","%d/%m/%y","%d.%m.%Y","%d.%m.%y","%d %b %Y","%d %B %Y","%d-%b-%Y","%d-%b-%y","%d-%B-%Y")
def pdate(s):
    s=(s or '').strip()
    if not s or s.lower()=='nan': return None
    try:
        fv=float(s)
        if 20000<=fv<=60000: return (datetime(1899,12,30)+timedelta(days=int(fv))).strftime('%Y-%m-%d')
    except: pass
    for f in FMTS:
        try: return datetime.strptime(s[:19] if ' ' in s and ':' in s else s,f).strftime('%Y-%m-%d')
        except: pass
    if re.match(r'^\d{4}-\d{2}-\d{2}',s): return s[:10]
    return None
def pamount(s):
    s=(s or '').strip().replace(',','').replace('£','')
    if not s: return None
    if s.startswith('(') and s.endswith(')'): s='-'+s[1:-1]
    try: return float(s)
    except: return None
def decode_lines(path):
    b=open(path,'rb').read()
    for e in ('utf-8-sig','cp1252','cp850','latin-1'):
        try: return b.decode(e).splitlines()
        except UnicodeDecodeError: continue
    return b.decode('latin-1',errors='replace').splitlines()
def resolve(headers):
    hn=[norm(h) for h in headers]; idx={}
    for field,cands in MAP.items():
        for c in cands:
            if c in hn: idx[field]=hn.index(c); break
    return idx,hn
def sniff_amount(headers,hn,rows,idx):
    exclude=set(v for v in idx.values())
    sample=rows[:100]; best=None;bs=-1
    for ci in range(len(headers)):
        if ci in exclude: continue
        if hn[ci] in CODE_HEADERS: continue
        dec=num=0
        for rec in sample:
            if ci<len(rec):
                raw=rec[ci] or ''; v=pamount(raw)
                if v is not None and abs(v)<1e9:
                    num+=1
                    if '.' in raw: dec+=1
        score=dec*3+num
        if num>=max(3,len(sample)//3) and dec>=1 and score>bs: bs=score;best=ci
    return best

con=sqlite3.connect(OUT); cur=con.cursor()
cur.executescript("""
DROP TABLE IF EXISTS payments; DROP TABLE IF EXISTS payments_fts;
CREATE TABLE payments(id INTEGER PRIMARY KEY, council TEXT, stream TEXT, fy TEXT, month TEXT,
 payment_date TEXT, supplier TEXT, amount REAL, directorate TEXT, service TEXT,
 category TEXT, description TEXT, trans_no TEXT, source_file TEXT);""")
rows=0; files=0; badfiles=[]; sniffed=0
for path in glob.glob(os.path.join(SPEND,"**","*.csv"),recursive=True):
    rel=os.path.relpath(path,SPEND)
    if any(x in rel for x in EXCLUDE): continue
    base=os.path.basename(rel)
    if base.startswith('_'): continue
    fm=re.search(r'(\d{4}-\d{4})',rel); fy=fm.group(1) if fm else None
    mfn=re.match(r'(\d{4})-(\d{2})',base); file_month=f"{mfn.group(1)}-{mfn.group(2)}" if mfn else None
    if not fy and file_month:
        y=int(file_month[:4]); mo=int(file_month[5:7]); fy=f"{y}-{y+1}" if mo>=4 else f"{y-1}-{y}"
    parts=rel.split(os.sep)
    stream=parts[0] if (len(parts)>1 and not re.match(r'\d{4}-\d{4}',parts[0])) else 'Spend'
    try:
        lines=decode_lines(path)
        if not lines: continue
        rr=list(csv.reader(lines)); 
        if not rr: continue
        headers=rr[0]; data=rr[1:]
        idx,hn=resolve(headers)
        if 'amount' not in idx:
            b=sniff_amount(headers,hn,data,idx)
            if b is not None: idx['amount']=b; sniffed+=1
        if 'amount' not in idx: badfiles.append((rel,'no amount col :: '+','.join(headers[:8]))); continue
        files+=1
        for rec in data:
            def g(f):
                i=idx.get(f); return rec[i].strip() if (i is not None and i<len(rec) and rec[i] is not None) else None
            amt=pamount(g('amount'))
            if amt is None: continue
            pd_=pdate(g('payment_date')); mon=pd_[:7] if pd_ else file_month
            cur.execute("INSERT INTO payments(council,stream,fy,month,payment_date,supplier,amount,directorate,service,category,description,trans_no,source_file) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (COUNCIL_NAME,stream,fy,mon,pd_,g('supplier'),amt,g('directorate'),g('service'),g('category'),g('description'),g('trans_no'),rel))
            rows+=1
    except Exception as e:
        badfiles.append((rel,str(e)[:60]))
con.commit()
cur.executescript("""
CREATE VIRTUAL TABLE payments_fts USING fts5(supplier,service,directorate,category,description,content='payments',content_rowid='id');
INSERT INTO payments_fts(rowid,supplier,service,directorate,category,description)
 SELECT id,supplier,service,directorate,category,description FROM payments;""")
con.commit()
print(f"COUNCIL: {COUNCIL_NAME} files={files} rows={rows} sniffed={sniffed} bad={len(badfiles)}")
for s,cnt,tot in cur.execute("SELECT stream,count(*),round(sum(amount),2) FROM payments GROUP BY stream"):
    print(f"  {s!r:24} lines={cnt:>8} total=£{tot:,.2f}")
mn=cur.execute("SELECT min(month),max(month),count(DISTINCT month) FROM payments WHERE month IS NOT NULL").fetchone()
nod=cur.execute("SELECT count(*) FROM payments WHERE month IS NULL").fetchone()[0]
print(f"  months {mn[0]}..{mn[1]} distinct={mn[2]} rows_no_month={nod}")
for rel,why in badfiles[:8]: print("  BAD:",rel,"::",why)
con.close(); print(f"  DB {os.path.getsize(OUT)/1e6:.1f} MB -> {OUT}")
