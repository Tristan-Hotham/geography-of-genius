from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
import json,zipfile,html
p=Path(__file__).resolve().parents[1]
def load(s):return (p/s).read_text(encoding='utf-8-sig').strip()
def save(s,a):(p/s).write_text(a,encoding='utf8')
ai=load('disclosure.txt')
doi=load('doi.txt')
author='Dr Tristan Hotham'
aff='Independent researcher'
by=author+'   /   '+aff+'   /   2026'
title='The Geography of Genius'
url='https://maps.tristanhotham.com/geography-of-genius/'
credit='Laouenan et al., https://doi.org/10.1038/s41597-022-01369-4 (adapted, CC BY-NC-SA 4.0). Based on free material from GAPMINDER.ORG, CC-BY LICENSE via Our World in Data. Made with Natural Earth.'
summary='Europe has 11.120 times the recorded births per resident of other included territories (95% interval 10.741 to 11.513). Unequal documentation may inflate the contrast. Missing places may shift it either way.'
refs=['Laouenan, M. et al. (2022). A cross-verified database of notable people, 3500BC-2018AD. Scientific Data. https://doi.org/10.1038/s41597-022-01369-4','Laouenan, M. et al. A Brief History of Human Time, Cross-verified Dataset v2.2. https://doi.org/10.21410/7E4/RDAG3O. Births filtered and assigned to territories. The supplied LICENSE.txt specifies CC BY-NC-SA 4.0. The landing metadata omits the non-commercial condition. The study assumes the bundled licence gives a separate grant. The conflict remains unresolved.','Gapminder Population v7 (2022), processed by Our World in Data. https://ourworldindata.org/grapher/population. Annual values aggregated to resident years. Based on free material from GAPMINDER.ORG, CC-BY LICENSE.','Made with Natural Earth. Admin 0 countries, 1:110m. https://www.naturalearthdata.com/about/terms-of-use/','Adapted figures and tables under https://creativecommons.org/licenses/by-nc-sa/4.0/. Original population input under https://creativecommons.org/licenses/by/4.0/.']
for name,font in [('body','georgia'),('head','georgiab'),('bold','arialbd'),('sans','arial')]:pm.registerFont(TTFont(name,'C:/Windows/Fonts/'+font+'.ttf'))
ink='#113442';teal='#0c6868';rust='#9d371e'
def page(path):
 global doc
 doc=canvas.Canvas(str(p/path),pagesize=(595,842),invariant=1)
 doc.setTitle(title);doc.setAuthor(author)
def text(x,y,v,f='sans',n=10,color=ink):
 assert x+pm.stringWidth(v,f,n)<590 and y<816,(v,y)
 doc.setFont(f,n);doc.setFillColor(HexColor(color));doc.drawString(x,842-y,v)
def header(i,k,h):
 text(48,45,'THE GEOGRAPHY OF GENIUS     /     1850–1899', 'bold',10,teal)
 text(490,45,'2026    /    %02d'%i,'bold',10,rust)
 doc.setStrokeColor(HexColor('#b2c7c7'));doc.line(48,784,547,784)
 text(48,87,k.upper(),'bold',10,rust);text(48,123,h,'head',24)
 text(48,808,by,'sans',9,teal);text(363,808,doi,'sans',8,teal)
def para(y,v,n=11,lh=15,f='body',col=ink):
 for line in simpleSplit(v,f,n,499):
  text(48,y,line,f,n,col);y+=lh
 return y+8
page('paper/Geography-of-Genius.pdf')
for i,sec in enumerate(load('paper/text.md').split('\n# '),1):
 top,*ps=sec.lstrip('# ').split('\n\n')
 k,h=top.split(' | ');header(i,k,h)
 n=11.35
 while True:
  lh=n*1.38
  if sum(8+lh*len(simpleSplit(a,'body',n,499)) for a in ps)<633:break
  n-=.05
 y=158
 for a in ps:y=para(y,a.lstrip('# '),n,lh,'bold' if a.startswith('##') else 'body',teal if a.startswith('##') else ink)
 assert y<799
 doc.showPage()
header(i+1,'References and declarations','Sources and study materials')
y=157
for a in refs:y=para(y,a,10.7,15)
y=para(y+16,'Paper, data and code',11,16,'bold',rust)
y=para(y,doi+'    |    '+url,10,15,'sans')
y=para(y+12,'Author declaration',11,16,'bold',rust)
para(y,ai)
doc.showPage();doc.save()
page('report.pdf');header(1,'Author review','The Geography of Genius')
y=151
for h,v in [
 ('18,286 retained records across 166 territories','22,977 candidates. Losses include 3,682 unusable locations, 897 points without one matching polygon and 112 without a complete panel. No duplicate IDs removed. Writers 8,427. Scientists 5,943. Composers 3,385. Inventors 531.'),
 ('H1   /   Supported',summary+' Europe 14,168 at 43.034 (42.329 to 43.749) per million mean residents. Elsewhere 4,118 at 3.870 (3.753 to 3.990). This measures representation in the database.'),
 ('H2   /   Partly supported','Composer versus writer contrast 1.014 (95% interval 0.923 to 1.114), p = 0.774948. The estimate points in the planned direction but offers little evidence of a real difference.'),
 ('Post hoc and deviations','Removing births near boundaries leaves 12,456 and 3,479 records, ratio 11.572 (11.146 to 12.016). Country illustrations are also post hoc. No change to the written tests. Separate Pantheon exploration preceded the plan.'),
 ('Checks and remaining uncertainty','All records and territory totals matched. Random check 0 of 150 discrepancies, 0.000% (Wilson 95% interval 0.000% to 2.497%), seed 73127. Checks are an AI-assisted reading, to be reviewed by the author before release. Source errors and missing biographies remain unmeasured. Available populations cannot give individual birth probabilities.'),
 ('Rights and sign-off','The study assumes a separate grant under the supplied licence. Metadata differ on commercial rights. Confirm the author declaration before release. '+credit)]:
 y=para(y,h,11,14,'bold',rust);y=para(y,v,10.5,14)
assert y<800,y
doc.showPage();doc.save()
online=credit.replace('GAPMINDER.ORG','<a href="https://www.gapminder.org/free-material/">GAPMINDER.ORG</a>')
save('blog/post.html','\n'.join(('<h2>'+a[3:]+'</h2>' if a.startswith('##') else '<p>'+html.escape(a)+'</p>') for a in load('blog/text.md').split('\n\n')[1:])+f'<p><a href="{url}">Explore the map</a> · <a href="{doi}">Paper and data</a></p><p>{by}</p><p>{online}</p><p>{ai}</p>')
save('README.md',f'''# {title}
{by}

{summary}
{doi}
{url}

{credit.replace("GAPMINDER.ORG","[GAPMINDER.ORG](https://www.gapminder.org/free-material/)")}

Run python rebuild.py with Python 3.12 on Windows, Arial and Georgia, curl and the packages in requirements.txt. Raw inputs download to the parent directory or the directory indicated by RAW. sources.json pins the hashes. The descriptive metadata snapshot pop.json includes a variable retrieval date and is excluded from rebuild inputs. Use matching snapshots if upstream files change. Keep the local temp.json outside distribution. No raw personal records are included.

data/counts.csv contains the four disjoint fields. data/population.csv holds the summed resident years. results.json lists each count, rate per million mean residents and lower and upper 95% limits. H1 and H2 give ratio, limits, p and verdict. posthoc gives two counts then ratio and limits. See PLAN.md, SOURCES.md and LICENSE. The audit is an AI-assisted reading, to be reviewed by the author before release.

{ai}''')
save('metadata.json',json.dumps(dict(title=title+' | Birthplaces of scientists, composers, inventors and writers, 1850–1899',publication_date='2026',upload_type='publication',publication_type='workingpaper',creators=[dict(name='Hotham, Tristan',affiliation=aff,orcid='0000-0003-4931-9349')],description=summary+' '+url+' '+online+' '+ai,license='cc-by-nc-sa-4.0',keywords=['historical geography','birthplaces','biographies','population'],doi=doi.split('doi.org/')[-1]),indent=2))
save('CITATION.cff','cff-version: 1.2.0\nmessage: "Please cite this study."\ntitle: "The Geography of Genius"\nauthors:\n  - family-names: Hotham\n    given-names: Tristan\n    orcid: "https://orcid.org/0000-0003-4931-9349"\ndoi: "10.5281/zenodo.25134681"\nurl: "'+url+'"\nlicense: CC-BY-NC-SA-4.0\n')
with zipfile.ZipFile(p/'data-code.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in sorted(p.rglob('*')):
  if f.is_file() and (f.parent.name in ['code','data'] or (f.suffix=='.md' and f.parent.name!='review') or (f.parent==p and f.suffix!='.zip' and f.suffix not in ['.pdf','.png','.html'])):z.write(f,f.relative_to(p))

