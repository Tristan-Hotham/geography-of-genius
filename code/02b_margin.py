# Post hoc sensitivity, run after 01 and 02
from pathlib import Path
import os,shapely as s,json,duckdb,math
p=Path(__file__).resolve().parents[1]
os.chdir(os.getenv('RAW',p.parent))
u,r=json.load(open('temp.json'))
g=json.load(open('world.json',encoding='utf8'))['features']
boundary=s.STRtree([s.geometry.shape(i['geometry']).boundary for i in g])
rows=duckdb.sql("select wikidata_code,try_cast(bplo1 as double),try_cast(bpla1 as double) from read_csv('verified.csv.gz',all_varchar=true) where try_cast(birth as double) between 1850 and 1899").fetchall()
coords={k:(x,y) for k,x,y in rows if k in r}
pts=s.points(list(coords.values()))
drop=set(boundary.query(pts,predicate='dwithin',distance=.1)[0])
a,b=[sum((u[r[k][0]][1]=='Europe')==z for i,k in enumerate(coords) if i not in drop) for z in [True,False]]
t=json.load(open(p/'data/results.json'))
x=a*t['Elsewhere']['years']/b/t['Europe']['years']
m=math.exp(1.959963984540054*math.sqrt(1/a+1/b))
t['posthoc']=[a,b,*['%.3f'%v for v in [x,x/m,x*m]]]
print(t['posthoc'])
(p/'data/results.json').write_text(json.dumps(t,indent=1))
