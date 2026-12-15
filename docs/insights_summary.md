# Insights Summary

All figures are from `reports/kpis.json` and `reports/query_results/`
on the synthetic dataset (594 movies, 2000–2024; invented titles and
directors, so these demonstrate method, not real industry facts).

1. **Drama is the best-rated genre; Animation earns the most.** Drama
   averages 7.15 over 99 movie–genre rows, while Animation totals
   USD 35,432,354,303 revenue over 100 rows (average rating 7.11).
   Adventure (7.03) is third by rating; Horror is lowest (6.33).
2. **Profitability is broad but not guaranteed.** 87.7% of the 494
   movies with known profit made money (61 lost money); median ROI is
   1.7. Animation has the highest profitable share by genre (93.1% of
   87 profit-known rows); Action the lowest (82.6%).
3. **Higher-rated movies earn more on average.** Average revenue rises
   from USD 86,021,607 (Poor band, 38 movies) to USD 289,835,297
   (Excellent band, 140 movies), and average ROI from 2.213 to 3.803.
   The movie-level rating–revenue correlation is still weak (0.13), so
   rating alone is a poor green-light rule.
4. **Budget predicts revenue better than rating does.** The
   budget–revenue correlation is 0.53. High-budget movies average
   USD 382,076,477 profit (161 profit-known) versus USD 39,513,081 for
   Low-budget (111), but 18 high-budget movies still lost money.
5. **The top of the profit table is genre-mixed.** The most profitable
   movie, The Iron Monsoon (2012, Adventure, rating 6.3), made
   USD 4,951,854,272 profit; 5 of the top 10 are Animation, yet the
   leader's rating is below the overall average of 6.83.
6. **Unknown money is material.** 100 of 594 movies have unknown profit
   because budget and/or revenue is missing or zero. Any profit or ROI
   figure that does not state its denominator (494) is misleading.
7. **Yearly totals are volatile.** With 12–35 movies per release year,
   one hit moves a year's revenue by billions (see the LAG-based
   year-on-year change in the yearly trend query); decade-level
   comparison (238 movies in the 2000s, 234 in the 2010s, 122 in
   2020–2024) is more stable than single years.

## Recommendations (for a studio-style decision process)

- Favour Animation/Adventure profiles for revenue, Drama for rating-led
  catalogue value, and check budget band before committing: high budgets
  raise average profit but keep real loss risk.
- Treat rating as one signal among several (genre, budget band, votes);
  do not green-light on rating alone.
- Fix money-data capture first: with 100/594 movies missing profit
  inputs, better budget/revenue records would improve every decision
  more than a fancier model.
