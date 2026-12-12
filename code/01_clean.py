import os,json,csv,hashlib,sys,subprocess
from pathlib import Path
import shapely as s,duckdb,numpy as np
p=Path(__file__).resolve().parents[1]
raw=Path(os.getenv('RAW',p.parent))
raw.mkdir(exist_ok=True)
os.chdir(raw)
for f,(u,size,h) in json.loads((p/'sources.json').read_text()).items():
 if f=='pop.json':continue # descriptive metadata contains a variable retrieval date, never used in calculations
 if not Path(f).exists():subprocess.run(['curl','-fLsS',u,'-o',f],check=True)
 assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,'Changed input '+f
assert hashlib.sha256((p/'PLAN.md').read_bytes()).hexdigest()==(p/'plan.sha256').read_text().strip().lower()
geo=json.load(open('world.json',encoding='utf8'))['features']
polys=[s.geometry.shape(g['geometry']) for g in geo]
codes=[g['properties']['ADM0_A3'] for g in geo]
codes=[dict(SDS='SSD',SAH='ESH',PSX='PSE').get(c,c) for c in codes]
pop={}
for a,c,y,v in list(csv.reader(open('pop.csv',encoding='utf8')))[1:]:
 if len(c)==3 and 1850<=int(y)<=1899:pop.setdefault(c,[]).append((a,int(y),int(v)))
units={}
for i,c in enumerate(codes):
 t=pop.get(c,[])
 if sorted(y for a,y,v in t)==list(range(1850,1900)) and min(v for a,y,v in t)>0:
  assert c not in units
  units[c]=[t[0][0],geo[i]['properties']['CONTINENT'],sum(v for a,y,v in t)]
fields=dict.fromkeys('scientist biologist chemist mathematician physicist astronomer geologist statistician computer_scientist'.split(),'science')
fields.update({x:x for x in ['writer','inventor','composer']})
con=duckdb.connect()
con.execute('set threads=1')
rows=con.execute("""select wikidata_code,level3_main_occ,try_cast(bplo1 as double),try_cast(bpla1 as double) from read_csv('verified.csv.gz',all_varchar=true) where try_cast(birth as double) between 1850 and 1899 and level3_main_occ in (select unnest(?))""",[list(fields)]).fetchall()
pts=s.points([(x if x is not None else np.nan,y if y is not None else np.nan) for _,_,x,y in rows])
idx,ix=s.STRtree(polys).query(pts,predicate='within')
match=dict(zip(idx,ix));n=np.bincount(idx,minlength=len(rows))
out={};flow=dict(candidates=len(rows),missing_id=0,invalid_point=0,ambiguous_or_outside=0,no_panel=0,duplicates=0)
for j,(key,f,x,y) in enumerate(rows):
 if not key:flow['missing_id']+=1
 elif x is None or y is None or not (-180<=x<=180 and -90<=y<=90):flow['invalid_point']+=1
 elif n[j]!=1:flow['ambiguous_or_outside']+=1
 elif codes[match[j]] not in units:flow['no_panel']+=1
 elif key in out:flow['duplicates']+=1
 else:out[key]=[codes[match[j]],fields[f]]
flow['retained']=len(out)
print(flow,len(units))
Path('temp.json').write_text(json.dumps([units,out]))
(p/'data/flow.json').write_text(json.dumps(flow,indent=2))
with (p/'data/population.csv').open('w',encoding='utf8',newline='') as f:
 w=csv.writer(f);w.writerow(['code','name','continent','resident_years'])
 for c in sorted(units):w.writerow([c,*units[c]])
with (p/'data/counts.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['code','science','writer','composer','inventor'])
 from collections import Counter
 counts=Counter(map(tuple,out.values()))
 for c in sorted(units):w.writerow([c,*[counts[c,k] for k in ['science','writer','composer','inventor']]])
