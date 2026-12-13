"""Step 12: release files. Blog post and meta, Reddit post, Zenodo metadata, CITATION.cff, LICENSE, README, cover note,
and the deterministic data-and-code zip. Every number from data/results.json; DOI from the DOI environment variable
(default: the all-versions DOI)."""
import json
import os
import re
import shutil
import zipfile
from common import (ROOT, REL, DATA, QA, AI_STATEMENT, YEAR, DOI_URL, DOI_BARE, PAGE_URL, REPO_URL, BLOG_URL, ORCID, SLUG,
                    sig2)
from facts import R, F, E1, E2, E3, E4, ED1, OVER, BIG, ERRLINE, ERRSHORT, THREATS, GENIUS, EARLY

BLOG = os.path.join(REL, "blog")
NAME = "Hotham_Geography_of_Genius"
LIC_DATA = ("Laouenan, M., Bhargava, P., Eyméoud, J.-B., Gergaud, O., Plique, G. and Wasmer, E. (2022). A cross-verified "
            "database of notable people, 3500BC-2018AD. Scientific Data 9, 290. https://doi.org/10.1038/s41597-022-01369-4. "
            "Data: https://doi.org/10.21410/7E4/RDAG3O, version 2.2. Licence: CC BY-NC-SA 4.0 "
            "(https://creativecommons.org/licenses/by-nc-sa/4.0/). Filtered, geographically assigned and aggregated.")


def blog():
    paras = [
        f"Pick anyone born between 1500 and 1749 who later made it into the big databases of notable people as a "
        f"scientist, writer, composer or inventor, and the odds are overwhelming that they were born in Europe. Per head of "
        f"the population of the time, Europe recorded about {F['rr15']} times as many of these births as the rest of the world "
        f"for people born 1500 to 1549, and about {F['rr17']} times for people born in the 1700s. By the cohort born 1900 to "
        f"1949 the multiple had fallen to about {F['rr19']}. The early numbers are the shakiest here, because "
        f"{EARLY}.",
        f"That is the first finding of the second edition of this study. The second is closer to home. Inside Europe, "
        f"capitals and university towns recorded more notable births than other towns of their size in the same country, "
        f"and a few, such as {F['over_names']}, recorded several times what a town like them would.",
        "{{IMG|fig_periods.png|Nine small maps of Europe covered in hexagons shaded from pale yellow to dark red, one for each half century from 1500 to 1949, showing the shaded area spreading outward from the Rhine and northern Italy|Recorded births per head of the population of the time, half century by half century.}}",
        "<h2>What is being counted</h2>",
        f"These are counts of who is written about, not of talent. {GENIUS} The source is a database of about 2.3 million "
        f"notable people built by Laouenan and colleagues in 2022 from seven Wikipedia editions (English, French, German, "
        f"Italian, Spanish, Portuguese and Swedish) and Wikidata. Someone written about only in Norwegian, Russian or "
        f"Japanese is almost never in it. I took the {F['people']} people born from 1500 to 1949 whose main occupation is "
        f"recorded as scientist, writer, composer or inventor and who have a birthplace on the map, and counted them against "
        f"estimates of how many people lived in each place at the time.",
        "<h2>Europe's lead, and how it shrank</h2>",
        f"Until about 1700 Europe's lead per head sat at around 150 times. Then it fell in every half century: about "
        f"{F['rr17']} times in the 1700s, {F['rr1800']} for people born 1800 to 1849 and {F['rr19']} for 1900 to 1949. "
        f"The first edition had two planned tests, H1 and H2, and both reproduce exactly. The four new tests in this edition "
        f"were pre-specified in a second written plan made after the first edition's results were public, and this fall "
        f"(E1) is supported by it. The likely ranges are wide, because a handful of very large countries decide the "
        f"numbers, but the fall survives them.",
        "{{IMG|fig_e1.png|Line chart on a log scale of Europe's rate as a multiple of elsewhere's, flat at about 150 until 1650 and then falling to about 5 by 1900|Europe's recorded lead per head, by half century of birth.}}",
        f"Much of the fall is the Americas. For people born 1900 to 1949 the non-European births in the record are dominated "
        f"by the United States, Latin America and Canada. The centre of all recorded births drifted from the Upper Rhine in "
        f"the early 1500s to the sea off western Ireland by 1900, while the centre of the world's population stayed in "
        f"Central Asia.",
        "<h2>Is the gap just Wikipedia?</h2>",
        f"Partly, and it can be measured. For people born 1850 to 1899, the first edition's cohort, Europe recorded about "
        f"{F['h1_s']} times elsewhere's births per head. If that came from lots of minor figures with one article, it should "
        f"shrink when I count only people with articles in three or more languages. It does not (the third test, E3, is not "
        f"supported). But that only holds inside a record already chosen from seven Western European Wikipedias. When I "
        f"count only people who appear in at least one non-European language edition, such as Arabic, Chinese, Hindi, "
        f"Japanese, Persian or Turkish, the gap falls from about {F['h1_s']} times to about {F['e3_ne']}. Whose languages "
        f"count matters a great deal.",
        "{{IMG|fig_e3.png|Dot and interval chart of Europe's ratio to elsewhere for different slices of the record, with the non-European-language slice clearly lower|Europe's ratio on different slices of the record, people born 1850 to 1899.}}",
        f"The same rule explains a puzzle. Sweden has the highest recorded rate of any country in most half centuries. But "
        f"Swedish is one of the seven seed editions, and {F['swe_sv']} of Swedish-born people born 1850 to 1899 are only in "
        f"Swedish Wikipedia. Count only people in three or more editions and Sweden falls from first to "
        f"rank {F['swe_rank3']}, and {F['top3_name']}, which has no seed edition of its own, comes first.",
        f"This also corrects the first edition's headline, which gave the ratio as 11.120 with a range of {F['h1_ci']}. The "
        f"number reproduces exactly, but that range treated every person as independent. Allowing for the way people cluster "
        f"by country, it runs from {F['h1_cl_ci']}. About {F['h1_s']} times, give or take a factor of three, is what the data "
        f"support.",
        "<h2>Towns that punched above their weight</h2>",
        f"Below the level of countries the record gets more interesting. Using Buringh's estimates of the population of "
        f"European towns at every half century, I compared each town's recorded births with what a town of its size in the "
        f"same country and half century would expect. {F['top_name']} recorded about {F['top_oe']} times its expected number; "
        f"{', '.join(o[1] for o in OVER[1:7])} are close behind. They are university towns, court towns and towns whose "
        f"country has changed since, full of professors, officials and musicians whose children went into the same lines of "
        f"work and the same reference books. An earlier version of this list, which did not allow for country, was led by "
        f"Swedish and Swiss towns, which mostly reflected their countries' high rates.",
        "{{IMG|fig_towns.png|Two dot charts: European towns with recorded births several times their expected number, and the largest cities of 1850 with and without allowing for country|Towns far above expectation, and the big cities of 1850.}}",
        f"One of the new tests (E2) was planned for exactly this. Towns that were a capital or had a university recorded about "
        f"{F['e2']} times the births of towns of the same size in the same country and half century (likely range "
        f"{F['e2_ci']}), so E2 is supported. Among the great cities, allowing for country, London recorded about "
        f"{F['london_oe']} of its expected number, Paris about {F['paris_oe']} and Vienna about {F['vienna_oe']}.",
        "<h2>Four fields</h2>",
        f"Each field has its own map. Scientists cluster in the German lands, Scandinavia and Britain; composers in Italy, "
        f"Central Europe and the Low Countries; inventors are few and, after 1800, very American. I expected composers to "
        f"be more concentrated in a few places than scientists in every period. They were slightly more concentrated in all "
        f"nine, but clearly so in only {F['e4_k']}, and that two only after two changes to the hexagons that I made once a "
        f"first result was in, so that test (E4) is not supported.",
        "{{IMG|fig_fields.png|Four small hexagon maps of Europe for scientists, writers, composers and inventors born 1850 to 1899, above a line chart of each field's rate in Europe and elsewhere|The four fields, born 1850 to 1899, on one colour scale.}}",
        "<h2>Who is in the record, and where they went</h2>",
        f"Women are {F['wom_all']} of these people, rising from {F['wom_1500']} of those born in the early 1500s to "
        f"{F['wom_1900']} of those born 1900 to 1949, and {F['wom_wri']} of writers but only {F['wom_sci']} of scientists. "
        f"And a birthplace is not where the work was done: of those with a known place of death, {F['mv_50']} died more than "
        f"50 km from where they were born and {F['mv_ctry']} in another country, most often Paris, London, Berlin or Vienna.",
        "<h2>How good is the record?</h2>",
        f"A random check of 150 people against their Wikidata entries found {F['chk_k']} clear errors ({F['chk_p']}, likely "
        f"range {F['chk_ci']}): four birth years that differ from Wikidata, none enough to move the person into another half "
        f"century, and one composer whom Wikidata lists only as an architect. An independent review checked 100 more and "
        f"found {F['rev_k']} ({F['rev_p']}). The first edition's check found 0 of 150, but it only checked the copying. These "
        f"checks are AI-assisted readings, to be reviewed by me before release. The review also found that some town "
        f"coordinates in the population source were wrong; I corrected {F['coord_fixed']} and dropped {F['coord_dropped']}.",
        "<h2>Explore it</h2>",
        f"The interactive map lets you slide through the half centuries, switch between the four fields, click any hexagon "
        f"or town for its timeline and its best known people born before 1900, and compare two places side by side: "
        f"<a href=\"{PAGE_URL}\">{PAGE_URL}</a>. You can find the <a href=\"{{{{DOI_URL}}}}\">paper, data and code</a> "
        f"on Zenodo.",
        f"<em>{AI_STATEMENT}</em>",
    ]
    html = "\n".join(p if p.startswith("<h2>") or p.startswith("{{IMG") else "<p>%s</p>" % p for p in paras)
    html = html.replace("{{DOI_URL}}", DOI_URL)
    bad = re.findall(r"[–—]| - | -- ", re.sub(r"<[^>]+>", " ", html))
    assert not bad, "dash used as punctuation in the blog: %r" % bad
    os.makedirs(BLOG, exist_ok=True)
    open(os.path.join(BLOG, "post.html"), "w").write(html + "\n")
    for f in ("fig_periods.png", "fig_e1.png", "fig_e3.png", "fig_towns.png", "fig_fields.png"):
        shutil.copyfile(os.path.join(ROOT, "blog", f), os.path.join(BLOG, f))
    meta = {"title": "The geography of genius, second edition: where the record's scientists, writers, composers and inventors were born",
            "excerpt": f"Per head of the population of the time, Europe recorded about {F['rr17']} times the rest of the world's "
                       f"notable births in the 1700s and about {F['rr19']} times by 1900 to 1949. Small university towns did far better than their size.",
            "seo_description": "A data study of where recorded scientists, writers, composers and inventors were born, 1500 to 1949, "
                                "per head of the population of their time: hexagons, towns, fields and documentation bias.",
            "header_alt": "Hexagon map of Europe shaded by recorded births per head for people born 1850 to 1899, beside the title The Geography of Genius",
            "url": BLOG_URL}
    json.dump(meta, open(os.path.join(BLOG, "meta.json"), "w"), indent=1, ensure_ascii=False)
    words = len(re.sub(r"\{\{IMG[^}]*\}\}|<[^>]+>", " ", html).split())
    print("blog words", words)
    return words


def reddit():
    t = f"""# Reddit post (r/dataisbeautiful)

## Title options
1. [OC] Where the record's scientists, writers, composers and inventors were born, per head of the population of the time, 1500 to 1949
2. [OC] Europe recorded about {F['rr17']}x the rest of the world's notable births per head in the 1700s, and about {F['rr19']}x by 1900 to 1949 (early populations are rough estimates)
3. [OC] Allowing for size and country, towns like {', '.join(o[1] for o in OVER[:3])} recorded several times the notable births you would expect

## Image
geography-of-genius.png (2400 x 3000) and geography-of-genius.gif.

## Comment (source and tools)
Data: the cross-verified database of notable people (Laouenan et al. 2022, Scientific Data; CC BY-NC-SA 4.0), built
from seven Wikipedia editions (English, French, German, Italian, Spanish, Portuguese, Swedish) and Wikidata:
{F['people']} scientists, writers, composers and inventors born 1500 to 1949 with a birthplace. Population of the time:
HYDE 3.3 (Klein Goldewijk) and Gapminder via Our World in Data (CC BY 4.0; based on free material from GAPMINDER.ORG,
CC-BY LICENSE); European towns: Buringh (2020, CC0); capitals and universities: Wikidata (CC0); maps: Natural Earth.

Method: births per million residents of the time, per half century, in present-day countries, 100 km hexagons and European
towns. Intervals resample whole countries. Edition one's two planned tests (H1, H2) reproduce exactly; the four new tests
(E1 to E4) were pre-specified in a second written plan made after edition one's results were public.

Results:
- E1, Europe's lead narrows: about {F['rr17']}x for births in the 1700s ({F['rr17_ci']}; {EARLY}) to {F['rr19']}x for 1900
  to 1949 ({F['rr19_ci']}). Supported.
- E2, capitals and university towns: about {F['e2']}x towns of their size in the same country and half century
  ({F['e2_ci']}). Supported.
- E3, counting only people in 3+ language editions does not shrink the gap. Not supported. But counting only people in a
  non-European-language Wikipedia cuts the 1850 to 1899 gap from about {F['h1_s']}x to {F['e3_ne']}x.
- E4, composers more concentrated than scientists: clearly so in only {F['e4_k']} of {F['e4_m']} half centuries. Not supported.

Caveats: this is who is written about, not talent. {THREATS} {ERRLINE}

Tools: Python (pandas, geopandas, statsmodels, matplotlib), MapLibre for the map.
Interactive map: {PAGE_URL}

{AI_STATEMENT}
"""
    open(os.path.join(ROOT, "reddit", "post.md"), "w").write(t)


def licence():
    t = f"""MIT License (code)

Copyright (c) {YEAR} Tristan Hotham

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

The MIT licence above covers the code only: code/, reddit/collage.py and the
scripts in index.html.

Licences, file by file
----------------------
Derived data that hold rows derived from the cross-verified database of notable
people (data/people.csv.gz, data/country_counts.csv, data/hex_counts.csv,
data/town_periods.csv, data/town_oe.csv, data/edition1_people.csv,
data/edition1_counts.csv, data/edition1.json, data/audit.json,
data/check.json, data/flow_ext.json, data/top_people.json, data/results.json,
data/towns_geonames.csv (with GeoNames, CC BY 4.0), page_data.json, the
tables in qa/), and every figure or image that shows them
(blog/, release/blog/, release/paper/figures/, reddit/, header.png):
Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International
(CC BY-NC-SA 4.0, https://creativecommons.org/licenses/by-nc-sa/4.0/). Attribution:
{LIC_DATA}
The archive's metadata states CC BY-SA 4.0 while the licence bundled with the
data states CC BY-NC-SA 4.0; this study follows the stricter bundled licence.

Population tables derived only from HYDE 3.3 and Gapminder (data/country_periods.csv,
data/hex_pop.csv): CC BY 4.0. Based on free material from GAPMINDER.ORG, CC-BY
LICENSE, via Our World in Data; HYDE 3.3, Klein Goldewijk et al., CC BY 4.0.

Text (README.md, PLAN_2.md, the paper's text, the blog text, index.html text):
CC BY 4.0, where it embeds no rows of the database.

Upstream sources and licences:
  Laouenan et al. (2022), cross-verified database v2.2: CC BY-NC-SA 4.0 (as above).
  HYDE 3.3 population: Klein Goldewijk, K. (2024), History Database of the
  Global Environment 3.3, Utrecht University, doi:10.24416/UU01-94FNH0 (see
  also Klein Goldewijk et al. 2017, doi:10.5194/essd-9-927-2017), read from the
  Zenodo mirror record 23208896: CC BY 4.0.
  Our World in Data, population (historical): CC BY 4.0; Gapminder: CC BY.
  Buringh, E. (2020), European urban population, 700 - 2000, DANS,
  doi:10.17026/DANS-XZY-U62Q: CC0 1.0 (data/towns_buringh.csv; coordinates
  checked and partly repaired, see qa/buringh_coordinate_review.csv).
  Natural Earth country list (data/countries_ne10m.csv): public domain.
  Wikidata (capitals, universities, country points, the random check): CC0 1.0.
  GeoNames cities5000 (town names outside Europe): CC BY 4.0, geonames.org.
  Natural Earth: public domain.
  Base map on the page: OpenFreeMap, (c) OpenMapTiles, (c) OpenStreetMap
  contributors (display only; no OpenStreetMap data are in any file here).
"""
    open(os.path.join(ROOT, "LICENSE"), "w").write(t)


def citation():
    t = f"""cff-version: 1.2.0
message: "If you use this study, please cite it as below."
title: "The Geography of Genius (second edition): where recorded scientists, writers, composers and inventors were born, 1500 to 1949"
authors:
  - family-names: Hotham
    given-names: Tristan
    affiliation: Independent researcher
    orcid: "https://orcid.org/{ORCID}"
version: "2"
doi: "{DOI_BARE}"
url: "{PAGE_URL}"
repository-code: "{REPO_URL}"
license: CC-BY-NC-SA-4.0
"""
    open(os.path.join(ROOT, "CITATION.cff"), "w").write(t)


def zenodo():
    desc = (f"<p>Second edition. Where were the scientists, writers, composers and inventors recorded in a large database of "
            f"notable people born, per head of the population of their own time, 1500 to 1949? {F['people']} people, by half "
            f"century, in present-day countries, 100 km hexagons and European towns.</p><p>Europe recorded about {F['rr17']} "
            f"times elsewhere's births per head for people born in the 1700s and about {F['rr19']} times for 1900 to 1949 "
            f"({EARLY}). The database was built from seven Wikipedia editions and Wikidata. "
            f"Capitals and university towns recorded about {F['e2']} times towns of their size in the same country and half "
            f"century. Counting only people in a "
            f"non-European-language Wikipedia cuts the gap for births 1850 to 1899 from about {F['h1_s']} to {F['e3_ne']} times. "
            f"The first edition's two planned tests are recomputed exactly.</p><p>{THREATS} {ERRLINE}</p>"
            f"<p>Interactive map: <a href=\"{PAGE_URL}\">{PAGE_URL}</a></p><p>Data: {LIC_DATA}</p>")
    m = {"title": "The Geography of Genius (second edition): where recorded scientists, writers, composers and inventors were born, 1500 to 1949",
         "upload_type": "publication", "publication_type": "workingpaper", "publication_date": YEAR, "version": "2",
         "creators": [{"name": "Hotham, Tristan", "affiliation": "Independent researcher", "orcid": ORCID}],
         "description": desc, "license": "cc-by-nc-sa-4.0", "notes": AI_STATEMENT, "doi_all_versions": DOI_BARE,
         "keywords": ["historical geography", "notable people", "birthplaces", "population", "Wikipedia", "documentation bias"],
         "related_identifiers": [{"identifier": PAGE_URL, "relation": "isSupplementedBy"},
                                 {"identifier": REPO_URL, "relation": "isSupplementedBy"},
                                 {"identifier": "10.5281/zenodo.25134681", "relation": "isNewVersionOf"},
                                 {"identifier": "10.1038/s41597-022-01369-4", "relation": "references"}]}
    os.makedirs(os.path.join(REL, "zenodo"), exist_ok=True)
    json.dump(m, open(os.path.join(REL, "zenodo", "metadata.json"), "w"), indent=1, ensure_ascii=False)


def cover():
    t = ("# Cover note\n\nSecond edition of a working paper released on Zenodo. If it is later offered to a journal, "
         "candidates to consider are Historical Methods: A Journal of Quantitative and Interdisciplinary History, the Journal "
         "of Historical Geography, Explorations in Economic History, EPJ Data Science and Scientific Data (as a data "
         "descriptor). Journal fees (article processing charges) and open-access terms are unverified and must be checked on "
         "each journal's own pages before submission; nothing here claims anything about charges.\n")
    os.makedirs(os.path.join(REL, "paper"), exist_ok=True)
    open(os.path.join(REL, "paper", "cover_note.md"), "w").write(t)


def zipit():
    out = os.path.join(REL, "zenodo", SLUG + "_data_and_code.zip")
    files = []
    for d in ("code", "data", "qa"):
        for dp, dn, fn in os.walk(os.path.join(ROOT, d)):
            dn[:] = sorted(x for x in dn if x not in ("__pycache__", "before_review"))
            for f in sorted(fn):
                files.append(os.path.join(dp, f))
    for f in ("README.md", "LICENSE", "CITATION.cff", "PLAN_2.md", "NOTES.md", "index.html"):
        files.append(os.path.join(ROOT, f))
    with zipfile.ZipFile(out + ".tmp", "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(files):
            zi = zipfile.ZipInfo(os.path.relpath(p, ROOT), date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            z.writestr(zi, open(p, "rb").read())
    os.replace(out + ".tmp", out)
    print("zip KB", os.path.getsize(out) // 1024)


if __name__ == "__main__":
    blog()
    reddit()
    licence()
    citation()
    zenodo()
    cover()
    import readme
    readme.main()
    zipit()
