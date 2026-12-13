import csv,json,math
from pathlib import Path
from scipy.stats import chi2,norm
p=Path(__file__).resolve().parents[1]/'data'
def read(x):return list(csv.DictReader((p/(x+'.csv')).open(encoding='utf8')))
u=read('population');c=read('counts')
fields=['science','writer','composer','inventor','all']
groups={}
for a,b in zip(u,c,strict=True):
 assert a['code']==b['code']
 groups[a['code']]=[int(a['resident_years'])]+[int(b[k]) for k in fields[:-1]]
for g in ['Europe','Elsewhere','Combined']:
 groups[g]=[sum(t) for t in zip(*(groups[a['code']] for a in u if g=='Combined' or (g=='Europe')==(a['continent']=='Europe')))]
def fmt(x):return '%.3f'%x
results={}
for k,(v,*ns) in groups.items():
 r=results[k]={'years':v}
 for field,n in zip(fields,ns+[sum(ns)]):
  r[field]=[n,*[fmt(a*5e7/v) for a in (n,chi2.ppf(.025,2*n)/2 if n else 0,chi2.ppf(.975,2*n+2)/2)]]
e,b=groups['Europe'],groups['Elsewhere']
def test(x,ns):
 se=math.sqrt(sum(1/i for i in ns));z=1.959963984540054
 l=x*math.exp(-se*z);h=x*math.exp(se*z)
 return [fmt(x),fmt(l),fmt(h),('<0.000001' if abs(math.log(x))/se>5 else '%.6g'%(2*norm.sf(abs(math.log(x))/se))),'supported' if l>1 else 'partly supported' if x>1 else 'not supported']
a,d=sum(e[1:]),sum(b[1:])
results['H1']=test(a*b[0]/(d*e[0]),[a,d])
results['H2']=test(e[3]*b[2]/(b[3]*e[2]),[e[3],b[2],b[3],e[2]])
(p/'results.json').write_text(json.dumps(results,indent=1))
print(list(results.items())[-5:])

