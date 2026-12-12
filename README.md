# The Geography of Genius
Dr Tristan Hotham   /   Independent researcher   /   2026

Europe has 11.120 times the recorded births per resident of other included territories (95% interval 10.741 to 11.513). Unequal documentation may inflate the contrast. Missing places may shift it either way.
https://doi.org/10.5281/zenodo.25134681
https://maps.tristanhotham.com/geography-of-genius/

Laouenan et al., https://doi.org/10.1038/s41597-022-01369-4 (adapted, CC BY-NC-SA 4.0). Based on free material from [GAPMINDER.ORG](https://www.gapminder.org/free-material/), CC-BY LICENSE via Our World in Data. Made with Natural Earth.

Run python rebuild.py with Python 3.12 on Windows, Arial and Georgia, curl and the packages in requirements.txt. Raw inputs download to the parent directory or the directory indicated by RAW. sources.json pins the hashes. The descriptive metadata snapshot pop.json includes a variable retrieval date and is excluded from rebuild inputs. Use matching snapshots if upstream files change. Keep the local temp.json outside distribution. No raw personal records are included.

data/counts.csv contains the four disjoint fields. data/population.csv holds the summed resident years. results.json lists each count, rate per million mean residents and lower and upper 95% limits. H1 and H2 give ratio, limits, p and verdict. posthoc gives two counts then ratio and limits. See PLAN.md, SOURCES.md and LICENSE. The audit is an AI-assisted reading, to be reviewed by the author before release.

I wrote the text, with drafting and editing assistance from ChatGPT (OpenAI) and Claude (Anthropic), which also helped prepare the analysis code. I reviewed and checked all text and results.