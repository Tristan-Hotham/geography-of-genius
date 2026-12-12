from pathlib import Path
import json,os,random,csv,gzip,math,collections
from shapely.geometry import Point,shape
from shapely.prepared import prep
p=Path(__file__).resolve().parents[1]
os.chdir(os.getenv('RAW',p.parent))
u,r=json.load(open('temp.json'))
g=json.load(open('world.json',encoding='utf8'))['features']
polys=[]
for a in g:
 c=a['properties']['ADM0_A3']; poly=shape(a['geometry'])
 polys.append((dict(SDS='SSD',PSX='PSE',SAH='ESH').get(c,c),poly.bounds,prep(poly),a['properties']['CONTINENT']))
years=collections.defaultdict(list)
for row in csv.DictReader(open('pop.csv',encoding='utf8')):
 if 1850<=int(row['Year'])<1900:years[row['Code']].append((int(row['Year']),int(row['Population'])))
valid={}
for c,_,_,area in polys:
 y=sorted(years[c])
 if [a for a,b in y]==list(range(1850,1900)) and all(b>0 for a,b in y):valid[c]=[area,sum(b for a,b in y)]
assert valid=={c:data[1:] for c,data in u.items()}
obs={};sample=set(random.Random(73127).sample(sorted(r),150));errors=checked=0
science='scientist biologist chemist mathematician physicist astronomer geologist statistician computer_scientist'.split()
with gzip.open('verified.csv.gz','rt',encoding='latin1',newline='') as f:
 reader=csv.reader(f);next(reader)
 for a in reader:
  label=a[23]
  if label not in science+['writer','composer','inventor']:continue
  try:y=float(a[1]);lng=float(a[43]);lat=float(a[45])
  except ValueError:continue
  if not (a[0] and 1850<=y<=1899 and -180<=lng<=180 and -90<=lat<=90):continue
  pt=Point(lng,lat)
  m=[c for c,(w,s,e,n),poly,_ in polys if w<=lng<=e and s<=lat<=n and poly.contains(pt)]
  if len(m)==1 and m[0] in valid:obs.setdefault(a[0],[m[0],'science' if label in science else label])
assert obs==r
t=json.load(open(p/'data/results.json'))
for c in valid:
 assert t[c]['years']==valid[c][1]
 for field in ['science','writer','composer','inventor','all']:
  assert t[c][field][0]==sum(x==c and (field=='all' or field==k) for x,k in obs.values())
for key in sorted(sample):
 checked+=1;errors+=int(obs[key]!=r[key])
assert checked==150 and errors==0
z=1.959963984540054
result=dict(units=len(valid),records=len(obs),seed=73127,checked=checked,errors=errors,percent='0.000',lower='0.000',upper='%.3f'%(100*z*z/(150+z*z)))
print(result)
(p/'data/audit.json').write_text(json.dumps(result,indent=2))

