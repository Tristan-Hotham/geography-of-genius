# Reddit post (r/dataisbeautiful)

## Title options
1. [OC] Where the record's scientists, writers, composers and inventors were born, per head of the population of the time, 1500 to 1949
2. [OC] Europe recorded about 64x the rest of the world's notable births per head in the 1700s, and about 5.0x by 1900 to 1949 (early populations are rough estimates)
3. [OC] Allowing for size and country, towns like Königsberg (Kaliningrad), Oxford, Vyborg (Viipuri) recorded several times the notable births you would expect

## Image
geography-of-genius.png (2400 x 3000) and geography-of-genius.gif.

## Comment (source and tools)
Data: the cross-verified database of notable people (Laouenan et al. 2022, Scientific Data; CC BY-NC-SA 4.0), built
from seven Wikipedia editions (English, French, German, Italian, Spanish, Portuguese, Swedish) and Wikidata:
81,319 scientists, writers, composers and inventors born 1500 to 1949 with a birthplace. Population of the time:
HYDE 3.3 (Klein Goldewijk) and Gapminder via Our World in Data (CC BY 4.0; based on free material from GAPMINDER.ORG,
CC-BY LICENSE); European towns: Buringh (2020, CC0); capitals and universities: Wikidata (CC0); maps: Natural Earth.

Method: births per million residents of the time, per half century, in present-day countries, 100 km hexagons and European
towns. Intervals resample whole countries. Edition one's two planned tests (H1, H2) reproduce exactly; the four new tests
(E1 to E4) were pre-specified in a second written plan made after edition one's results were public.

Results:
- E1, Europe's lead narrows: about 64x for births in the 1700s (17 to 210; elsewhere's population before 1800 is a rough estimate) to 5.0x for 1900
  to 1949 (2.0 to 14). Supported.
- E2, capitals and university towns: about 1.5x towns of their size in the same country and half century
  (1.4 to 1.6). Supported.
- E3, counting only people in 3+ language editions does not shrink the gap. Not supported. But counting only people in a
  non-European-language Wikipedia cuts the 1850 to 1899 gap from about 11x to 7.0x.
- E4, composers more concentrated than scientists: clearly so in only 2 of 9 half centuries. Not supported.

Caveats: this is who is written about, not talent. Counts are of recorded notable people. The source was built from seven Wikipedia editions (English, French, German, Italian, Spanish, Portuguese and Swedish) plus Wikidata, so it measures who is written about in those languages, which favours Europe, the Americas, Sweden and men. Borders are today's; Europe is Natural Earth's continent, with all of Russia and without Turkey; a birthplace is not where a life's work was done; populations before 1900 are modelled estimates, and outside Europe before 1800 rough ones. Random check of 150 people against Wikidata: 5 with a clear error (3.3%; 95% interval 1.4% to 7.6%); an independent review's random check of 100 found 4 (4.0%; 1.6% to 9.8%). Both are AI-assisted readings, to be reviewed by the author before release. Edition one's check: 0 of 150.

Tools: Python (pandas, geopandas, statsmodels, matplotlib), MapLibre for the map.
Interactive map: https://maps.tristanhotham.com/geography-of-genius/

I wrote the text, with drafting and editing assistance from ChatGPT (OpenAI) and Claude (Anthropic), which also helped prepare the analysis code. I reviewed and checked all text and results.
