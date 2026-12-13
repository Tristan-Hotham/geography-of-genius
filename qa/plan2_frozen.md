# The Geography of Genius, second edition: plan for the extension (PLAN_2)

Dr Tristan Hotham, Independent researcher, 2026.

Status. This plan was written and frozen (SHA-256 in qa/plan2_frozen.sha256) after the first edition and its results were
public, and before any extension result in this file was computed. The extension tests are therefore "pre-specified in a
second written plan after the first edition's results were known". They are not blind to the first edition's finding that
Europe's 1850 to 1899 rate was about 11 times elsewhere's, and they are not pre-registered. Before freezing, the data
were only read for structure (column names, occupation labels, Wikipedia edition codes, missing coordinates), and the
first edition's two planned tests were recomputed from its own plan. Anything not in this plan is labelled post hoc.

## 1. The first edition's planned tests (kept exactly)
H1 and H2 are recomputed exactly as written in the first edition's PLAN.md (copy in qa/edition1_PLAN.md, hash checked),
from the same pinned inputs, and reported as the planned tests beside the published numbers.

## 2. Population of people (extension)
- Source: cross-verified database of notable people, Laouenan et al. (2022), file v2.2 (SHA-256 fe44aa6f...). One row per
  non-empty wikidata_code (first file row). Numeric birth year from 1500 to 1949; birth precision "century" excluded.
- Fields, as in edition one (exact level3_main_occ labels): science (scientist, biologist, chemist, mathematician,
  physicist, astronomer, geologist, statistician, computer_scientist), writer, composer, inventor. "All four" pools them.
  Poets, novelists, engineers, physicians and other neighbouring labels are not included, as in edition one.
- Period: half century of birth, 1500 to 1549 ... 1900 to 1949 (nine periods). Later births are left out: careers are
  unfinished, living people dominate and the source's coverage of them differs.
- Place of birth: bplo1/bpla1. Records without valid birth coordinates are counted in the flow and excluded.

## 3. Places and denominators
- Countries: present-day Natural Earth 1:10m Admin 0 polygons (ADM0_A3, remapped SDS to SSD, PSX to PSE, SAH to ESH,
  KOS to OWID_KOS). A birth point outside every polygon is given to the nearest polygon within 25 km, else dropped.
  Population: Our World in Data "population (historical)" by country (HYDE 3.3 before 1800, Gapminder 1800 to 1949),
  interpolated log-linearly between the years given, summed over the 50 years of each period (person-years). Europe is
  Natural Earth CONTINENT "Europe" (all of Russia included), as in edition one; elsewhere is every other country.
- Hexagons: a grid of hexagons of 100 km circumradius in the Equal Earth projection (EPSG:8857). Population: HYDE 3.3
  gridded population counts (aggregated to 0.25 degrees) at 1500, 1600, 1700, 1750, 1800, 1850, 1900 and 1950,
  interpolated log-linearly by year and summed over each period.
- Towns: European towns in Buringh (2020), population at 1500, 1550 ... 1950 (thousands). A birth is given to the nearest
  town whose radius contains it, radius r = 3 + 0.5 x sqrt(population in thousands in 1900) km, clamped to 5 to 20 km;
  nearest means smallest distance divided by radius. Town person-years for a period = 50 x mean of the start and end
  populations. Town rates are computed only for town-periods with a start population of at least 5,000; others show
  counts only. Births outside Europe are placed in towns only by GeoNames names (counts, no rate).
- All denominators before 1900 are estimates (HYDE and Gapminder modelled series; Buringh imputed or proxied values are
  flagged in the source and kept).

## 4. Measures
- Rate: recorded births per million mean residents in the half century (= 50,000,000 x births / person-years); towns per
  100,000 mean residents. Exact Poisson 95% intervals for single cells.
- Minimum-sample rule: a hexagon or country is shaded by rate only with at least 5 recorded births in that period and
  field; with 1 to 4 it is drawn with a grey hatch (stated in every legend); with 0 it is left unshaded. Town rates need
  at least 5 births to enter any top list. Country top lists need at least 1 million mean residents and 20 births.
- Over-performing towns: observed against expected births, expected from a Poisson model of town-period births with
  log person-years offset, period effects and a quadratic in log population (European towns, start population at least
  5,000). Listed by the lower exact 95% bound of observed/expected, with at least 10 births.
- Specialisation: location quotient = share of a place's records in a field / share of all records in that field, places
  with at least 30 records in the period range shown.
- Centre of recorded births: mean of birth points as unit vectors on the sphere, per period and field, beside the same
  centre for HYDE population.
- Clusters for intervals: present-day countries (Natural Earth ADM0_A3 after remap). Bootstraps resample countries with
  replacement, separately within Europe and elsewhere where a ratio of the two is formed; percentile intervals; 2,000
  draws (E4: 1,000); seed 4049.
- Verdict rule for every extension test: read from unrounded bounds. "Supported" when the 95% interval excludes the null
  in the stated direction; "not supported" otherwise; "reversed" when it excludes the null in the opposite direction.

## 5. Extension tests
E1 (Europe's lead narrows). Four fields pooled, countries. RR_p = Europe rate / elsewhere rate for period p.
Statistic: RR(1900 to 1949) / RR(1700 to 1799, the two 1700s periods pooled). Supported if the upper 95% bound < 1.

E2 (capitals and university towns). European town-periods with start population at least 5,000. Poisson GLM: births with
offset log person-years, fixed effects for Buringh country x period, log mean population and its square, and K = 1 if the
town was a capital or a university town at the period's midpoint. Capital: the capital (Wikidata P36) of a country,
sovereign state or historical country whose statement covers the midpoint (start P580, else the state's inception, else
open; end P582, else the state's dissolution, else open), capital point within 10 km of the town. University town: a
Wikidata university (instance of university or of a direct subclass) founded on or before the midpoint within 10 km.
Statistic: exp(beta_K), cluster-robust (by Buringh country) Wald 95% interval. Supported if the lower bound > 1.
Secondary, reported beside it: capital and university as separate terms; the model without the 10 largest towns of each
period; radii halved.

E3 (documentation inflates the ratio). Cohort 1850 to 1899 with edition one's exact units and assignment (166 territories).
Statistic: (Europe/elsewhere rate ratio among people in at least three Wikipedia language editions, number_wiki_editions
>= 3) / (the same ratio among all). Supported if the upper 95% bound < 1. Secondary (descriptive, same bootstrap): the
ratio among people present in at least one non-European-language edition; thresholds of 5 and 10 editions; the same
contrasts for each extension period. Non-European-language editions are the Wikipedia editions with these codes: ar arz
fa azb ur pnb ps ckb ku hi bn ta te ml mr kn gu pa or sa ne si my th lo km vi id ms jv su min tl ceb war ilo bcl zh
zh_yue zh_min_nan wuu zh_classical gan ja ko he tr az kk uz ky tg tk mn hy ka am sw yo ha ig zu xh so mg qu ay gn ht af.

E4 (composers more concentrated than scientists). For each period, hexagon counts of composers and of scientists over all
hexagons with HYDE population. Concentration: Gini of the Lorenz curve of births against population across hexagons
ordered by rate. To remove the small-count effect, the field with more records is binomially thinned to the other's
count (20 thinnings, mean Gini). D_p = Gini(composers) - Gini(scientists). Interval: country-cluster bootstrap, 1,000 draws.
Eligible periods: both fields at least 50 records. Supported if the lower bound of D_p > 0 in every eligible period.

## 6. Descriptive (no verdicts)
Rates by period and field for countries and hexagons; highest-rate country and hexagon per period; centre of births;
towns over and under expectation; specialisation; women's share by field and period (Wilson intervals; gender as
recorded); movement, for records with a death point: great-circle distance from birth to death point, share beyond 50 km,
share dying in another present-day country, most common death towns, by field and period.

## 7. Threats, each stated beside the headline with its direction
- The source is built from Wikipedia and Wikidata: it measures who is written about. Direction: inflates places and groups
  with more editors and older written traditions (Europe, men); E3 measures part of it.
- Present-day borders: countries and "Europe" are today's; direction mixed.
- Birthplace is not where people worked; movement section shows how far it is.
- Denominators before 1900 are modelled estimates; errors are large for 1500 to 1799 outside Europe. Direction: unknown.
- Occupation labels come from a classification of multilingual text and differ by language. Direction: unknown.
- Coordinates: missing for many people; those without are dropped. Direction: unknown, likely against places with poor
  Wikidata coverage.

## 8. Checks
- Audit: every country-period cell and every town in any top list recomputed from the source rows by a separate code
  path (qa/audit_*.csv; any mismatch fails the build).
- Random check: 150 people drawn with Random(20261212) from the sorted retained IDs (all periods, four fields), after the
  code hash in qa/code_frozen_for_check.sha256 is written; each compared with its Wikidata entry (birth year, birthplace
  and its position against the assigned town or country, occupation field, sex). Verdicts row by row in
  qa/random_check_seed20261212.csv; summary computed from that file with a Wilson interval, reported beside edition one's
  0 of 150, as "an AI-assisted reading, to be reviewed by the author before release".

## 9. Wording
About recorded notable people only. Never "genius", ability or talent as a property of a place or people; no ranking of
nations as cleverer; nothing on race, religion or innate ability; ratios to two significant figures ("about 11 times").
