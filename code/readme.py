"""README.md, every number from data/results.json."""
import os
from common import ROOT, DOI_URL, PAGE_URL, REPO_URL, BLOG_URL, AI_STATEMENT, YEAR, sig2
from facts import R, F, E2, E3, ERRLINE, THREATS, OVER, CHK, GENIUS, EARLY


def main():
    t = f"""# The Geography of Genius (second edition)

Dr Tristan Hotham · Independent researcher · {YEAR}

Where were the scientists, writers, composers and inventors recorded in a large database of notable people born, per head
of the population of their own time, 1500 to 1949?

- Interactive map: {PAGE_URL}
- Paper, data and code: {DOI_URL}
- Code: {REPO_URL}
- Blog post: {BLOG_URL}

## Findings

- **Europe's lead narrowed.** Per head of the population of the time, Europe recorded about {F['rr15']} times elsewhere's
  births in these four fields for people born 1500 to 1549, about {F['rr17']} times for the 1700s ({F['rr17_ci']}) and about
  {F['rr19']} times for 1900 to 1949 ({F['rr19_ci']}); {EARLY}. E1 (the ratio falls from the 1700s to 1900 to 1949): {F['e1']}
  ({F['e1_ci']}), {F['e1_v']}.
- **Capitals and university towns.** European towns that were a capital or had a university recorded about {F['e2']} times
  the births of towns of the same size in the same country and half century ({F['e2_ci']}). E2: {F['e2_v']}. Allowing for
  size, country and half century, the towns furthest above expectation are {F['over_names']}; among the biggest cities of
  1850, {F['under_names']} recorded fewer than expected. (Not allowing for country, the list was led by {F['over0_names']},
  which mostly reflects their countries' high recorded rates; kept only as a comparison.)
- **Documentation.** The source was built from seven Wikipedia editions (English, French, German, Italian, Spanish,
  Portuguese, Swedish) and Wikidata. For births 1850 to 1899, counting only people in three or more Wikipedia language
  editions leaves Europe's ratio unchanged ({F['e3']} relative, {F['e3_ci']}; E3 {F['e3_v']}); counting only people in a
  non-European-language edition cuts it from about {F['h1_s']} to {F['e3_ne']} times ({F['e3_ne_rel']} relative,
  {F['e3_ne_ci']}). Sweden's lead is largely the seed effect: {F['swe_sv']} of Swedish-born people born 1850 to 1899 are
  only in Swedish Wikipedia, and with 3+ editions Sweden falls from rank {F['swe_rank']} to {F['swe_rank3']}.
- **Fields.** Composers were slightly more concentrated than scientists in all {F['e4_m']} half centuries, clearly so in
  {F['e4_k']}: E4 {F['e4_v']}.
- **Who and where.** Women are {F['wom_all']} of the records ({F['wom_1500']} for births 1500 to 1549, {F['wom_1900']} for
  1900 to 1949). {F['mv_50']} of those with a place of death died more than 50 km from their birthplace.
- **Edition one's planned tests, reproduced exactly** (three decimals as in edition one): H1 {F['h1']} ({F['h1_ci']}), {F['h1_v']}; with countries resampled
  the interval is {F['h1_cl_ci']}. H2 {F['h2']} ({F['h2_ci']}), {F['h2_v']} under edition one's rule; in plain terms no
  difference between composers and writers.

{GENIUS} {THREATS} Europe here is Natural Earth's continent: all of Russia is in, Turkey is out; Istanbul is in the
European town set but in "elsewhere" for the country ratios. {ERRLINE}

## What changed in this edition

Edition one looked at births 1850 to 1899 by country. This edition adds nine half-century cohorts from 1500 to 1949,
hexagons and European towns, each field's map, places of death, women's share, a direct measure of the source's language
bias, intervals that allow for clustering by country, an audit of every cell and a new random check. Edition one's two
tests are kept and reproduced exactly. The extension tests (PLAN_2.md, hash in qa/plan2_frozen.sha256) were pre-specified
in a second written plan after the first edition's results were known, before any extension result was computed.

## Method in brief

People: the cross-verified database of notable people, v2.2 (Laouenan et al. 2022), main occupation science (nine pooled
labels), writer, composer or inventor; births 1500 to 1949; one row per Wikidata ID; {F['people']} with a birth point in
a present-day country. Denominators: Our World in Data's historical population by country (HYDE 3.3 before 1800,
Gapminder after), HYDE 3.3 gridded population for 100 km Equal Earth hexagons, Buringh's European town populations; all are
estimates before 1900. Rates are recorded births per million mean residents per half century (towns per 100,000).
Hexagons with 1 to 4 births are hatched, not rated. Intervals resample whole countries (E1, E3, E4) or cluster by country
(E2).

## Deviations from the plan

- D1: births are snapped to the 0.25-degree population cell centre before hexagons are assigned, so births and residents
  share one cell-to-hexagon map (found after the first run, from coastal artefacts).
- D2: {F['areapts']} birth points that are the centre of a country or region, not a birthplace, keep their country but get
  no hexagon or town.
- D3: hexagon top lists also need 100,000 residents.
- Town radii for naming births outside Europe widened from 5 km to 5 to 15 km (counts only).
- D3 also requires 10 births for hexagon top lists.
- D1 and D2 moved E4 from one clearly positive period to two; the verdict is unchanged. E1 to E3 do not use hexagons.
- After the independent review (qa/REVIEW.md, qa/REVIEW_RESPONSE.md): D4, Buringh coordinates checked against GeoNames,
  {F['coord_fixed']} repaired, {F['coord_dropped']} dropped, Buda and Pest merged (E2 moved from 1.6 to {F['e2']}); town
  expectations now allow for country by half century (the planned no-country version is kept as a comparison); a
  post hoc seed-edition test of the Nordic rates.
- D5: the GeoNames radius change moved {R['flow'].get('geonames_radius_births_changed', 0):,} births between towns
  outside Europe (counts only).

## Checks

- Every country-period cell and every town in any top list recomputed by separate code: all agree (qa/audit_*.csv).
- Random check of 150 people (seed 20261212, drawn after the code hash in qa/code_frozen_for_check.sha256), each against
  its Wikidata entry: {F.get('chk_k', '?')} clear errors ({F.get('chk_p', '?')}; 95% interval {F.get('chk_ci', '?')}),
  verdicts row by row in qa/random_check_seed20261212.csv. An independent review's random check of 100 found
  {F['rev_k']} ({F['rev_p']}; {F['rev_ci']}). These are AI-assisted readings, to be reviewed by the author before release.
  Edition one's check: 0 of 150 (transcription and matching only).
- The hash in qa/code_frozen_for_check.sha256 records the code when the sample was drawn. Later changes (D1 to D5 and
  file formats) did not change the set of people retained, and Random(20261212) redraws the same 150.
- PLAN_2 is pre-specified in a second written plan; its wording is kept as frozen (so its hash still matches).

## Rebuild

    bash code/refresh.sh --no-fetch                      # from the raw files already downloaded; no network
    DOI=https://doi.org/10.5281/zenodo.NNNN bash code/refresh.sh --no-fetch
    bash code/refresh.sh                                 # re-fetch, then rebuild

Raw inputs and their SHA-256 hashes are listed in code/inputs/sources.json. The biography file (261,545,417 bytes,
SHA-256 fe44aa6f...828d) is read in place. The random check and the page render check (code/qa_*.py) are run manually, not by refresh.sh.

## Sources and licences

See LICENSE for the file-by-file licences. Data holding rows from the database, and the figures and images that show them,
are CC BY-NC-SA 4.0 with attribution to Laouenan et al. (2022), https://doi.org/10.1038/s41597-022-01369-4. Population
tables are CC BY 4.0 (HYDE 3.3; Gapminder via Our World in Data). Buringh (2020) and Wikidata are CC0; GeoNames CC BY 4.0;
Natural Earth public domain. Code MIT. Text CC BY 4.0.

## Release day

1. Publish this as a new version of the existing Zenodo record (all versions: {DOI_URL}); upload the PDF and zip from
   release/zenodo/ with release/zenodo/metadata.json.
2. Push to {REPO_URL} and redeploy GitHub Pages (index.html, page_data.json, header.png).
3. Replace the blog post at {BLOG_URL} with release/blog/post.html and its figures.
4. Replace the collage and GIF in the Reddit folder.

{AI_STATEMENT}
"""
    open(os.path.join(ROOT, "README.md"), "w").write(t)


if __name__ == "__main__":
    main()
