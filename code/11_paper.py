"""Step 11: the paper (LaTeX, xelatex), every number from data/results.json via facts.py. Writes
release/paper/Hotham_Geography_of_Genius.tex and .pdf and copies the PDF to release/zenodo/."""
import os
import re
import shutil
import subprocess
from common import ROOT, REL, DOI_URL, PAGE_URL, REPO_URL, AI_STATEMENT, YEAR, PERIODS, FIELDS, sig2
from facts import (R, F, E1, E2, E3, E4, ED1, CHK, OVER, BIG, ERRLINE, THREATS, GENIUS, EARLY, nice, town_name, hex_name, CNAME)

PAP = os.path.join(REL, "paper")
FIG = os.path.join(PAP, "figures")
NAME = "Hotham_Geography_of_Genius"


def tex(s):
    s = re.sub(r"Figure~\\ref\{fig:([\w]+)\}", lambda m: "FIGREFZZ" + m.group(1).replace("_", "UU") + "ZZ", s)
    s = s.replace("\\", "\\textbackslash{}")
    for a, b in (("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", "\\_"), ("~", "\\textasciitilde{}")):
        s = s.replace(a, b)
    s = re.sub(r"FIGREFZZ(\w+?)ZZ", lambda m: "Figure~\\ref{fig:" + m.group(1).replace("UU", "_") + "}", s)
    s = s.replace("×", "$\\times$").replace("÷", "/").replace("–", "--")
    return s


def P(t):
    return tex(t) + "\n\n"


def fig(f, cap, w="\\textwidth"):
    return ("\\begin{figure}[htbp]\\centering\\includegraphics[width=%s]{figures/%s}\\caption{%s}\\label{fig:%s}\\end{figure}\n\n"
            % (w, f, tex(cap), f[:-4]))


def table(head, rows, cap, spec=None):
    spec = spec or ("l" + "r" * (len(head) - 1))
    out = "\\begin{table}[htbp]\\centering\\footnotesize\\caption{%s}\\begin{tabular}{%s}\\toprule\n" % (tex(cap), spec)
    out += " & ".join(tex(h) for h in head) + "\\\\\\midrule\n"
    for r in rows:
        out += " & ".join(tex(str(c)) for c in r) + "\\\\\n"
    return out + "\\bottomrule\\end{tabular}\\end{table}\n\n"


def pl(p):
    return "%d--%d" % (int(p), int(p) + 49)


def body():
    b = ""
    PER = [str(p) for p in PERIODS]
    W, M = R["women"], R["movement"]
    b += "\\section{Introduction}\n\n"
    b += P(f"Where were the people whom later writers judged worth recording born? The question is old, and in the last decade large "
           f"biographical databases built from Wikipedia and Wikidata have made it possible to count hundreds of thousands of "
           f"people at once (Schich et al. 2014; Yu et al. 2016; Laouenan et al. 2022; Serafinelli and Tabellini 2022). "
           f"These counts are easy to misread. They are counts of who is written about, by whom, and in which languages; "
           f"they are not measures of ability, and they are not counts of the talented.")
    b += P(GENIUS + " The phrase is kept because it names a long tradition of counting eminent people by place, and "
           "because the study's purpose is to show how much of that tradition's map is a map of records.")
    b += P(f"This paper asks a narrower question. For scientists, writers, composers and inventors in the cross-verified "
           f"database of notable people (Laouenan et al. 2022), where were they born, per head of the population of their "
           f"own time, from 1500 to 1949? It follows that question over time, below the level of countries, across the four "
           f"fields, and through the documentation of the source itself.")
    b += P(f"The first edition of this study (Hotham 2026, edition one) looked at one cohort, people born 1850 to 1899, by "
           f"country. Its two planned tests found that Europe recorded about {F['h1_s']} times the births per resident of "
           f"elsewhere and that composers were no more European than writers. This second edition keeps those tests and "
           f"reproduces them exactly (section 4). It then adds nine half-century cohorts from 1500 to 1949, each against the "
           f"population of its time; 100 km hexagons and European towns below the level of countries; maps for each field; "
           f"where people died; women's share; and a direct measure of how the source's language coverage shapes the European "
           f"lead. It also replaces the first edition's three-decimal headline with intervals that allow for clustering by "
           f"country, which are much wider. The extension tests were pre-specified in a second written plan after the first "
           f"edition's results were known, and before any extension result was computed. An independent review of a first "
           f"build of this edition found that the source's inclusion rule had been misdescribed, that the town comparisons "
           f"did not allow for country and that some town coordinates were wrong; all three are corrected here.")
    b += P(f"The main findings are these. Europe's recorded lead per head was very large in every period, about "
           f"{F['rr15']} times for births in 1500 to 1549 and about {F['rr17']} times for births in the 1700s, and it narrowed "
           f"to about {F['rr19']} times for births in 1900 to 1949; the early multiples rest on rough estimates of the "
           f"population outside Europe. Inside Europe, capitals and university towns recorded about {F['e2']} times the "
           f"births of other towns of the same size in the same country and period. Allowing for country, a few university "
           f"and court towns ({F['over_names']}) recorded several times what their size predicts. Requiring that a person "
           f"appears in three or more Wikipedia language editions does not shrink Europe's lead; counting only people found in "
           f"a non-European-language edition shrinks it by about a third. Composers were not clearly more concentrated than "
           f"scientists.")
    b += "\\section{Data}\n\n"
    b += "\\subsection{People}\n\n"
    b += P(f"The source is version 2.2 of the cross-verified database of notable people (Laouenan et al. 2022), which merges "
           f"biographical information from several Wikipedia language editions and Wikidata for about 2.29 million people. "
           f"Each record carries a Wikidata identifier, birth and death years, sex as recorded, a main occupation coded from "
           f"the text of the biographies at three levels of detail, the coordinates of the birthplace and place of death "
           f"where known, and the list of Wikipedia editions that hold an article about the person. The file was read in "
           f"place once and filtered to everyone with a numeric birth year from 1490 to 1959.")
    b += P(f"The four fields are those of edition one, by exact main-occupation label: science (scientist, biologist, "
           f"chemist, mathematician, physicist, astronomer, geologist, statistician and computer scientist, pooled), writer, "
           f"composer and inventor. Neighbouring labels such as poet, novelist, engineer or physician are not included, so "
           f"the counts are of people whose main recorded occupation is one of these exact labels. The extension keeps "
           f"births from 1500 to 1949, one row per Wikidata identifier, and drops {R['flow']['century_precision']} people whose "
           f"birth is known only to the century. Of {F['candidates']} people, {F['no_point']} have no usable birth point and "
           f"{F['people']} remain with a point in a present-day country: {F['sci']} scientists, {F['wri']} writers, "
           f"{F['com']} composers and {F['inv']} inventors. Births after 1949 are left out: many of those people are alive, "
           f"careers are unfinished, and the source's coverage of living people differs from its coverage of the dead.")
    b += P(f"The database is not a sample of anything, and its inclusion rule shapes every result. Laouenan and colleagues "
           f"built it by collecting the biographies in seven Wikipedia editions, English, French, German, Italian, Spanish, "
           f"Portuguese and Swedish, and matching them with Wikidata; they then cross-checked dates, places and occupations "
           f"between sources. A person written about only in, say, Norwegian, Dutch, Russian, Chinese or Japanese is therefore "
           f"almost never in the record. The data confirm this: of the {F['single_total']} people in the four fields who appear "
           f"in only one Wikipedia edition, all but {F['single_other']} are in one of the seven. The rule raises Europe against "
           f"elsewhere, favours the Spanish- and Portuguese-speaking Americas, and favours Sweden over the other Nordic "
           f"countries; section 5.2 measures the last of these. The archive's metadata states CC BY-SA 4.0, while the licence "
           f"file bundled with the data states CC BY-NC-SA 4.0; as in edition one, this study follows the stricter bundled "
           f"licence for every derived file that holds rows or aggregates from the database.")
    b += "\\subsection{Population of the time}\n\n"
    b += P(f"Three denominators are used, all estimates before 1900. For countries, Our World in Data's historical "
           f"population series, which uses HYDE 3.3 (Klein Goldewijk et al. 2017) before 1800 and Gapminder from 1800, was "
           f"interpolated log-linearly by year and summed over the fifty years of each cohort to give person-years. For "
           f"hexagons, HYDE 3.3 gridded population counts (Klein Goldewijk 2024) for 1500, 1600, 1700, 1750, 1800, 1850, 1900 and 1950 were read "
           f"from a public mirror of the HYDE files by HTTP range requests, summed from 5 arc-minute cells to 0.25 degrees, "
           f"and interpolated in the same way. For towns, Buringh's estimates of the population of {F['e2_towns']} European "
           f"towns and cities at 1500, 1550 and every fifty years to 1950 (Buringh 2021) give person-years as fifty times the "
           f"mean of the start and end populations. Buringh marks many values as imputed or proxied; they are kept. A global series of city sizes "
           f"(Reba et al. 2016) covers only large cities and states no licence for its files, so it was not used.")
    b += "\\subsection{Places}\n\n"
    b += P(f"Countries are today's, from Natural Earth's 1:10m polygons, with points just off the coast given to the "
           f"nearest country within 25 km. Europe is Natural Earth's continent of that name, including all of Russia, as in "
           f"edition one. Hexagons are 100 km in circumradius (about 26,000 square kilometres) on the Equal Earth projection, "
           f"so all have the same area. A birth belongs to a European town when its point lies within a radius that grows "
           f"with the town's size (3 km plus half the square root of its 1900 population in thousands, kept between 5 and 20 "
           f"km), to the nearest such town relative to its radius. Outside Europe, births are named by the nearest GeoNames "
           f"town of 5,000 or more people today, for counts only. Capitals are the capitals of countries, sovereign states "
           f"and historical countries in Wikidata whose dates cover the middle of the half century; university towns are "
           f"those within 10 km of a Wikidata university founded by the middle of the half century.")
    b += "\\section{Methods}\n\n"
    b += P(f"The rate is recorded births per million mean residents in the half century, that is fifty million times the "
           f"births divided by the person-years; town rates are per 100,000. A hexagon is shaded by rate only with at least "
           f"five births in the period and field; with one to four it is hatched, and the legend of every map says so. "
           f"Country and town top lists need at least twenty and five births respectively, countries at least a million "
           f"residents, and hexagons at least 100,000 residents and ten births (the last two are deviations, section 8). A "
           f"town's expected births come from a Poisson model of town-periods with log person-years as offset, a quadratic in "
           f"log population and country by half-century effects; the version without country effects, which the plan "
           f"described, is kept as a labelled comparison.")
    b += P(f"Edition one's two tests (H1 and H2) were recomputed exactly as its plan wrote them, from the same three "
           f"pinned files, with log rate-ratio Wald intervals. The extension's four tests (E1 to E4) follow a second written "
           f"plan (PLAN_2.md), whose SHA-256 hash was recorded before any extension result. Intervals for E1 and E3 resample "
           f"whole present-day countries with replacement, separately within Europe and elsewhere (2,000 draws, percentile "
           f"intervals; Efron and Tibshirani 1993); E2 uses a Poisson model with standard errors clustered by country (Cameron et al. 2008); E4 resamples "
           f"countries 1,000 times. A test is supported when its 95% interval excludes the null in the stated direction, read "
           f"from unrounded bounds.")
    b += P(f"E1 compares Europe's rate ratio to elsewhere for births in 1900 to 1949 with the same ratio for the two 1700s "
           f"cohorts pooled. E2 fits a Poisson model to European town-periods with at least 5,000 residents at the start, with "
           f"fixed effects for country by period, log population and its square, and one indicator for a capital or "
           f"university town. E3 divides Europe's ratio among people in at least three Wikipedia language editions by the "
           f"ratio among all people, for edition one's exact cohort and territories. E4 compares the concentration of "
           f"composers and scientists across hexagons, measured by the Gini coefficient of births against population; "
           f"because a field with fewer records looks more concentrated by chance, the larger field is randomly thinned to "
           f"the size of the smaller twenty times before the comparison.")
    b += P(f"Three choices in the methods matter more than the rest. The first is the interval. Births of recorded people "
           f"are not independent events: they cluster in families, institutions and countries, and a country's record is "
           f"shaped by the size and habits of its own Wikipedia editions. Treating each person as an independent Poisson count "
           f"gives intervals that are far too narrow. Resampling whole countries is the simplest way to let the interval "
           f"reflect how much the answer depends on which countries happen to be in the data. With few large clusters this "
           f"is itself an approximation, and some country-resampled intervals are wide and lopsided. The second is the "
           f"minimum sample. A hexagon with one recorded birth and a small population can show an enormous rate; the "
           f"hatching rule keeps such hexagons visible as places where something was recorded without colouring them by a "
           f"rate the data cannot support. The third is the size matching in E4. A Gini coefficient computed from a few "
           f"hundred births across thousands of hexagons is high by construction, because most hexagons have none. Thinning "
           f"the larger field to the smaller one's count compares like with like; without it, composers, the smaller "
           f"field in most periods, would look more concentrated simply because there are fewer of them.")
    b += P(f"Every country-period cell and every town in any top list was recomputed from the source rows by separate code "
           f"(prepared polygons rather than a spatial index; brute-force distances rather than a tree). All "
           f"{n_audit()} cells agree. The audit reuses Buringh's coordinates, so it could not catch the town coordinate errors "
           f"that the independent review found; those were found by matching each town's name to GeoNames and are corrected "
           f"(section 8). A random sample of 150 people was drawn with a new seed after the analysis code was hashed "
           f"(qa/code_frozen_for_check.sha256) and compared with each person's Wikidata entry. The hash records the code at "
           f"the draw; later changes (D1 to D5 below, and file formats) did not change the set of people retained, and the "
           f"same seed redraws the same 150. An independent review drew 100 more. Both checks are AI-assisted readings, to "
           f"be reviewed by the author before release.")
    b += "\\section{Edition one's planned tests, recomputed}\n\n"
    rows = [["H1: Europe / elsewhere, 1850--99", "11.120 (10.741 to 11.513)", "%s (%s)" % (F["h1"], F["h1_ci"]), F["h1_v"]],
            ["H2: composers / writers", "1.014 (0.923 to 1.114)", "%s (%s)" % (F["h2"], F["h2_ci"]), F["h2_v"]]]
    b += table(["Test", "Published", "Recomputed", "Verdict"], rows,
               "Edition one's two planned tests, published and recomputed from the same inputs.", "lllr")
    b += P(f"Both tests reproduce to the third decimal: {F['ed1_n']} people in {F['ed1_units']} territories, with the same "
           f"exclusions. Two things change in how they should be read. First, the Wald interval for H1 treats every "
           f"person as an independent draw. People cluster within countries, and the ratio depends heavily on a few very "
           f"large countries (China and India above all, whose populations dominate the denominator elsewhere). Resampling "
           f"whole countries gives an interval of {F['h1_cl_ci']} around the same estimate. The honest headline is that Europe "
           f"recorded about {F['h1_s']} times as many of these births per head, give or take a factor of three, not "
           f"{F['h1']} times. Second, edition one's rule called H2 partly supported because the estimate was above one. "
           f"With an interval of {F['h2_ci']} and a two-sided p of {F['h2_p']}, the plain reading is that composers and "
           f"writers were equally European.")
    b += fig("fig_ed1.png", "Edition one's tests recomputed. Left: H1 with the planned interval and with countries resampled. "
             "Right: Europe's ratio to elsewhere for composers and writers.")
    b += "\\section{Results}\n\n\\subsection{Over time: Europe's lead narrowed after 1700}\n\n"
    rows = []
    for p in PER:
        e = E1["periods"][p]
        rows.append([pl(p), "{:,}".format(e["n_E"]), "{:,}".format(e["n_O"]), "%.2f" % e["rate_E"], "%.3f" % e["rate_O"],
                     "%s (%s to %s)" % (sig2(e["rr"]), sig2(e["lo"]), sig2(e["hi"]))])
    b += table(["Born", "Europe", "Elsewhere", "Rate, Europe", "Rate, elsewhere", "Ratio (95% interval)"], rows,
               "Recorded births in the four fields and rates per million mean residents per half century, Europe against "
               "elsewhere, today's countries. Intervals resample countries.")
    b += P(f"Europe's recorded rate rose from {E1['periods']['1500']['rate_E']:.1f} per million residents per half century "
           f"for people born 1500 to 1549 to {E1['periods']['1900']['rate_E']:.0f} for people born 1900 to 1949. Elsewhere it "
           f"rose far faster, from {E1['periods']['1500']['rate_O']:.2f} to {E1['periods']['1900']['rate_O']:.1f}, so the ratio "
           f"fell. Until 1700 it stayed at about 150 times; it then fell in every half century. E1 is supported: the ratio of "
           f"the 1900 to 1949 multiple to the 1700s multiple is {F['e1']} (95% interval {F['e1_ci']}), from about {F['rr17']} "
           f"times ({F['rr17_ci']}) to about {F['rr19']} times ({F['rr19_ci']}). The fall is common to all four fields "
           f"(Figure~\\ref{{fig:fig_e1}}). Much of it comes from the Americas: elsewhere's recorded births in 1900 to 1949 are "
           f"dominated by the United States, Latin America and Canada, which are settler societies whose records are written "
           f"largely in European languages.")
    rr = {f: E1["by_field"][f] for f in FIELDS}
    b += P(f"By field, the 1700s multiples were largest for composers and scientists and smallest for writers, whose "
           f"records outside Europe begin earlier, for example in Latin America. For births in 1900 to 1949 the four fields "
           f"converge on about {sig2(rr['science']['1900']['rr'])} (scientists), {sig2(rr['writer']['1900']['rr'])} (writers), "
           f"{sig2(rr['composer']['1900']['rr'])} (composers) and {sig2(rr['inventor']['1900']['rr'])} (inventors). Inventors are "
           f"the one field where Europe's lead was modest for most of the period, mainly because the United States records "
           f"many inventors born after 1800.")
    b += fig("fig_e1.png", "Europe's recorded births per head as a multiple of elsewhere's, by half century of birth.")
    b += P(f"The maps show the same story from the inside (Figure~\\ref{{fig:fig_periods}}). Before 1650 the recorded births "
           f"form a narrow band from the Low Countries through the Rhineland and Switzerland to northern Italy, with outliers "
           f"in Spain and Portugal. The band widens to France, Britain and the German lands in the 1700s and to Scandinavia, "
           f"the Habsburg lands and Russia after 1800. The centre of recorded births, the mean of the birth points on the "
           f"globe, moved from {F['c1500']} for the 1500 to 1549 cohort to {F['c1900']} for the 1900 to 1949 cohort: north-west "
           f"by about 1,400 km, from the Upper Rhine to the sea off western Ireland, pulled west by the Americas "
           f"(Figure~\\ref{{fig:fig_centre}}). The same centre computed for HYDE population stayed in Central Asia, between "
           f"{F['cpop']}.")
    b += P(f"Two features of the maps need care in reading. Hexagons on coasts hold sea as well as land, so their population "
           f"is that of a strip of coast and their rate can be high where a port city's births and residents fall in one "
           f"hexagon. And hatched hexagons are not empty: they are places where one to four people were recorded, too few to "
           f"rate. In the early periods most of Europe outside the core band is hatched rather than blank, which shows that "
           f"the record reaches almost everywhere in Europe but thinly. Blank land means no recorded birth in that field "
           f"and half century, which in this source is common across most of Africa and Asia until 1900.")
    b += fig("fig_periods.png", "Recorded births per million residents of the time, by hexagon and half century, Europe.")
    b += fig("fig_centre.png", "The centre of recorded births per half century, for all four fields and each field.")
    rows = [[pl(p), ", ".join("%s (%s)" % (CNAME.get(c, c), sig2(r)) for c, r, n_, m in v[:3]),
             ", ".join("%s (%s)" % (hex_name(h) or h, sig2(r)) for h, r, n_, c in R["top_hexes"][p][:3])]
            for p, v in R["top_countries"].items()]
    b += "\\subsection{Where the rate was highest}\n\n"
    b += table(["Born", "Countries (rate)", "Hexagons, named by their main town (rate)"], rows,
               "Highest recorded rates per million residents per half century: countries with at least a million residents "
               "and twenty births; hexagons with at least 100,000 residents and ten births.", "lp{6.2cm}p{6.2cm}")
    b += P(f"In the 1500s the highest national rates were in the Low Countries and Italy; the highest hexagons were around "
           f"Florence, Antwerp and Venice. From the 1650s Sweden leads almost every period, joined after 1800 by Denmark, "
           f"Norway and Switzerland, and the hexagon around Stockholm has the highest rate in most periods after 1700. "
           f"Outside Europe, the highest hexagons after 1750 are around Boston, New York, Montevideo and Melbourne.")
    sw = R["seed_editions"]["countries_1850"]
    rows = [[CNAME.get(c["code"], c["code"]), c["n"], "%s (%d)" % (sig2(c["rate"]), c["rank_rate"]),
             "%s (%d)" % (sig2(c["rate_ed3"]), c["rank_rate_ed3"]), "%s (%d)" % (sig2(c["rate_noneuro"]), c["rank_rate_noneuro"]),
             "%.0f%%" % (100 * c["single_seed_share"])] for c in sw[:10]]
    b += table(["Country", "Born", "All (rank)", "3+ editions (rank)", "Non-European edition (rank)", "In one seed edition only"],
               rows, "Recorded births per million residents, born 1850 to 1899, for the ten countries with the highest rates "
               "(at least a million residents and twenty births), on three slices of the record; post hoc, after the "
               "independent review.", "lrrrrr")
    b += P(f"The Swedish lead is largely a product of the source's inclusion rule, and this can be measured. Swedish is one "
           f"of the seven seed editions: {F['swe_sv']} of Swedish-born people born 1850 to 1899 (and {F['swe_sv_1700']} of "
           f"those born 1700 to 1749) are in Swedish Wikipedia and no other edition. Norway and Denmark have no seed edition "
           f"of their own, so their people enter the record only through the other editions. Counting only people in three "
           f"or more editions, Sweden falls from rank {F['swe_rank']} to rank {F['swe_rank3']} among countries, and "
           f"{F['top3_name']} leads ({F['top3_rate']} per million residents); counting only people in a non-European-language "
           f"edition, Sweden ranks {F['swe_rank_ne']}. The same rule lifts Germany, whose edition is the largest single source "
           f"of one-edition people. The Nordic and Swiss rates remain high on every slice, which suggests dense documentation "
           f"in those countries as well as the seed effect, but the order among them depends on which slice is counted.")
    b += P(f"World maps for the 1700s and the first half of the twentieth century show how little the record held outside "
           f"Europe before 1800 and how unevenly it filled in later (Figure~\\ref{{fig:fig_world}}). In 1900 to 1949 the "
           f"eastern United States, the River Plate, south-east Brazil and Japan are shaded, while most of Africa and much of "
           f"South and South-East Asia hold only a few hatched hexagons.")
    b += fig("fig_world.png", "World hexagons for births in 1700 to 1749 and 1900 to 1949.")
    b += "\\subsection{Towns}\n\n"
    rows = [[o[1], o[2], o[3], "%.1f" % o[4], "%s (%s to %s)" % (sig2(o[5]), sig2(o[6]), sig2(o[7]))] for o in OVER[:12]]
    b += table(["Town", "Country", "Born", "Expected", "Ratio (95% interval)"], rows,
               "European towns furthest above their expected births for their size, country and period, 1500 to 1949 pooled, "
               "all four fields (at least ten births; ranked by the lower bound).", "llrrr")
    b += P(f"Pooling all periods, a town's expected births come from a model of its size with country by half-century "
           f"effects, so each town is compared with towns of its size in the same present-day country and period. The towns "
           f"furthest above expectation are then {F['over_names']}: university towns (Oxford, Cambridge, Tübingen, "
           f"Göttingen, Lund), old capitals and court towns, and a few towns whose country today is not their country "
           f"then. Königsberg, now Kaliningrad, is compared with today's Russia, where it stands out; Vyborg and Lviv are "
           f"similar cases. {F['top_name']} recorded about {F['top_oe']} times its expected births. Without the country "
           f"terms, which is what the plan described, the list was led by {F['over0_names']}; that version mainly says that "
           f"Swedish, Swiss and German towns sit in countries with high recorded rates (section 5.2), so it is shown only as a "
           f"comparison. Several of these towns are where scholars' and officials' children were born, which is the likeliest "
           f"mechanism: places where the families of the recorded lived, not places that produced talent.")
    rows = [[b_[1], "{:,}".format(int(b_[8])), b_[3], "%.0f" % b_[4], "%s (%s to %s)" % (sig2(b_[5]), sig2(b_[6]), sig2(b_[7])),
             sig2(b_[9])] for b_ in BIG[:16]]
    b += table(["City", "Population 1850 (k)", "Born", "Expected", "Ratio (95% interval)", "Without country"], rows,
               "The sixteen largest European cities of 1850: recorded births against expected for their size, country and "
               "period, 1500 to 1949; last column, the comparison model without country effects.", "lrrrrr")
    b += P(f"Among the largest cities, allowing for country changes the picture. London recorded about {F['london_oe']} times "
           f"its expected number, Paris {F['paris_oe']}, Vienna {F['vienna_oe']} and Berlin {F['berlin_oe']}; Istanbul "
           f"{F['istanbul_oe']} and Moscow {F['moscow_oe']}. Below expectation: {F['under_names']}. Above: {F['above_names']}. "
           f"Without the country terms London looked like {F['london_oe0']}, Istanbul {F['istanbul_oe0']} and Moscow "
           f"{F['moscow_oe0']}, and Paris, Vienna and Berlin looked far above their size; those figures said more about the "
           f"countries and the source's languages than about the cities.")
    b += fig("fig_towns.png", "Towns far above their expected births, and the largest cities of 1850.")
    rows = [["Capital or university town (E2)", sig2(E2["rr"]), "%s to %s" % (sig2(E2["lo"]), sig2(E2["hi"])), F["e2_v"]],
            ["Capital (separate term)", sig2(E2["separate"]["cap"]["rr"]),
             "%s to %s" % (sig2(E2["separate"]["cap"]["lo"]), sig2(E2["separate"]["cap"]["hi"])), ""],
            ["University town (separate term)", sig2(E2["separate"]["uni"]["rr"]),
             "%s to %s" % (sig2(E2["separate"]["uni"]["lo"]), sig2(E2["separate"]["uni"]["hi"])), ""],
            ["Without the 10 largest towns", F["e2_nobig"], F["e2_nobig_ci"], ""],
            ["Town radii halved", F["e2_half"], F["e2_half_ci"], ""]]
    b += table(["Model", "Rate ratio", "95% interval", "Verdict"], rows,
               "E2: capitals and university towns against other towns of similar size, same country and period.", "lrrr")
    b += P(f"E2 is supported. In {F['e2_cells']} town-periods ({F['e2_towns']} towns, {F['e2_births']} births), towns "
           f"that were a capital or had a university at the middle of the half century recorded about {F['e2']} times the "
           f"births of other towns of the same size in the same country and period ({F['e2_ci']}). Before the town "
           f"coordinates were corrected the figure was 1.6 (1.5 to 1.8). Capitals ({F['e2_cap']}, {F['e2_cap_ci']}) and "
           f"university towns ({F['e2_uni']}, {F['e2_uni_ci']}) each count when entered together, and the result holds "
           f"without the ten largest towns ({F['e2_nobig']}) and with half the town radii ({F['e2_half']}). {F['e2_capt']} towns "
           f"were a capital in at least one period, many of them seats of small German and Italian states; {F['e2_unit']} were "
           f"university towns. The capital coding misses some court capitals: Weimar and Zweibrücken are never coded as "
           f"capitals, Kassel only in one period and Hanover not in the 1700s, because Wikidata lacks dated capital "
           f"statements for those states. Those towns therefore sit in the comparison group, which biases E2 towards one. "
           f"Universities drew scholars and their families, which is well documented for early modern Europe (de la Croix et "
           f"al. 2024). Wikidata records foundations better than closures, so a university that closed still counts, which "
           f"would also weaken the contrast.")
    b += fig("fig_e2.png", "E2 and its checks.")
    b += "\\subsection{Fields}\n\n"
    b += P(f"Each field has its own map and timeline (Figure~\\ref{{fig:fig_fields}}). Writers are the largest field. "
           f"Scientists concentrate in the German lands, Scandinavia and Britain; composers in Italy, Central Europe and "
           f"the Low Countries; inventors are few ({F['inv']} in all) and concentrated in Britain, France, Germany and, after "
           f"1800, the United States. Specialisation, measured by the share of a place's records in a field against the "
           f"overall share, puts Tübingen, Göttingen, Heidelberg and Jena at the top for science, Brescia, Naples, Salzburg "
           f"and Bologna for composers, and Rio de Janeiro among composers outside Europe. At country level, writers are "
           f"over-represented in Latin America and the Middle East, composers in the Caribbean, and inventors in the United "
           f"States. These shares partly reflect how each language edition labels people: in some editions a person who "
           f"wrote and composed is called a writer, in others a composer.")
    b += fig("fig_fields.png", "The four fields, births 1850 to 1899, on one rate scale, with each field's rate in Europe "
             "and elsewhere by half century.")
    rows = [[pl(p), E4["periods"][p]["n_composer"], E4["periods"][p]["n_science"],
             "%.3f" % E4["periods"][p]["gini_composer_matched"], "%.3f" % E4["periods"][p]["gini_science_matched"],
             "%.4f (%.4f to %.4f)" % (E4["periods"][p]["D"], E4["periods"][p]["lo"], E4["periods"][p]["hi"])] for p in PER]
    b += table(["Born", "Composers", "Scientists", "Gini, composers", "Gini, scientists", "Difference (95% interval)"], rows,
               "E4: concentration of births per head across hexagons, with the larger field thinned to the smaller.")
    b += P(f"E4 is not supported. After thinning, composers were more concentrated than scientists in all {F['e4_pos']} "
           f"periods, but the differences are small (at most {F['e4_maxD']} on a scale where both fields sit between 0.8 and "
           f"0.96), and the interval excludes zero in only {F['e4_k']} of {F['e4_m']}. Both fields became much less "
           f"concentrated after 1800 as the record spread across Europe and beyond. Nine positive differences out of nine is "
           f"suggestive, but the periods are not independent and the plan's rule asked for every period.")
    b += fig("fig_e4.png", "E4: concentration of composers and scientists across hexagons, and the difference.")
    b += "\\subsection{Who is counted}\n\n"
    rows = []
    for k, lab in (("all", "All (edition one's cohort)"), ("ed3", "In 3+ language editions (E3)"), ("ed5", "In 5+ editions"),
                   ("ed10", "In 10+ editions"), ("noneuro", "In a non-European-language edition")):
        s = E3["subsets"][k]
        rows.append([lab, "{:,}".format(s["n"]), "%s (%s to %s)" % (sig2(s["rr"]), sig2(s["lo"]), sig2(s["hi"])),
                     "%s (%s to %s)" % (sig2(s["relative"]), sig2(s["rel_lo"]), sig2(s["rel_hi"]))])
    b += table(["Slice of the record", "People", "Europe / elsewhere", "Relative to all"], rows,
               "E3: Europe's ratio to elsewhere for births 1850 to 1899 on slices of the record defined by Wikipedia language "
               "editions. Intervals resample territories.", "lrrr")
    b += P(f"E3 is not supported, and the way it fails needs careful reading. If Europe's lead came from a long tail of "
           f"minor figures documented in only one edition, it should shrink when only people in three or more editions are "
           f"counted. It does not: the ratio is {F['e3_rr3']} times among {F['e3_n3']} such people, the same as among "
           f"everyone ({F['e3']} relative, {F['e3_ci']}), and slightly higher at five or ten editions. But this holds only "
           f"inside a record already chosen from seven Western European editions, and the editions themselves are mostly "
           f"European languages: an article in English, French, German and Spanish counts as four. Language editions cover "
           f"different people and places (Hecht and Gergle 2010). The more relevant measure of the record's bias is the "
           f"non-European-language slice. Counting only people who appear in at least one edition in, for example, Arabic, "
           f"Chinese, Hindi, Japanese, Persian or Turkish cuts the ratio to about {F['e3_ne']} times ({F['e3_ne_rel']} "
           f"relative, {F['e3_ne_ci']}). Across all periods the same slice gives a lower ratio in every half century, falling "
           f"to about {sig2(E3['by_period']['noneuro']['1900']['rr'])} for births in 1900 to 1949. Even this slice is drawn from "
           f"the seven-edition record, so it understates how much a record built from other languages would change.")
    b += fig("fig_e3.png", "E3: Europe's ratio on slices of the record, born 1850 to 1899, and by period.")
    b += P(f"Women are {F['wom_all']} of the recorded people in these four fields. Their share rises from {F['wom_1500']} "
           f"of those born 1500 to 1549 to {F['wom_1900']} of those born 1900 to 1949, and it differs sharply by field: "
           f"{F['wom_wri']} of writers, {F['wom_com']} of composers, {F['wom_sci']} of scientists and {F['wom_inv']} of "
           f"inventors. Among writers it rose from the 1700s; among scientists and composers only after 1800. These shares "
           f"describe the record, which is known to under-cover women (Wagner et al. 2016), as well as the history.")
    b += "\\subsection{Movement}\n\n"
    b += P(f"Of {F['mv_n']} people with both a birth point and a death point, {F['mv_50']} died more than 50 km from where "
           f"they were born, and {F['mv_ctry']} in another present-day country; the median distance is {F['mv_med']} km. "
           f"Scientists moved furthest (median {F['mv_sci']} km), writers and composers less (about {F['mv_wri']} km). The "
           f"commonest places of death are Paris, London, Berlin and Vienna in every field, with New York for inventors. "
           f"A birthplace map is therefore not a map of where work was done: it shows where the families of the recorded "
           f"lived, and the capitals that drew them in appear much larger on a map of deaths.")
    b += fig("fig_people.png", "Women's share of recorded people by field and half century, and the share who died in another "
             "present-day country.")
    b += "\\section{Discussion}\n\n"
    b += P(f"Three findings stand up to the checks in this study. First, Europe's per-head lead in this record is very "
           f"large and narrowed sharply after 1700, from about {F['rr17']} times to about {F['rr19']}. Second, within Europe, "
           f"capitals and university towns recorded more births than towns of their size in the same country, and a few "
           f"university and court towns recorded several times their expected share. Third, the European lead is sensitive "
           f"to whose languages are counted, but not to how widely a person is documented within the seven seed editions.")
    b += P(f"None of this measures talent, and the study is built to resist that reading. The source is a record of who "
           f"later writers chose to write about, in which languages, and how those articles were classified. A town such "
           f"as Weimar or Uppsala recorded many births because the people who lived there, professors, officials and court "
           f"musicians, had children who entered the same professions and the same records; this is a geography of "
           f"families and institutions, and of historians' attention, more than of anything else. The movement figures make "
           f"the same point from the other end: most of the recorded died far from their birthplace, mostly in a few "
           f"capitals.")
    b += P(f"The narrowing of Europe's lead after 1700 has several parts. The record outside Europe begins to fill only in "
           f"the eighteenth century, first in the Americas and later in East Asia, and the population denominators outside "
           f"Europe before 1800 are modelled from sparse evidence. The early ratios of about 150 times are therefore the least "
           f"reliable numbers in the study; the direction of their error is unknown. The comparison E1 makes, between the "
           f"1700s and 1900 to 1949, sits on firmer ground, and its interval is wide enough to absorb a large error in either "
           f"period without changing the verdict.")
    b += P(f"These patterns sit comfortably with earlier work on similar sources. Schich et al. (2014) traced births and "
           f"deaths of notable people and found deaths drawn into a few cultural centres, which is what the movement "
           f"figures here show for four fields. Serafinelli and Tabellini (2022) found that creative people in European "
           f"cities clustered in places and periods with more political and economic freedom and drew immigrants; this "
           f"study does not test causes, but the high rates of small capitals and university towns are consistent with "
           f"institutions that attracted educated families. What this study adds is the denominator of the time at a fine "
           f"scale, a direct test of how the record's languages change the European lead, and a check of every cell.")
    b += P(f"Several things would change these conclusions. A source built from a different set of languages, for example "
           f"national biographical dictionaries from Asia, Africa and Latin America, would almost certainly raise the rates "
           f"outside Europe and shrink the ratios further, as the non-European-language slice already does. Better "
           f"population estimates for 1500 to 1800 outside Europe could move the early ratios by a large factor in either "
           f"direction. A wider definition of the fields, adding poets, novelists, engineers and physicians, would add many "
           f"people; whether it would change the geography is an open question that the data and code here make easy to "
           f"answer.")
    b += P(f"Compared with edition one, the most important correction is to the precision of the headline. A ratio of "
           f"{F['h1']} with an interval of {F['h1_ci']} invites a reader to treat the number as a measurement. Allowing for "
           f"the clustering of people in countries widens the interval to {F['h1_cl_ci']}, and the E3 slices show that the "
           f"number depends on which languages are allowed to count. 'About {F['h1_s']} times, within a factor of three' is "
           f"what the data support.")
    b += "\\section{Limits}\n\n"
    b += P(f"The source was built from seven Wikipedia editions (English, French, German, Italian, Spanish, Portuguese and "
           f"Swedish) and Wikidata. It measures who is written about in those languages, which inflates Europe, the Spanish- "
           f"and Portuguese-speaking Americas, Sweden, Germany and men; E3 and the seed-edition table measure parts of this. "
           f"Borders are today's, which mixes historical states and colonial territories into present-day units; the "
           f"direction is mixed. Europe is Natural Earth's continent, with all of Russia and without Turkey, so Istanbul is "
           f"in the European town set but in 'elsewhere' for the country ratios. Birthplace is not where people worked; the "
           f"movement section shows how far apart the two usually are. All populations before 1900 are modelled estimates, "
           f"with large errors outside Europe before 1800 and in Buringh's imputed town values; the direction is unknown. "
           f"Occupation labels are coded from text in many languages, and the four exact labels leave out neighbouring "
           f"occupations; the direction is unknown. About a fifth of candidates have no birth point and are dropped, which "
           f"probably falls hardest on places with thin Wikidata coverage.")
    b += P(f"Town assignment by radius is approximate: suburbs and nearby villages within a town's radius count for the town, "
           f"and two towns with overlapping radii split births by distance. The E2 result holds with half the radii. "
           f"Buringh's coordinates contained errors (section 8); of {F['coord_total']} towns, {F['coord_unverified']} have no "
           f"same-name place of 5,000 people today to check against and keep their coordinate. Town comparisons use "
           f"present-day countries. Capitals and universities come from Wikidata, whose coverage of small historical states "
           f"and of university closures is uneven. Hexagons are large; they show regional patterns, not local ones, and a "
           f"hexagon's rate can be distorted where its population and its births fall on different sides of a coast. The "
           f"random check found {F['chk_k']} clear errors in 150 records ({F['chk_p']}; 95% interval {F['chk_ci']}): four "
           f"birth years that differ from Wikidata by three to thirteen years, none of which moves the person to another half "
           f"century, and one person recorded as a composer whom Wikidata lists only as an architect; one entry could not be "
           f"checked. An independent review's random check of 100 found {F['rev_k']} ({F['rev_p']}; {F['rev_ci']}), one of them "
           f"a birth sent to a mislocated town. Edition one's check found 0 of 150, but it checked transcription and matching "
           f"only, not the source against Wikidata. These checks are AI-assisted readings, to be reviewed by the author before "
           f"release.")
    b += "\\section{Changes after the plan}\n\n"
    b += P(f"These changes were made after results had been seen, and are listed as deviations. D1: births are snapped to "
           f"the centre of the 0.25-degree population cell before their hexagon is found, so that births and residents share "
           f"one cell-to-hexagon map; without this, coastal cities on a hexagon edge had their births in one hexagon and their "
           f"residents in another. D2: {F['areapts']} birth points that are the centre of a country, region or empire rather "
           f"than a birthplace (a point with no town shared by ten or more people, or exactly the Wikidata point of a country or "
           f"state) keep their country but get no hexagon or town; they had produced hexagon rates in the tens of thousands in "
           f"empty parts of Russia and Canada. D3: hexagon top lists also need 100,000 residents and ten births. D1 and D2 "
           f"were made after a first E4 result had been seen and changed it slightly (composers clearly more concentrated in "
           f"two periods rather than one); E1, E2 and E3 do not use hexagons. D5: towns outside Europe, used for names and "
           f"counts only, have a radius of 5 to 15 km by today's population instead of a flat 5 km; this moved "
           f"{R['flow'].get('geonames_radius_births_changed', 0):,} births between towns.")
    b += P(f"After the independent review (post hoc): D4: every Buringh town was matched by name to GeoNames places in the "
           f"same country. {F['coord_fixed']} coordinates that were garbled, written in degrees and minutes, or misplaced were "
           f"repaired to the unambiguous same-name place, and {F['coord_dropped']} towns whose true position was not certain, "
           f"or whose repaired point fell on another town, were dropped (qa/buringh_coordinate_review.csv); Buda and Pest, "
           f"listed apart before 1900, were merged into Budapest. This moved E2 from 1.6 to {F['e2']}. The town expectations "
           f"now include country by half-century effects, as E2 does, with the planned version kept as a comparison. The "
           f"seed-edition table in section 5.2 is new. Everything else follows the plan.")
    return b


def n_audit():
    import json
    a = json.load(open(os.path.join(ROOT, "data", "audit.json")))
    return "{:,}".format(a["country_cells"] + a["town_cells"])


REFS = [
    "Buringh, E. (2021). The population of European cities from 700 to 2000. Research Data Journal for the Humanities and Social Sciences, 6(1), 1--18. https://doi.org/10.1163/24523666-06010003",
    "Cameron, A. C., Gelbach, J. B. and Miller, D. L. (2008). Bootstrap-based improvements for inference with clustered errors. Review of Economics and Statistics, 90(3), 414--427. https://doi.org/10.1162/rest.90.3.414",
    "de la Croix, D., Docquier, F., Fabre, A. and Stelter, R. (2024). The academic market and the rise of universities in medieval and early modern Europe (1000--1800). Journal of the European Economic Association, 22(4), 1541--1589. https://doi.org/10.1093/jeea/jvad061",
    "Efron, B. and Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman and Hall. https://doi.org/10.1007/978-1-4899-4541-9",
    "Hecht, B. and Gergle, D. (2010). The tower of Babel meets web 2.0: user-generated content and its applications in a multilingual context. Proceedings of CHI 2010, 291--300. https://doi.org/10.1145/1753326.1753370",
    "Hotham, T. (2026). The Geography of Genius (first edition). Zenodo. https://doi.org/10.5281/zenodo.25134681",
    "Klein Goldewijk, K. (2024). History Database of the Global Environment 3.3 (HYDE 3.3). Utrecht University (Yoda). https://doi.org/10.24416/UU01-94FNH0",
    "Klein Goldewijk, K., Beusen, A., Doelman, J. and Stehfest, E. (2017). Anthropogenic land use estimates for the Holocene: HYDE 3.2. Earth System Science Data, 9, 927--953. https://doi.org/10.5194/essd-9-927-2017",
    "Laouenan, M., Bhargava, P., Eyméoud, J.-B., Gergaud, O., Plique, G. and Wasmer, E. (2022). A cross-verified database of notable people, 3500BC--2018AD. Scientific Data, 9, 290. https://doi.org/10.1038/s41597-022-01369-4",
    "Reba, M., Reitsma, F. and Seto, K. C. (2016). Spatializing 6,000 years of global urbanization from 3700 BC to AD 2000. Scientific Data, 3, 160034. https://doi.org/10.1038/sdata.2016.34",
    "Schich, M., Song, C., Ahn, Y.-Y., Mirsky, A., Martino, M., Barabási, A.-L. and Helbing, D. (2014). A network framework of cultural history. Science, 345, 558--562. https://doi.org/10.1126/science.1240064",
    "Serafinelli, M. and Tabellini, G. (2022). Creativity over time and space. Journal of Economic Growth, 27, 1--43. https://doi.org/10.1007/s10887-021-09199-6",
    "Wagner, C., Graells-Garrido, E., Garcia, D. and Menczer, F. (2016). Women through the glass ceiling: gender asymmetries in Wikipedia. EPJ Data Science, 5, 5. https://doi.org/10.1140/epjds/s13688-016-0066-4",
    "Yu, A. Z., Ronen, S., Hu, K., Lu, T. and Hidalgo, C. A. (2016). Pantheon 1.0, a manually verified dataset of globally famous biographies. Scientific Data, 3, 150075. https://doi.org/10.1038/sdata.2015.75",
]


def main():
    os.makedirs(FIG, exist_ok=True)
    for f in sorted(os.listdir(os.path.join(ROOT, "blog"))):
        if f.endswith(".png"):
            shutil.copyfile(os.path.join(ROOT, "blog", f), os.path.join(FIG, f))
    abstract = (f"Where were the scientists, writers, composers and inventors recorded in a large database of notable people "
                f"born, per head of the population of their own time? This second edition follows {F['people']} people born "
                f"from 1500 to 1949, by half century, in present-day countries, 100 km hexagons and European towns, against "
                f"modelled populations of the time. The database was built from seven Wikipedia editions (English, French, "
                f"German, Italian, Spanish, Portuguese and Swedish) and Wikidata, so it measures who is written about in those "
                f"languages. The first edition's two planned tests reproduce exactly (Europe against elsewhere for births 1850 to "
                f"1899: about {F['h1_s']} times, {F['h1_cl_ci']} when countries are resampled; composers no more European than "
                f"writers). Four extension tests were pre-specified in a second written plan after those results were known. "
                f"Europe's recorded lead fell from about {F['rr17']} times for births in the 1700s to about {F['rr19']} times for "
                f"births in 1900 to 1949 (ratio {F['e1']}, {F['e1_ci']}; supported; {EARLY}). Capitals and university towns "
                f"recorded about {F['e2']} times the births of towns of the same size in the same country and period "
                f"({F['e2_ci']}; supported). Counting only people in three or more Wikipedia language editions did not shrink "
                f"Europe's lead ({F['e3']}, {F['e3_ci']}; not supported), but counting only people found in a non-European-"
                f"language edition cut it to about {F['e3_ne']} times. Composers were not clearly more concentrated than "
                f"scientists (not supported). The record measures who is written about, not ability. {ERRLINE}")
    doc = r"""\documentclass[11pt,a4paper]{article}
\usepackage{fontspec}
\setmainfont{Source Serif 4}[Path=/root/.fonts/,UprightFont=SourceSerif4-Regular.ttf,BoldFont=SourceSerif4-Semibold.ttf,ItalicFont=SourceSerif4-It.ttf,BoldItalicFont=SourceSerif4-SemiboldIt.ttf]
\setmonofont{IBM Plex Mono}[Path=/root/.fonts/,UprightFont=IBMPlexMono-Regular.ttf]
\usepackage[margin=2.4cm]{geometry}
\usepackage{graphicx,booktabs,float,microtype,xurl,ragged2e}
\usepackage[hidelinks]{hyperref}
\hypersetup{pdftitle={The Geography of Genius (second edition)},pdfauthor={Dr Tristan Hotham}}
\setlength{\parskip}{4pt}
\setlength{\emergencystretch}{2em}
\renewcommand{\floatpagefraction}{0.8}
\title{\textbf{The Geography of Genius}\\[4pt]\large Where recorded scientists, writers, composers and inventors were born, 1500 to 1949, against the population of their time. Second edition}
\author{Dr Tristan Hotham\\Independent researcher}
\date{""" + YEAR + r"""}
\begin{document}
\maketitle
\begin{abstract}
""" + tex(abstract) + r"""
\end{abstract}
\noindent Paper, data and code: \url{""" + DOI_URL + r"""}\quad Interactive map: \url{""" + PAGE_URL + r"""}

""" + body() + r"""
\section*{Data, code and licences}
""" + P(f"Data and code: DOIURL and REPOURL. The derived data files embed rows derived from the cross-verified "
        f"database of notable people (Laouenan et al. 2022) and are shared under CC BY-NC-SA 4.0 with that attribution; "
        f"population tables derived from HYDE 3.3 and Gapminder via Our World in Data are CC BY 4.0; Buringh's town "
        f"populations and Wikidata are CC0; GeoNames is CC BY 4.0; Natural Earth is public domain. Based on free material from "
        f"GAPMINDER.ORG, CC-BY LICENSE. Code is MIT. This text "
        f"is CC BY 4.0, and the figures that show the database's rows are CC BY-NC-SA 4.0.").replace("DOIURL", "\\url{" + DOI_URL + "}").replace("REPOURL", "\\url{" + REPO_URL + "}") + r"""
\section*{Use of AI}
""" + P(AI_STATEMENT) + r"""
\section*{References}
\begin{RaggedRight}
""" + "\n".join("\\noindent\\hangindent=1.5em " + tex(r) + "\\par\\smallskip" for r in REFS) + r"""
\end{RaggedRight}
\end{document}
"""
    doc = re.sub(r"https?://\S+?(?=[\s}]|$)", lambda m: m.group(0), doc)
    # URLs inside references: wrap with \url
    doc = re.sub(r"(https://doi\.org/\S+?)(?=\\par)", lambda m: "\\url{" + m.group(1).replace("\\_", "_") + "}", doc)
    os.makedirs(PAP, exist_ok=True)
    tp = os.path.join(PAP, NAME + ".tex")
    open(tp, "w").write(doc)
    for _ in range(2):
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", NAME + ".tex"], cwd=PAP,
                           capture_output=True, text=True)
    log = open(os.path.join(PAP, NAME + ".log"), errors="replace").read()
    over = len(re.findall(r"Overfull \\hbox", log))
    for m in re.finditer(r"Overfull \\hbox.*?\n.*?\n", log):
        print(m.group(0)[:200])
    for ext in (".aux", ".log", ".out"):
        if os.path.exists(os.path.join(PAP, NAME + ext)):
            os.remove(os.path.join(PAP, NAME + ext))
    assert r.returncode == 0, r.stdout[-3000:]
    os.makedirs(os.path.join(REL, "zenodo"), exist_ok=True)
    shutil.copyfile(os.path.join(PAP, NAME + ".pdf"), os.path.join(REL, "zenodo", NAME + ".pdf"))
    words = len(re.sub(r"\\[a-zA-Z]+|[{}]", " ", body()).split())
    print("paper words", words, "overfull", over)


if __name__ == "__main__":
    main()
