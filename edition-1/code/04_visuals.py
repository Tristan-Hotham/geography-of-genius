from pathlib import Path
import os,csv,json,shapely as s
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parents[1]
os.chdir(os.getenv('RAW',p.parent))
t=json.load(open(p/'data/results.json'))
geo=json.load(open('world.json',encoding='utf8'))['features']
D={};G=[]
for a in geo:
 c=a['properties']['ADM0_A3'];c=dict(SDS='SSD',PSX='PSE',SAH='ESH').get(c,c)
 z=a['geometry'];G.append([c,[z['coordinates']] if z['type']=='Polygon' else z['coordinates']])
 if c in t:
  poly=s.geometry.shape(z)
  pt=max(poly.geoms,key=lambda x:x.area).representative_point() if z['type']=='MultiPolygon' else poly.representative_point()
  D[c]=[next(r['name'] for r in csv.DictReader(open(p/'data/population.csv',encoding='utf8')) if r['code']==c),t[c],[pt.x,pt.y]]
ai=(p/'disclosure.txt').read_text()
credit='Laouenan et al. (adapted), doi.org/10.1038/s41597-022-01369-4 · CC BY-NC-SA 4.0. Based on free material from GAPMINDER.ORG, CC-BY LICENSE via Our World in Data. Made with Natural Earth.'
html=(p/'code/map.tpl').read_text(encoding='utf-8-sig').replace('@@data@@',json.dumps(D)).replace('@@geo@@',json.dumps(G)).replace('@@credit@@',credit.replace('GAPMINDER.ORG','<a href="https://www.gapminder.org/free-material/">GAPMINDER.ORG</a>')).replace('@@ai@@',ai)
(p/'index.html').write_text(html,encoding='utf8')
bg='#faf7ed';ink='#102f39';teal='#126963';rust='#a63d21';grey='#516570'
def start(w,h):
 global im,d
 im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
def txt(x,y,v,n=42,color=ink,font='arial',anchor='lt',width=None):
 f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',n)
 if width and f.getlength(v)>width:f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',int(n*width/f.getlength(v)))
 box=d.textbbox((x,y),v,font=f,anchor=anchor)
 assert box[0]>=0 and box[2]<=im.width and box[3]<=im.height,(v,box)
 d.text((x,y),v,font=f,fill=color,anchor=anchor)
def mapplot(field,x,y,w):
 def xy(lon,lat):return (x+(180+lon)*w/360,y+(85-lat)*w/360)
 for c,parts in G:
  if c=='ATA':continue
  for part in parts:d.polygon([xy(*pt) for pt in part[0]],fill='#dce3dc' if c in D else '#afb6ba',outline='#fffdf6',width=2)
 for c,(name,r,pt) in sorted(D.items(),key=lambda a:-a[1][1][field][0]):
  v=r[field][0]
  if not v:continue
  a,b=xy(*pt);rad=3+(v**.5)*w/2450
  d.ellipse((a-rad,b-rad,a+rad,b+rad),fill=rust if next(r['continent'] for r in csv.DictReader(open(p/'data/population.csv',encoding='utf8')) if r['code']==c)=='Europe' else teal,outline=bg,width=2)
def credits(y):
 txt(120,y,'Dr Tristan Hotham    /    Independent researcher    /    2026                                     https://doi.org/10.5281/zenodo.25134681',36,ink,'arialbd')
 txt(120,y+60,'Laouenan et al. (adapted)   ·   doi.org/10.1038/s41597-022-01369-4   ·   CC BY-NC-SA 4.0   ·   Made with Natural Earth',34,grey,width=2150)
 txt(120,y+110,'Based on free material from GAPMINDER.ORG, CC-BY LICENSE via Our World in Data.',34,grey)
def bar(x,y,w,h,color):
 d.rectangle((x,y,x+w,y+h),fill=color)
 for i in range(2,int(w)-3,12):d.line((x+i,y+3,x+i,y+h-3),fill='#ffffff',width=2)
start(2400,3000)
txt(120,90,'BIRTHPLACES     /     1850–1899                                           THE GEOGRAPHY OF GENIUS',43,rust,'arialbd')
txt(110,200,'11.120 times',167,ink,'georgiab')
txt(120,420,'as many recorded births per resident in Europe',76,ink,'georgiab',width=2160)
txt(120,545,'Compared with other included territories  •  95% interval 10.741 to 11.513',53)
txt(120,645,'Unequal documentation may inflate the gap. Missing places can shift it either way.',47,rust,'arialbd',width=2160)
txt(120,720,'Random check   0 errors in 150 records   /   0.000%   (95% interval 0.000% to 2.497%)',45)
mapplot('all',120,842,2160)
txt(120,1755,'Europe   14,168',51,rust,'arialbd');txt(700,1755,'Elsewhere   4,118',51,teal,'arialbd')
txt(120,1845,'Circles grow with record count. No circle means zero on pale land. Grey means no coverage.',42,grey,width=2140)
txt(120,1910,'One marker per territory with records. Overlapping circles can hide smaller counts.',40,grey)
d.line((120,2015,2280,2015),fill=ink,width=4)
txt(120,2075,'Recorded births per million mean residents',64,ink,'georgiab')
txt(120,2190,'Field',40,grey);txt(610,2190,'Europe',42,rust,'arialbd');txt(1570,2190,'Elsewhere',42,teal,'arialbd')
for i,(k,name) in enumerate(zip(['writer','science','composer','inventor'],['Writers','Scientists','Composers','Inventors'])):
 y=2270+i*100;txt(120,y,name,48,ink,'arialbd')
 for x,g,col in [(610,'Europe',rust),(1570,'Elsewhere',teal)]:
  v=t[g][k][1];txt(x,y,v,47,col,'arialbd');bar(x+200,y,float(v)*32,46,col)
txt(120,2685,'Striped bars use estimated populations. Rates describe the database, not innate ability.',42,grey,width=2150)
credits(2800);im.save(p/'reddit/collage.png')
frames=[]
for k,name in zip(['writer','science','composer','inventor'],['Writers','Scientists','Composers','Inventors']):
 start(2400,1400)
 txt(120,65,'THE GEOGRAPHY OF GENIUS    /    1850–1899',42,rust,'arialbd')
 txt(110,165,name,119,ink,'georgiab',width=670)
 txt(120,355,'Recorded birthplaces',50,ink,'arialbd')
 for i,(g,col) in enumerate([('Europe',rust),('Elsewhere',teal)]):
  txt(120,480+i*125,g,48,col,'arialbd');txt(460,470+i*125,f"{t[g][k][0]:,}",66,col,'arialbd')
 mapplot(k,825,176,1460)
 txt(120,885,'Circles grow with count. Rust is Europe. Teal is elsewhere. Grey is excluded. Pale land without a circle has zero. Circles may overlap.',38,grey,width=2150)
 txt(120,970,'Documentation favours some places. Random check 0/150 errors (95% interval 0.000% to 2.497%).',42,ink,width=2150)
 credits(1130)
 frames.append(im.resize((1200,700),Image.Resampling.LANCZOS))
frames[0].save(p/'reddit/fields.gif',save_all=True,append_images=frames[1:],loop=0,duration=2600,disposal=2)
start(2400,1260)
txt(120,95,'BIRTHPLACES    /    1850–1899',48,rust,'arialbd')
txt(110,218,'The Geography',123,ink,'georgiab')
txt(110,385,'of Genius',123,ink,'georgiab')
txt(120,610,'Writers, scientists, composers',56)
txt(120,695,'and inventors in the written record',56)
for i,k in enumerate(['writer','science','composer','inventor']):
 for j,col in enumerate([rust,teal]):
  count=t[['Europe','Elsewhere'][j]][k][0]
  d.rectangle((1330,195+i*165+60*j,1330+count*.14,240+i*165+60*j),fill=col)
txt(1320,865,'Counts in listed order   /   Europe in rust, elsewhere in teal',33,grey,width=960)
credits(1000);im.save(p/'header.png')

