# Response to the independent review (qa/REVIEW.md)

Results before the fixes are kept in data/before_review/ (excluded from the release zip).

## Changed headline numbers (stated first)

- **E2 (capitals and university towns): 1.6 (1.45 to 1.76) became 1.5 (1.41 to 1.65)**, after the Buringh coordinate
  repair (M3). Still supported.
  - Capital term: 1.41 became 1.38 (1.22 to 1.56).
  - University term: 1.44 became 1.39 (1.27 to 1.52).
  - Without the 10 largest towns: 1.61 became 1.54.
  - Radii halved: 1.66 became 1.58.
  - Towns: 2,191 became 2,162; town-periods: 10,920 became 10,788.
- **"Towns that punched above their weight" now allows for country by half century** (M2).
  - New top: Königsberg (Kaliningrad) 5.9, Oxford 6.6, Vyborg 7.7, Cambridge 5.8, Tübingen 5.1, Göttingen 4.2,
    Kołobrzeg, Weimar, York, Lund. Ranked by lower bound.
  - Old top, without country: Lund 13, Tübingen 9.1, Uppsala 7.7, Solothurn, Göttingen, Lausanne. This is now shown only
    as a labelled comparison.
- **Big cities of 1850, allowing for country.**

| City | Before | After |
|---|---|---|
| London | 0.66 | 0.86 |
| Istanbul | 0.17 | 1.03 |
| Moscow | 0.76 | 1.26 |
| Paris | 1.78 | 1.21 |
| Berlin | 1.94 | 0.91 |
| Vienna | 2.15 | 1.00 |

  - Below expectation now: London, Berlin, Naples, Liverpool, Glasgow, Birmingham.
- E1, E3 and E4 are unchanged: 0.079 (0.054 to 0.13), 1.00 (0.76 to 1.3), and 2 of 9 periods. All verdicts are
  unchanged.

## Must fix

| Item | What changed |
|---|---|
| M1 | The source is now described as built from seven Wikipedia editions (English, French, German, Italian, Spanish, Portuguese, Swedish) plus Wikidata, in the paper (Data, Limits, E3), page, README, Zenodo, blog, Reddit and the collage and GIF footers (the THREATS line). New post hoc seed-edition test (results.json `seed_editions`; a new table in paper section 5.2). Of 30,430 single-edition people, all but 7 are in a seed edition. For births 1850 to 1899, 61% of Swedish-born people are only in Swedish Wikipedia (49% for 1700 to 1749). With 3+ editions Sweden falls from rank 1 to rank 5 and Norway leads. With a non-European-language edition Sweden ranks 7. The untested "largest edition" explanation is removed. E3's reading is reworded: the 3+ editions result holds only inside the seven-edition record, and the non-European-language slice is named as the more relevant bias measure. |
| M2 | The town expectation model now has country by half-century effects, as E2 does (06_analyse.py `_expected`). The no-country version is kept as `towns_over_nocountry` and the "without country" column of the paper's big-cities table. Rewritten: page lede and town section, README, blog (second paragraph and towns section), Reddit title 3, collage panel and its cities line, paper 5.3 and both town tables, Discussion, and figure fig_towns (both versions shown for the big cities). |
| M3 | New coordinate check in 04_places.py (`validate_buringh`); every town is listed with its status and reason in qa/buringh_coordinate_review.csv. Each town is matched by name or synonym to same-country GeoNames places of 5,000+. Of 2,262 towns: 2,020 confirmed, 161 unverified (no same-name place; coordinate valid and inside the country, kept), 49 repaired, 31 dropped and 1 merged. The repairs are 3 degrees-and-minutes, 17 garbled and 29 misplaced, each to the single large same-name place. Pest was merged with Buda into Budapest. Drops include towns whose true position was uncertain and 5 whose repaired point fell within 5 km of another town (Altona, Lokeren, North Shields, Vila Nova de Gaia, Windsor). Cardiff, Bristol, Sheffield, Krefeld, Coventry, Riga, Perpignan, Kielce and Mönchengladbach are now placed correctly. The audit was rerun: 0 mismatches. E2 was requoted everywhere (1.5). |
| M4 | Blog: "The first edition had two planned tests, H1 and H2 ... The four new tests in this edition were pre-specified in a second written plan made after the first edition's results were public". The earlier "I had written down in advance" and "I had planned a test for exactly this" are gone. Reddit: the same wording, with H1/H2 and E1 to E4 named. The frozen plan is untouched (hash still matches). |
| M5 | One base for the 1850 to 1899 cohort in all documentation statements: edition one's 166 territories, "about 11 to 7.0". The page note and blog no longer quote E1's 10 for that cohort beside it. "1850s" is replaced by "born 1850 to 1899" everywhere. The E1 table in the paper keeps 10 with its own base stated. |

## Should fix

| Item | What changed |
|---|---|
| S1 | "Elsewhere's population before 1800 is a rough estimate" now appears beside the early ratios: page lede and 64x tile, GIF frames before 1800, collage headline box, header, README, Zenodo, abstract, blog first paragraph, Reddit title 2 and results. |
| S2 | "11.120" now appears only in paper Table 1, the README's reproduction line (marked as edition one's three decimals), the page's edition-one chart card (marked "reproduced exactly"), and the blog's correction paragraph. Abstract and introduction use "about 11". |
| S3 | The page E4 card, blog E4 paragraph and collage line now say that D1 and D2 were made after a first E4 result and moved it from 1 to 2. The 10-birth hexagon rule is in Methods and D3. The HYDE population centre is read from results.json (`centres.population`) into the paper, figure and collage instead of being hard-coded. The GeoNames radius change (D5) now reports how many births it moved (flow_ext.json `geonames_radius_births_changed`). |
| S4 | Paper Methods and README now say that the hash records the code at the draw, that later changes did not change the retained set, and that the same seed redraws the same 150. |
| S5 | E3's verdict is stated in the blog, Reddit and collage, and the Reddit post lists all four verdicts. |
| S6 | Page E4 card: "the larger field thinned to the smaller one's number". The paper's E4 table now uses four decimals (1750 lower bound -0.0002). |
| S7 | Error rates are now shown on the header, blog (rate, interval, the review's 4 of 100 and edition one's 0 of 150), collage (both checks and edition one), and the page, README, paper and Reddit (ERRLINE). |
| S8 | Stated in the paper's E2 paragraph: Weimar, Zweibrücken, Kassel and Hanover are not coded as capitals, which biases E2 towards 1. Also on the page. The paper's town wording no longer calls Weimar a coded capital. |
| S9 | LICENSE's CC BY-NC-SA list now includes edition1.json, audit.json, check.json, flow_ext.json and towns_geonames.csv. The Gapminder line "Based on free material from GAPMINDER.ORG, CC-BY LICENSE" is now on the page (text and footer), collage, GIF, figure footers and paper. HYDE 3.3 is cited as the dataset (Klein Goldewijk 2024, doi:10.24416/UU01-94FNH0) in the paper, LICENSE and page. |
| S10 | A "genius" sentence (GENIUS in facts.py) is in the paper introduction, page note, blog and README. |
| S11 | Europe is defined as Natural Earth's continent, with all of Russia and without Turkey, with Istanbul's position explained, on the page, README, paper Limits, THREATS line and collage footer. |
| S12 | Paper Figure 2 legend moved to the lower left. Collage: Stockholm and Lund labels moved to the open Atlantic, and a frame added (the hexagon at the bottom edge sits inside the frame). Header: Stockholm and Paris labels moved to sea. GIF: six place names added, with boxes moved clear of labels. Page card: expected births to 2 significant figures, and the field bar labelled "fields, 1500 to 1949". The table's expected values are rounded. |
| S13 | Blog link text fixed. Zenodo E2 sentence adds "in the same country and half century". de la Croix et al. is cited as 2024. NOTES.md decision log added. The cover note names candidate journals and says fees are unverified. The paper is now about 7,100 words. README says "run manually". |
| S14 | README line added: "PLAN_2 is pre-specified in a second written plan; its wording is kept as frozen (so its hash still matches)". |

## Layout rules (author)

- Titles and subtitles are clear of all other text and panels, checked on the rendered image by `figlib.check_layout` (collage, header, every GIF frame).
- Backgrounds are pale mint-teal (#E6F2F1), not beige.

## Not done

- The review's own random sample (100 people) was not merged into qa/; it is quoted as the independent review's result.
- Capital coding was not extended to the missing court capitals; this is stated as a limitation instead.
