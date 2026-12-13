# Abstract | The Geography of Genius

11.120 times as many births appear per resident in the European part of a biographical database as in the other included territories. The 95% interval is 10.741 to 11.513. Differences in documentation could enlarge the contrast. Missing places, field labels and the choice of boundary could move it in either direction. In a random check of the extraction, 0 of 150 records differed from a second reading of the source (95% interval 0.000% to 2.497%).

The comparison covers people born from 1850 to 1899 whose main occupation identifies them as writers, scientists, composers or inventors. It locates 18,286 records within 166 territories and relates them to the mean estimated population of each territory during those years. Europe accounts for 14,168 records and the remaining territories account for 4,118. Their respective rates are 43.034 and 3.870 per million mean residents. The analysis uses present geographical units throughout.

A second question concerns the shape of that difference. Was the geographical contrast greater among composers than among writers? The ratio of the two contrasts is 1.014, with a 95% interval from 0.923 to 1.114. The direction meets the written rule for partial support. The evidence gives little reason to distinguish the two fields on this measure. A large imbalance in the source can coexist with very similar patterns across occupations.

The distinction between a count and a rate matters even within Europe. Germany supplies 3,288 records. Iceland supplies 14. Iceland has the higher rate, with considerable uncertainty because a single additional biography would carry substantial weight. Neither quantity measures the distribution of human ability. Each describes a set of recorded lives, selected through the preservation of biographical information and the decisions of those who assembled the underlying sources.

The study combines the cross-verified dataset of Laouenan and colleagues with the historical population series distributed by Our World in Data and a common set of Natural Earth boundaries. The accompanying tables separate counts from population estimates. Readers can therefore inspect the number of observations behind each point on the map, including the less conspicuous places where the database has few entries.

# Question | What survives in the record

Suppose a reader wants to know where the composers of the nineteenth century came from. One answer would be a list of the birthplaces of people whose music is still performed. Another would draw on conservatoire registers, the catalogues of publishers or employment records from theatres and religious institutions. Each would produce a different map. A musician might appear in several of those sources and have no biography in a general work of reference. The choice of source determines whose work can become visible.

This paper begins with a narrower question that can be answered with a common source across several occupations. When a biography survives in the selected database and has a usable birthplace, where does that birthplace fall? How many entries appear for a given population? Keeping the question narrow matters because the distance between a birth and an entry in the database can encompass a long sequence of decisions. Families, schools, employers, publishers, archivists, encyclopaedia editors and later compilers may all affect the chance of a life being recorded.

The title uses a familiar word for a loose collection of people whose achievements have attracted attention. There is no test of genius in the data. There is no common scale of achievement on which to position a composer and a chemist. A biography receives the same weight whether its subject became famous across many countries or has a much smaller readership. The outcome is the presence of a record with a particular occupational label and an identifiable point of birth.

Birthplace also differs from the setting in which someone worked. Someone born in a small settlement might move to a capital as a child, receive training abroad and spend most of a career in another country. The method counts the birth once and does not trace that journey. It cannot distribute credit between the institutions or communities that influenced the work. A concentration of birthplaces offers no direct evidence about where the work itself took place.

Four fields provide a way to ask whether a broad geographical imbalance is similar across different kinds of activity. Writing and composition form the planned pair for the second comparison. Their products often circulate through different means, and the ways in which people encounter them need not coincide. The present data contain no direct measure of circulation. Any explanation based on translation, performance or publishing would need evidence beyond the occupational labels used here.

# Data | Selecting a half century

A single cohort keeps the calendar consistent. Everyone in scope was born in the second half of the nineteenth century, from 1850 through 1899 inclusive. A composer born towards the end of the window could have worked well into the following century. Dates in the study describe births. No assumption is made that the works, discoveries or inventions associated with these people also fall inside the same period.

The biography source is the cross-verified dataset deposited by Laouenan and colleagues at Sciences Po. The accompanying Scientific Data article describes a compilation based on Wikidata and several language editions of Wikipedia. The authors distinguish this release from larger intermediate collections. I use the distributed cross-verified file. Cross-verification describes the construction of that resource. It supplies no assurance that each birthplace, date or occupational description is correct.

The source supplies fields for a person identifier, a birth year, a principal occupation and the longitude and latitude of birth. These fields allow a reproducible definition of membership without relying on the spelling of names. Names may have several transliterations, and the same name can refer to different individuals. A Wikidata identifier also has limitations. Two identifiers may occasionally describe one individual, and several lives can be conflated in one record. The analysis checks repeated identifiers. It cannot establish that every identifier resolves to a unique historical person.

An occupation enters through the detailed main occupation field. A writer, composer or inventor must carry that exact lower case label. The science group pools scientist, biologist, chemist, mathematician, physicist, astronomer, geologist, statistician and computer_scientist. The final label reproduces the spelling of the field value. A person whose only relevant description is in a secondary occupation falls outside the definition. Broadening that rule in one country alone would alter the meaning of every subsequent comparison.

The resulting groups have practical boundaries that a reader should keep in mind. A novelist described only as a novelist need not appear among writers. A physician with a research career need not be counted among scientists. A musician who wrote music may have a principal label other than composer. Even closely related labels in another language can drop out. These conventions can lower counts in a place where an alternative term is common. Their net effect on a comparison depends on how often that happens on each side.

# Data | Where a point belongs

A point on a map seems precise. A historical birthplace often is not. Coordinates might refer to the centre of a town, an administrative district or a settlement whose name has changed. The source offers a way of locating records on one common map. The precision of a stored pair of numbers does not establish that the position of the birth is known to the same precision.

The geographical layer is the Natural Earth small scale country map at 1 to 110 million. The calculation uses the supplied shapes at their original resolution. A valid longitude and latitude must fall strictly inside exactly one polygonal territory. A point on a shared boundary cannot qualify by touching both territories. A point in the sea is not moved to the nearest land. Where the map omits a small island or cuts across a bay, this decision can discard a genuine and accurately described birthplace.

The choice avoids a different difficulty. Assigning the nearest territory would require a rule about the permissible distance, and a short distance across water may still place a point on the wrong side of an international boundary. Discarding a point leaves an observable gap in the accounting. Assigning it to the wrong place can leave a complete looking table with an error in both territories. The present rule accepts the former risk. It is particularly consequential for coastal settlements.

Each included shape is linked to population through a three letter code. The plan specifies translations for South Sudan, Palestine and Western Sahara. A translation alone cannot establish eligibility. The matching population series must also supply one positive value for every year in the cohort. A complete panel enters even when no selected person is assigned to the territory. In this way the population of a place with no records still contributes to its regional denominator.

The classification of Europe follows the continent field in the boundary source. Russia enters in full. A line through a transcontinental state would create a mismatch unless the historical population were also divided along the same line. This study makes no such division. The large group described as elsewhere joins very different territories. Its rate answers a question about the pooled population. It cannot stand for the experience of each of its constituent places.

# Method | Choosing the denominator

The population series is the long run series distributed by Our World in Data. Its metadata assigns the years used here to Gapminder Population v7. The series uses current geographical borders to make comparisons over time. Those borders offer a useful common language for an exercise of this kind. They should not be read as a claim that the same states, institutions or jurisdictions existed throughout the period.

For each eligible territory I add its annual populations across the half century. Dividing this sum by the number of years gives the mean population. Dividing the count of retained births by that mean and multiplying by a million gives the reported rate. Equivalently, each count is multiplied by fifty million and divided by the sum of the annual estimates. The unit is recorded births over the entire period per million mean residents. An annual rate would answer a different question and would be smaller by the length of the window.

This choice has consequences for the interpretation of an individual life. A resident alive for several years contributes to the estimate in each of those years. A person counted in the numerator enters once. The denominator includes older residents and people who migrated into the territory. It excludes periods of residence elsewhere. It is therefore unsuitable for estimating the probability that a newborn will later acquire a biography. That calculation would require a consistent count of all live births at the same places and times.

Places with high fertility can produce more births for a given resident population. Even with identical chances of entering a biographical source for each birth, they might have a higher rate on this measure. A large inflow of adults could increase the denominator without contributing local births in the same proportion. Opposing demographic forces could operate within the same territory. The population adjustment addresses size while leaving those differences unresolved.

For the main comparison the annual sums are pooled within each geographical group before the rate is calculated. A territory with a large population contributes more to the regional denominator than a small territory. Giving each territory equal weight would allow a small place with a handful of records to influence the answer as much as a large one. The pooled measure is appropriate for the question about residents. It cannot answer a question about the typical country, which would require a different weighting rule.

# Method | Two tests and their limits

The tests were pre-specified in a written plan for the cross-verified dataset. A preliminary investigation of another biographical source had already shown geographical variation. The questions therefore have an exploratory background. The present design uses a separate input, a different cohort and an explicit spatial rule. Some underlying encyclopaedia material may be shared across sources. It would be misleading to describe their evidence as independent replications.

The first hypothesis, H1, is that the rate for the four fields together is higher in Europe. Its statistic divides the pooled European rate by the pooled rate elsewhere. Equality gives a ratio of one. A ratio above one indicates that the source contains more qualifying biographies per resident in Europe. This direction was specified before computing the two group totals from the cross-verified file.

The second hypothesis, H2, asks whether that ratio is larger for composers than for writers. The European composer rate is divided by the composer rate elsewhere. The corresponding calculation is made for writers. Dividing the first contrast by the second gives a ratio of ratios. The same pair of populations enters both contrasts and cancels in the final division. The second test therefore compares relative counts across the two fields and is insensitive to a common change in the population estimates if the included places stay fixed.

For each ratio the standard error on the logarithmic scale is the square root of the sum of the reciprocal counts entering the contrast. A two sided normal test compares the log ratio with zero. Exponentiating the limits gives a 95% interval. The first comparison uses the two pooled counts and the second uses four field counts. Individual rates use central exact Poisson limits for the count, rescaled by the same population factor. No adjustment for multiple testing is applied.

The decision rule awards support when the lower interval limit exceeds one. A point estimate above one with a lower limit at or below one receives partial support. A point estimate at or below one receives no support. This middle category records direction even when the data offer very little evidence of a distinction. It is especially important to read the interval alongside that label. Neither the decision rule nor the statistical model captures uncertainty arising from the selection of biographies.

# Results | Accounting for the gaps

Of 22,977 records in the selected birth years and main occupations, 18,286 satisfy the full set of conditions. The distinction matters because the excluded records need not resemble the retained ones. People with extensively documented lives may be easier to locate. A place with a strong local tradition of writing biographies could have many recorded people and unusually complete information about their births.

The largest loss occurs when a location is absent or unusable. This affects 3,682 records. Another 897 points cannot be assigned to exactly one polygon. A further 112 records have locations that do not link to a complete eligible population panel. No candidate lacks an identifier and no repeated identifier needs removal after the other conditions are applied. The exclusion categories are reported in a fixed order so a record with several problems cannot be counted twice.

That accounting has a subtle implication. The figure for an incomplete panel includes only people who first have a usable, uniquely placed point. It tells us how many additional records fall out at that stage. It does not measure how many biographies in the source might relate to places with incomplete population histories. Some such records could already have been lost because their coordinates are absent.

The retained file has 8,427 writers, 5,943 scientists, 3,385 composers and 531 inventors. Those counts depend on how frequently each exact principal label appears. The difference between writers and inventors, for example, could partly reflect whether an inventor was described primarily as an engineer or an entrepreneur. A comparison of the numbers alone would give little guidance about the historical frequency of invention.

Across the included territories the combined rate is 13.124 per million mean residents, with a 95% interval of 12.934 to 13.315. A complete explanation of that rate would require knowing how many eligible people never appeared in the database at all. The record accounting begins after inclusion in the source. It cannot supply that missing population of lives.

For this reason a zero has a precise but modest meaning. The territory has the required population series and the procedure finds no qualifying record within it. A territory absent from the table has a different status. It does not meet the geographical or population requirements. Combining these two cases would make places without comparable denominators look as though their observed rate were zero.

# Results | The European contrast

The first test pools 14,168 births on the European side and 4,118 on the other side. The corresponding sums of annual populations are 16,461,263,521 and 53,206,430,132 resident years. Europe supplies the larger number of biographies despite having the smaller sum of annual populations. The size adjustment therefore increases the contrast visible in the raw counts.

Europe has 43.034 recorded births per million mean residents, with a 95% interval of 42.329 to 43.749. Elsewhere the rate is 3.870, with an interval of 3.753 to 3.990. The ratio is 11.120, with an interval of 10.741 to 11.513 and a two sided p value below 0.000001. H1 is supported under the written rule. The database contains a large geographical imbalance even after allowing for the number of residents.

That conclusion concerns the selected database. A greater chance of documentation in Europe could inflate the contrast. More complete birthplace coordinates outside Europe would reduce it if they brought in additional qualifying records there and nothing else changed. Additional records inside Europe would work in the opposite direction. The uncertainty attached to the ratio does not bound these possible changes.

The pooled difference also conceals considerable variation. The United States has 2,004 entries and a rate of 43.681, with a 95% interval of 41.789 to 45.636. Its rate is close to that of the European group as a whole. Lumping the United States together with places where the source has few entries produces a useful denominator for the planned question but obscures that particular similarity.

India has 187 entries and a rate of 0.730, with an interval of 0.629 to 0.842. China has 61 entries and a rate of 0.162, with an interval of 0.124 to 0.208. Those low recorded rates demand particular care. The scope of the source languages, the use of exact occupation labels and the ability to attach coordinates can all influence who appears in the numerator. Large estimated populations also carry substantial weight in the pooled comparison.

These territory examples are descriptive readings of the full table selected after inspection. They are post hoc illustrations. No separate test of a pair of countries is offered. Reading them alongside the pooled result helps distinguish a regional average from a general claim that all places on one side exceed all places on the other.

# Results | Composers and writers

The second test starts from 2,590 European composers and 795 elsewhere. For writers the corresponding counts are 6,427 and 2,000. The totals for the two fields differ considerably. The question is whether the relative geographical concentration differs once that difference in scale is allowed for.

For composers the European rate is 7.867 per million mean residents, with a 95% interval from 7.567 to 8.176. Elsewhere the rate is 0.747, with an interval from 0.696 to 0.801. For writers the rates are 19.522 in Europe and 1.879 elsewhere. Their intervals are 19.047 to 20.005 and 1.798 to 1.963 respectively. The larger number of recorded writers appears on both sides of the geographical division.

The ratio of the composer contrast to the writer contrast is 1.014. Its 95% interval runs from 0.923 to 1.114 and the two sided p value is 0.774948. H2 is partly supported under the written rule because the point estimate falls just above one. There is little evidence here that the contrast is greater for composers. The range includes both a smaller and a larger relative concentration, as well as equality.

A reader could reasonably ask whether this means the fields have identical geographies. That would require a different argument. Two fields can have almost the same split between these two large regions and differ in the distribution of records within each. No equivalence margin was fixed and no formal equivalence test was conducted. A similar aggregate split leaves open substantial geographical differences at a finer scale.

The science group contains 4,817 European entries and 1,126 elsewhere. The corresponding rates are 14.631 and 1.058, with intervals of 14.221 to 15.050 and 0.997 to 1.122. Inventors contribute 334 and 197 entries, equivalent to 1.015 and 0.185 per million, with intervals of 0.909 to 1.129 and 0.160 to 0.213. The smaller inventor counts leave greater relative uncertainty.

The last two comparisons provide context for the pooled result. A claim that one of these fields has a uniquely large contrast would require comparisons beyond the planned pair. No such claim follows from displaying their rates together. The accompanying map allows readers to change the field while retaining the same definition of geography and the same population denominator.

# Interpretation | What a small count can do

A post hoc look at individual territories shows how fragile a ranking by rate can be. Iceland contributes 14 entries, including 9 writers, 2 scientists, 2 composers and 1 inventor. Its rate of 201.839 per million mean residents is accompanied by a 95% interval from 110.347 to 338.651. The high point estimate and the breadth of that interval have a common explanation. The count is small in a territory with a small estimated population.

Sweden provides a useful comparison. Its 665 records yield a rate of 154.272 and an interval of 142.768 to 166.456. The point estimate is lower than Iceland’s, yet much more tightly estimated under the count model. The overlap gives a reason for caution in describing an ordering. A formal comparison of the two rates would need its own test.

Germany illustrates a different combination. Its 3,288 entries comprise 1,450 scientists, 1,267 writers, 478 composers and 93 inventors. Its rate is 77.541, with a 95% interval of 74.913 to 80.238. A map of the raw counts makes Germany visually prominent. A table sorted by rates puts several territories with fewer entries above it. Each display addresses a separate question a reader might reasonably ask.

The same distinction can be made without looking at the extremes. France has 1,646 entries and Spain has 711. Their respective rates are 42.939 and 42.835 per million mean residents. The corresponding intervals are 40.890 to 45.065 and 39.744 to 46.103. Two historical populations of different sizes can yield similar adjusted rates even when their counts differ substantially.

The interactive table therefore keeps the count beside each rate and includes the lower and upper limits. Sorting makes unusual combinations visible. It does not confer a special status on the first row. Searching the table can also recover places hidden by overlapping circles in the smaller map. A circle marks a representative point within a territory, rather than an individual town of birth.

These examples were selected to explain how to read the figures. They share the selection risks of any examples chosen after looking at a table. The full set of territories is supplied so that another reader can choose different examples or investigate a question that does not depend on the cases highlighted here.

# Checks | Testing the geography

One post hoc sensitivity check addresses the coarse outline of the map. The check removes retained points within 0.1 degrees of any mapped national boundary or coastline. It then recalculates the first contrast with the same population denominators. The distance is measured in the coordinates of the map. A degree of longitude represents a shorter distance on the ground at higher latitudes, so this strip has no single width in kilometres.

The reduced counts are 12,456 in Europe and 3,479 elsewhere. The resulting ratio is 11.572, with a 95% interval of 11.146 to 12.016. The direction of the original comparison survives. The change also shows that the precise value depends on which points are retained. This check cannot restore places missing from the map or move a misplaced birth to its correct settlement.

Keeping the original populations while removing points near the edges is deliberate. It isolates the effect of suppressing a set of recorded locations in the numerator. It does not estimate the rate among residents of inland areas. To do that one would need population estimates for the remaining parts of each territory, drawn along the same boundaries and repeated for the same years.

A separate audit reads the original records again, reconstructs the eligible set and checks every retained identifier, field and assigned territory. It also checks the annual populations against the original series and compares the resulting totals with each of the 166 territory rows. This second calculation uses a different file reader and tests candidate polygons individually after checking their bounding boxes. Both calculations rely on the same geometry library and the same underlying map.

A random check of 150 retained identifiers using seed 73127 finds 0 discrepancies, an observed rate of 0.000% with a Wilson 95% interval from 0.000% to 2.497%. The random check repeats a subset of the full comparison. It does not supply a new source of biographical evidence. The checks constitute an AI-assisted reading, to be reviewed by the author before release.

The exact agreement between the two readings answers a limited question about reproducibility. If a town has the wrong coordinates in the source, both readings may place it in the same wrong territory. If the main occupational label overlooks an important part of a career, both readings will follow the same label. A historical assessment of such errors would require evidence from independent biographical or archival sources.

# Limits | How the contrast could change

The largest uncertainty is selection into the written record. The source draws on material whose coverage differs across languages and communities. A life documented in several widely consulted works may be easier to identify and locate. If this advantage is more common among European subjects, the measured ratio is pushed upwards. Better coverage elsewhere could narrow the gap without any change in the history of the underlying cohort.

The occupational rule adds a second selection. People with comparable achievements may be entered under different principal occupations. The problem can affect the two tests differently. A common loss of biographies across fields in the same region may change the pooled comparison while leaving the ratio of contrasts relatively stable. A loss concentrated among composers outside Europe would tend to raise the second ratio. A loss concentrated among writers there would tend to lower it.

Location quality matters separately. An omitted island can remove all births assigned to that island. A simplified coast can remove a cluster around a harbour. Conversely, a point assigned to the centre of a large administrative unit can pass the spatial test while telling us little about the exact place of birth. The net direction depends on where those errors occur. The boundary exercise probes only some of them.

Population estimates bring their own uncertainties. An underestimate of the European denominator would raise the first ratio. An underestimate elsewhere would lower it. The annual figures are historical reconstructions and the interval calculation treats them as fixed. Even a perfectly recorded set of births would leave uncertainty about the appropriate denominator. Differences between the territorial coverage of the statistical series and the map can introduce additional error, particularly where overseas areas are concerned.

The statistical intervals describe count variation under an independent Poisson model. Actual entries can cluster around a school, a family, a movement or the interests of a group of editors. Positive clustering can make those limits too narrow. Survival of documents, changes in classification and the geographical distribution of reference works are systematic influences that need not diminish as the database grows.

The study therefore gives a precise description of one selection of biographies under a stated set of conventions. It supplies weaker evidence about the historical distribution of people who might have qualified under another source. It provides no basis for attributing the contrast to a national characteristic, for judging the quality of work produced in a particular place, or for assigning an individual a probability of achievement.

# Conclusion | What the map can answer

There are two findings to carry away from the map. First, the geographical concentration in this source remains large when the number of residents is taken into account. Second, the planned comparison of composers with writers provides little evidence of a difference between their broad geographical contrasts. The second observation puts a useful limit on the first. A pronounced regional imbalance need not distinguish one field from another.

A useful next comparison would begin with a separate list compiled for a different purpose. A register of authors from publishers’ catalogues or a directory of musicians associated with particular institutions could reveal people missing from the general biographical source. A meaningful exercise would require a common period, geographical coverage and a way of distinguishing a genuinely missing biography from a failed name match. It would also need to identify the selection rules of the new source.

Another extension would put historical birth totals beside resident populations. In places where both survive, the two denominators could help distinguish a high number of births for a given population from a high proportion of those births entering the later record. Such evidence would still leave the question of who was preserved in the reference works. The present comparison stops at the information shared across its territories.

## Deviations and scope

Neither planned hypothesis, test, inclusion rule nor decision threshold changed in the main analysis. The boundary exclusion and the country examples are post hoc. An earlier exploration used Pantheon, before the written plan for this source. Those results are excluded from the tests. The two exercises should not be pooled. This chronology matters when assessing how much evidential weight to give the choice of question.

The field definitions, territorial assignments and denominator can be inspected separately in the accompanying materials. A reader who takes only one step beyond the map should look at the counts next to the rates. They show how much evidence sits behind a marker, why a small place can stand out and why the apparent precision of a country ordering can be deceptive.

A place can have a long record of creative work and few surviving entries in a particular compilation. The map describes a meeting between two histories, the lives of the people included and the later history of whose lives became easy to find. The data provide a way to count the outcome of that process. They do not allow its parts to be separated.
