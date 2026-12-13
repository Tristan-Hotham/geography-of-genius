# Independent review: The Geography of Genius, second edition

Reviewer: independent AI-assisted review (Claude), 2026-12-12. To be read by the author before release. I did not build
this study. Nothing was changed in the study except this file. My working files are in
/home/claude/scratch/geography-of-genius-review/ (scripts in `my/`, my sample verdicts in `my/review_sample.csv`,
the Buringh coordinate check in `my/buringh_coord_check.csv`, page screenshots in `shots/`).

## Verdict: PASS WITH FIXES

The pipeline rebuilds byte for byte. Edition one's two planned tests reproduce exactly from the source. My own
recomputation from the source file reproduces E1, E2, E3 and the E4 point estimates, the town counts, women's shares,
movement figures and the centre of births. The wording on genius, talent and nations is clean throughout. But five
problems must be fixed before this replaces the public edition. Three of them change how the main results read:
- the source's inclusion rule is described wrongly (M1);
- the "towns that punched above their weight" and "big cities below their size" lists are mostly country effects (M2);
- about 7% of Buringh towns have wrong coordinates, which moves E2 from 1.6 to 1.5 (M3).

The other two are about labelling the plan honestly (M4) and a number mismatch on the page (M5). All verdicts survive
the fixes.

## Must fix

**M1. The source's inclusion rule is misdescribed, and the Swedish lead is explained by an untested and wrong reason.**
Laouenan et al. built the database by scraping seven Wikipedia editions: English, French, German, Italian, Spanish,
Portuguese and Swedish (CEPR DP15852, section 3.1.1), with Wikidata added.

The data confirm it. Among the 81,329 people in the four fields with a birth point, 30,525 hold exactly one Wikipedia
edition. Of those, 30,515 are in one of the seven: de 11,989, en 6,691, fr 3,756, it 2,675, es 2,232, sv 1,635,
pt 1,537. Only 10 are in any other edition: one each in Norwegian, Dutch, Russian, Polish, Catalan, Basque, Galician
and Armenian, and two in Chinese. So a person known only to a Norwegian, Danish, Dutch, Polish, Russian, Chinese or Japanese
Wikipedia is almost never in the record.

The paper (section 2.1) says instead that the authors "collected every person with an article in any of a large set
of Wikipedia editions". This is wrong. The rule matters for every headline:
- it raises Europe against elsewhere;
- it favours Sweden over the other Nordic countries;
- it favours the Spanish- and Portuguese-speaking Americas (and fits "writers over-represented in Latin America").

The Nordic lead is put down to Swedish Wikipedia being "one of the largest editions" (paper section 5.2, blog). That
edition's size comes from bot-made species articles, not biographies. The real reason is that sv is a seed edition.
This was asserted, never tested. My test (people per million per half century, my code `my/swe.py`):

| Births 1850 to 1899 | All | 3+ editions | In a non-European-language edition | Share only in own seed edition |
|---|---|---|---|---|
| Sweden | 163 (rank 1) | 42 | 18 | 61% |
| Switzerland | 151 | 51 | 27 | 38% |
| Norway | 135 | 104 (rank 1) | 28 | 0% (no seed edition) |
| Denmark | 106 | 61 | 23 | 0% |
| Austria | 128 | 45 | 27 | 43% |

With 3+ editions, Sweden falls from 1st to about 5th. For 1700 to 1749, 49% of Swedish-born records are only in
Swedish Wikipedia.

Fix:
- Describe the seven-edition seed correctly in the paper's Data section, the limits and the threats line beside the
  headline (page, README, Zenodo, blog, Reddit, collage footer).
- Replace the Nordic explanation with this measured result.
- Reword E3's reading. "How widely someone is documented barely matters" is only true inside a record already
  selected on seven Western European editions. The non-European-language slice is the more relevant bias measure.

**M2. "Towns that punched above their weight" and "big cities below their size" are country effects, not town effects.**
The expected value comes from a model with only period effects and a quadratic in log population, with no country
terms (PLAN_2 section 4; I reproduced the builder's expected values to within 0.0006). E2 itself uses country by
period effects.

I refit the same model with country by period effects (reviewer's post hoc check, `my/oe.py`):
- Lund, Uppsala, Stockholm, Solothurn and Lausanne all drop out of the top list.
- The new top is Oxford (7.1), Kaliningrad/Königsberg (6.1), Vyborg, Cambridge, Tübingen, Göttingen, York and Weimar.
- The "big cities below their size" mostly stop being below. Istanbul goes from 0.17 to 1.03, Moscow from 0.76 to 1.26,
  St Petersburg from 0.78 to 1.21, Manchester from 0.52 to 1.03, Liverpool from 0.40 to 0.79 and London from 0.66 to
  0.88. Paris goes from 1.79 to 1.20, Berlin from 1.96 to 0.91 and Vienna from 2.17 to 0.99.

So the published lists mainly say that Swedish, Swiss and German towns sit in high-rate countries (see M1), and that
Turkish and Russian towns sit in low-rate ones.

Fix: label every list "for its size and half century, not allowing for country". Show the country-adjusted list
beside it, or lead with it. Rewrite these:
- the page lede ("while the big ports and industrial cities recorded fewer");
- the README findings;
- the blog's second paragraph and towns section;
- Reddit title 3;
- the collage panel and its "Big cities below their size: London, Istanbul, St Petersburg, Moscow, Naples" line;
- paper section 5.3, Table 5 and the Discussion's "handful of small university and court towns".

The paper's "Istanbul's figure says as much about the source's languages as about the city" is right, and it applies
to the whole list.

**M3. About 158 Buringh towns have wrong or garbled coordinates. This distorts the town results and E2.**
I matched Buringh towns to same-name GeoNames cities (`my/buringh_coord_check.csv`). Some coordinates are garbled:

| Town | Buringh lat, lon |
|---|---|
| Sheffield | 53383, -1467 |
| Krefeld | 5.13e14, 6.57e14 |
| Coventry | 5.24e14, -1.51e14 |
| Szombathely | 472351, 166219 |
| Montélimar | 44558, 4.75 |
| Vila Nova de Gaia | 41013, -8.62 |
| Sverdlovsk | 56.83, 60583 |

Others are in degrees and minutes, not decimal degrees:
- Cardiff "51,29 / -3,11" means 51°29′N 3°11′W; read as decimals it lands about 22 km south, in the Bristol Channel.
- Bristol is about 27 km out.
- Villeneuve is also affected.

Some are simply misplaced: Riga 182 km, Altona 336 km, Perpignan 109 km, Kielce 95 km, Mönchengladbach 112 km out.

These towns get almost no births against large expected counts. Sheffield (451,000 in 1900) shows 0 births against
143 expected; Bristol 8 against 125; Riga 0 against 96. Births are also sent to the wrong town across borders. In my
sample, John Danyel (born Wellow, Somerset) sits at a coarse point (-3.0, 51.3) and is counted for "Cardiff".

The audit cannot catch this because it reuses the same coordinates. When I drop the 158 suspect towns (634
town-periods, 406 births), E2 falls from 1.60 (1.45 to 1.76) to 1.50 (1.40 to 1.61). It is still supported, but the
headline "about 1.6" becomes "about 1.5". The over-performer list is barely changed (Lund 12.1, Tübingen 8.6).

Fix:
- Validate every Buringh coordinate (range check, and distance to GeoNames or Wikidata for the same name and country).
- Correct the coordinates or drop those towns, and list the corrections as a deviation.
- Rerun, and requote E2 everywhere.

**M4. Some outputs do not say that the extension plan came after edition one's results.** The paper, page and README
state it correctly. These do not:
- The blog says "I had written down in advance that I expected this fall" (E1) and "I had planned a test for exactly
  this" (E2). It never says the plan was written after edition one's results were public, and never separates edition
  one's planned tests from the extension.
- reddit/post.md says "Tests were written down in a plan before the results."

Both overstate the plan and must be reworded. Use "pre-specified in a second written plan after the first edition's
results were known", and name H1 and H2 as edition one's planned tests.

**M5. A number on the public page does not match the other outputs.** The page note says counting only
non-European-language people "shrinks the 1850s gap from about 10 to about 7.0". The 10 is E1's 1850 ratio (10.47,
192 countries on Natural Earth 1:10m). The 7.0 is relative to edition one's 166-territory base (11.12). Every other
output says "from about 11 to 7.0". Use 11, or state both bases.

The blog has the same mix. It quotes "10 for 1850 to 1899" in the E1 paragraph and "about 11 times" for the same
cohort two paragraphs later, with no explanation. Also, "1850s" is wrong: the cohort is 1850 to 1899.

## Should fix

**S1. The pre-1800 population caveat is missing beside the early ratios.** It is absent next to:
- the page lede ("about 150 times") and the 64× stat tile;
- GIF frames 1500 to 1749 ("about 150× elsewhere (95% interval 68 to 280)");
- the collage headline "64× then 5.0×" and the header ("about 64× in the 1700s");
- the README findings, the Zenodo description and the paper abstract;
- the blog's first paragraph, Reddit title 2 and the Reddit results.

The general "populations before 1900 are modelled" line elsewhere is not enough for numbers that the paper itself calls
"the least reliable in the study". Add "elsewhere's population before 1800 is a rough estimate" next to each one.

**S2. "11.120" appears outside the reproduction table.** It appears in the abstract, the introduction, the README
findings and the page's edition-one card. Keep three decimals only in Table 1, or in a line clearly marked as edition
one's reproduced test. Elsewhere use "about 11 times (3.3 to 39 with countries resampled)". The blog's use, to correct
the old headline, is fine.

**S3. Deviations are not shown wherever E4 and the hexagon results appear.** D1 and D2 were made after an E4 output was
seen, and moved E4 from one clearly positive period to two. This is said in the paper (section 8) and the README. It is
missing from:
- the page's E4 card (the page lists D1 to D3 but does not say they changed E4);
- the blog's E4 paragraph;
- the collage line "clearly so in 2" (the GIF and hexagon maps use D1 and D2 too).

Three other departures are not listed as deviations:
- Hexagon top lists also require at least 10 births (06_analyse.py line 547; paper Table 3). Neither the plan nor
  section 3 Methods says so.
- The plan's "centre ... beside the same centre for HYDE population" was never computed. The sentence "the centre of
  world population stayed in Central Asia" is hard-coded in 11_paper.py and 08_figures.py. My HYDE check puts it at
  about 36 to 46°N, 65 to 71°E, so the claim is true, but it is not in results.json.
- The GeoNames radius change is listed but has no number.

**S4. The code-freeze hash no longer matches the code.** qa/code_frozen_for_check.sha256 records c021f8a2...
(20:42:48). The same files hashed by the same method now give 651de240.... The files changed afterwards are
02_extract.py, 04_places.py, 06_analyse.py and common.py (modified 20:45 to 22:03; D1 to D3 among them). Redrawing
with Random(20261212) from today's retained IDs gives the same 150 people (150 of 150), so the check is still valid.

The README and paper say the sample was "drawn after the analysis code was frozen and hashed". Add one line saying
that the hash records the code at the draw, that later changes did not alter the retained set, and that the sample
redraws identically.

**S5. E3's "not supported" is not stated as plainly as E1 and E4 in every output.**
- Blog: E1 "the test supports it", E4 "not supported", but E3 has no verdict.
- Reddit: no verdicts at all.
- Collage: no verdicts at all.

Paper, page and README are fine.

**S6. Two errors in the E4 wording.**
- The page's E4 card says "scientists thinned to the composers' number". In 1500 to 1699 composers outnumber
  scientists and composers are the field that is thinned (results.json E4 gini_composer_matched ≠ gini_composer).
  Say "the larger field thinned".
- Paper Table 7 prints "‑0.000" for the 1750 lower bound (-0.00016). Print -0.0002.

**S7. The error rate is missing beside some headline numbers.**
- header.png has none.
- The blog gives "5 clear errors" with no rate, no interval and no edition-one comparison.
- The collage gives 5 of 150 but no interval and no "Edition one's check: 0 of 150".

**S8. Capital coding misses many court capitals.** In town_periods.csv:
- Weimar (Saxe-Weimar) is never coded a capital.
- Zweibrücken is never coded a capital.
- Kassel is a capital only in 1800.
- Hannover is not a capital in 1700 to 1799 (Electorate).
- Dresden is not a capital in 1500.

So true capitals sit in E2's comparison group. That biases E2 toward 1 and is conservative, but it should be stated.
The paper also calls Weimar, Darmstadt and Zweibrücken "small capitals and court towns" in section 5.3, while E2 codes
Weimar and Zweibrücken as neither.

**S9. Rights.** I checked the licences on disk and online:
- The bundled LICENSE.txt is CC BY-NC-SA 4.0.
- The archive's metadata (data.sciencespo.fr Dataverse API, termsOfUse) shows CC BY-SA 4.0. The study's statement of
  this and its choice of the stricter licence are correct.
- Buringh is CC0 (DANS metadata verified).
- The HYDE mirror (Zenodo 23208896) is CC BY 4.0 and asks users to cite Klein Goldewijk et al. 2017.

Gaps:
- LICENSE's CC BY-NC-SA list leaves out data/edition1.json, data/audit.json, data/check.json and data/flow_ext.json,
  which hold aggregates of the database.
- Gapminder's required wording ("Based on free material from GAPMINDER.ORG, CC-BY LICENSE") is only in LICENSE. It is
  not on the page, the collage or in the paper (edition one's collage had it).
- The HYDE 3.3 dataset itself (doi:10.24416/UU01-94FNH0) is not cited, only the HYDE 3.2 article.

Code MIT, Zenodo cc-by-nc-sa-4.0, CITATION and LICENSE agree.

**S10. The title word "genius" has no explanation.** Edition one's paper had a paragraph saying that the title uses a
familiar word and that "there is no test of genius in the data". Edition two drops it. Add a sentence to the
introduction. The page and collage already carry "not about ability or talent".

**S11. Europe is defined differently for towns and countries.** Natural Earth puts Turkey in Asia, so Turkey counts as
"elsewhere" in E1 and E3. But Istanbul is in the "European towns" set and is quoted as a European big city. Say so.
Also state "Europe includes all of Russia" on the page and in the README; it is only in the plan and paper.

**S12. Visual defects.**
- Paper Figure 2: the legend sits over the composer and scientist lines for 1700 to 1800.
- Collage: the Stockholm and Lund label boxes sit on hexagons rather than sea or paper, and one hexagon pokes out
  below the hero map frame at bottom left.
- Header: the Stockholm and Paris labels sit on hexagons.
- GIF: no place names.
- Page card: "680.5 expected" is false precision, and the bar under "385 born 1850 to 1899" shows the 1500 to 1949
  field split without saying so.

**S13. Smaller points.**
- Blog link text reads "The paper, data and code are at paper, data and code ."
- The Zenodo description drops "in the same country and half century" from the E2 sentence.
- de la Croix et al. is 2024 in print (JEEA 22(4)); cite as 2024 or "2023, online".
- There is no NOTES.md (a standard deliverable); PLAN_2.md serves as the plan, but there is no decision log.
- cover_note.md names no journals.
- The paper is 6,037 words (builder's count), at the bottom of the 6,000 to 8,000 range.
- README says the QA scripts are "run by hand". This means run manually, not a hand-check, but "run manually" avoids
  the trigger word.

**S14. The frozen PLAN_2 says "they are not pre-registered".** It ships in the zip and will be in the repository
(PLAN_2.md and qa/plan2_frozen.md). This is a denial, not a claim, so it does not break the house rule. Do not edit the
file, because that would break the hash (2d3798c0... matches both copies and qa/plan2_frozen.sha256). If wanted, add a
README line: "PLAN_2 is pre-specified in a second written plan; its wording is kept as frozen."

## Checks that passed (with evidence)

- **Plan freeze.** PLAN_2.md and qa/plan2_frozen.md are identical, and their SHA-256 matches the recorded hash. The
  freeze time is 20:21:02Z. The extension code files (hexgrid.py 20:22, 05_populations.py 20:23, 03_edition1.py 20:25)
  are all later. Nothing contradicts "before any extension result".
- **Verdicts.** All follow the plan rules from unrounded bounds. E1 upper bound 0.125 < 1. E2 lower bound 1.455 > 1.
  E3 interval 0.76 to 1.29 includes 1. E4 is clearly positive in 2 of 9 periods. The honest readings are beside them
  in the paper, page and README.
- **Wording.** No statement anywhere that a place or people had more genius, talent or ability; no nation ranked as
  cleverer; nothing on race or religion (all outputs searched). "Random check" and "an AI-assisted reading, to be
  reviewed by the author before release" are used. The AI statement is verbatim in README, page, blog, Reddit, Zenodo
  notes and paper. The all-versions DOI 10.5281/zenodo.25134680 is used everywhere (25134681 appears only as edition
  one's version DOI). Author and affiliation are correct, with no employer mention. Year is 2026 only. No study
  counts. No dashes as punctuation in the blog (1,165 words).
- **Named people.** The page names 15,706 people, all born 1500 to 1899 (none from 1900 on). The paper, blog and
  collage name none.
- **References.** All 12 resolve on Crossref or doi.org and say what is cited. Edition one's Zenodo record
  25134681 exists (concept DOI 25134680).
- **Page** (Playwright, 1280 and 390):
  - full-screen button, layers panel and OpenFreeMap Positron base, with place names readable over the hexagons;
  - markers visible at zoom 2 and zoom 9, legend with the hatch rule, slider and play button;
  - the site-nav.js line is the last element before `</body>`;
  - no horizontal scroll at 390; at 390 the card is a fixed box about 30% of the map height and full-screen stays
    reachable;
  - no console errors (only WebGL performance warnings).
- **Collage.** Light blue-grey background, not beige. Title, kicker and headline box do not overlap. Full legend with
  hatch, no crossing leader lines, credits present. Clearly better than and different from edition one's collage.
- **Denominators.** London is the same area in both: Buringh London is 2.24 million in 1850 and 6.23 million in 1900,
  roughly the agglomeration, inside the 20 km radius. Wikidata puts 63% of London births at the single "London" point.
  For Paris, 53% sit at the city point and only 7% lie beyond 7 km. For Berlin it is 92% at one point and 1% beyond
  10 km. Suburb spill-over is small. Buringh populations are the right half-century columns (start and end of each
  period). The small-denominator towns in the top list (Solothurn 14 births, Kołobrzeg 14, Chur 10, Jönköping 21) meet
  the 10-birth rule and are ranked by lower bound. "Expected" is defined on the page and in the paper, but see M2.
- **Numbers.** Every number I traced in the paper, page, blog, collage, GIF, README, Zenodo metadata and Reddit post
  matches results.json, apart from M5 and the false-precision points in S2, S6 and S12. This includes:
  - the E1 table and per-field 1900 ratios;
  - E3 slices, women by field and period, movement figures and the 1,400 km centre shift;
  - Table 3 rates and Table 5 (which is the 16 largest Buringh towns of 1850).

## Rebuild result

I copied the study and raw inputs to scratch, minus the 67 MB people extract, so 02_extract.py had to regenerate it
from the biography file, read in place. I then ran `GG_RAW=<copy> bash code/refresh.sh --no-fetch` (exit 0).
- results.json: SHA-256 7b9c8a57... identical.
- geography-of-genius_data_and_code.zip: SHA-256 4cb674a3... identical.
- The regenerated extract matches code/inputs/extract.sha256 (0f94d5b0...).
- index.html, page_data.json, collage, header and blog post.html are byte-identical. The PDF differs only by its
  creation timestamp.
- /home/claude/gifs/out/geography-of-genius.gif is unchanged (md5 023f646a...); GG_COPY_GIF was unset.

## Independent recomputation from the source

- **Edition one, per its PLAN.md.** I used my own code: 110m Natural Earth polygons, the OWID series, points strictly
  within exactly one polygon, one positive population in every year 1850 to 1899, and the first file row per ID. This
  gives 166 territories (37 European), 22,977 candidates and 18,286 retained. H1 = 11.120 (10.741 to 11.513);
  H2 = 1.014 (0.923 to 1.114). Both are exact. Country-resampled H1: 3.2 to 37 in my bootstrap against the builder's
  3.3 to 39, consistent.
- **Extension flow.** 100,196 candidates with 15 at century precision gives 100,181. 18,852 have no point; 81,329 have
  a point; 81,319 remain once the 10 with no country are dropped. All match.
- **Europe to elsewhere by half century.** My code, my bootstrap seed and 2,000 draws, against the builder:

| Half century | Mine | Builder |
|---|---|---|
| 1500 | 154 (66 to 275) | 154 (68 to 279) |
| 1550 | 154 (71 to 286) | 154 (70 to 284) |
| 1600 | 167 (75 to 363) | 166 (81 to 356) |
| 1650 | 161 (56 to 394) | 160 (55 to 387) |
| 1700 | 96.7 | 96.5 |
| 1750 | 52.7 | 53.0 |
| 1800 | 21.4 | 21.6 |
| 1850 | 10.4 (3.2 to 36) | 10.5 (3.2 to 35) |
| 1900 | 5.0 (1.9 to 13.4) | 5.0 (2.0 to 13.5) |

  Counts are identical to 1750. My panel keeps slightly more people from 1800 on, a difference in which OWID codes
  count as country units; it does not matter.
- **Centre of births.** 47.35°N 7.87°E to 54.53°N 8.45°W, 1,390 km. The end point is at sea in Donegal Bay (Natural
  Earth 50m land).
- **Women.** 14.45% overall. Writers 23.8%, composers 7.1%, scientists 6.5%, inventors 3.8%. 3.2% for 1500 to 1549 and
  16.5% for 1900 to 1949. All match.
- **Towns.** My own radius assignment reproduces the observed births for all 30 named top and bottom towns. My refit
  model reproduces the builder's expected values to within 0.0006, and the same list (but see M2 and M3).
- **E2.** My cluster-robust refit gives 1.600 (1.454 to 1.760) on the builder's K flags, which matches.
- **E3.** 0.998 (0.76 to 1.29). The non-European slice is 0.630 (0.43 to 0.88); the builder has 0.63 (0.42 to 0.90).
  Match.
- **E4.** My Gini and thinning code, run on the builder's hexagon counts, reproduces D in every period within 0.0008,
  for example 1700 at 0.0171 against 0.0172. I did not redo the hexagon assignment or the E4 bootstrap.

## Sample error rates

I made two checks against Wikidata entities (Special:EntityData), using the same criteria as the builder: birth year
within 1, birthplace within 25 km of the P19 coordinates, and occupation consistent with the field.

- **Random 60** (Random(5150) over the sorted 81,329 IDs): 3 clear errors, 5.0% (Wilson 95% 1.7% to 13.7%).
  - Jacques Morel: 1870 against 1867.
  - Sybil Elgar: recorded under science; Wikidata says teacher.
  - Lawrence Martin: recorded as writer; Wikidata says geographer.
- **40 people named on the page** (Random(4040)): 1 clear error, 2.5% (0.4% to 12.9%).
  - John Danyel: a coarse point 44 km from Wellow, Somerset, and assigned to the mislocated "Cardiff", see M3.
  - Birth year, field and the page's year and field match Wikidata for all 40. Chika Kuroda's birthplace has no
    coordinates in Wikidata, so her place could not be checked.
- **Combined:** 4 of 100, 4.0% (1.6% to 9.8%). The builder found 5 of 150, 3.3% (1.4% to 7.6%), and edition one
  0 of 150. The intervals overlap; the rates are consistent.

Like the builder's check, these verdicts are an AI-assisted reading, to be reviewed by the author.
