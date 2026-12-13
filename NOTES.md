# Decision log (second edition)

The plan is PLAN_2.md, frozen and hashed (qa/plan2_frozen.sha256). Edition one's plan is in qa/edition1_PLAN.md. This file
records the decisions made while building the second edition, in the order they were made.

1. Edition one's inputs were re-fetched and matched its pinned hashes. Its two planned tests reproduce exactly.
2. PLAN_2 was written and frozen before any extension result was computed.
3. HYDE 3.3: the Utrecht host showed a bot challenge, so the counts were read from a CC BY 4.0 Zenodo mirror by range
   requests.
4. First run. Coastal hexagons showed births and residents falling apart, and points at country centres gave absurd
   rates. Changes made: D1 (snap births to the population cell), D2 (area centroids get no hexagon or town) and D3
   (hexagon top lists need 100,000 residents and 10 births). These changed E4 from 1 clear period to 2.
5. D5: the GeoNames town radius widened to 5 to 15 km by today's population, for names and counts outside Europe only.
6. The random check of 150 was drawn after the code hash was recorded, compared with Wikidata, and verdicts were written
   row by row.
7. The author's design rules: no overlapping text (checked by `figlib.check_layout`); a pale mint-teal background instead
   of beige.
8. Independent review (qa/REVIEW.md, PASS WITH FIXES). Changes made, all post hoc (qa/REVIEW_RESPONSE.md):
   - the source described as built from seven Wikipedia editions;
   - a seed-edition test of the Nordic rates;
   - town expectations with country by half-century effects;
   - the Buringh coordinate check and repair (D4), with Buda and Pest merged;
   - wording and labelling fixes throughout.
   E2 moved from 1.6 to 1.5.
