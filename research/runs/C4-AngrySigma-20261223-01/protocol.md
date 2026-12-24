# C4 · Paired evaluator validation plan

C4-AngrySigma-20261223-01 · AngrySigma · 23 December 2026 UTC · Base e70ebd85aa6b9fab696f760e1847a0b2b0896728

Can we trust the ID join and paired estimates used for development comparisons? Use synthetic examples only for public fixtures. Compare against pinned SacreBLEU 2.5.1 scores and independently recompute candidate minus baseline corpus chrF on every sampled or omitted chapter set. Use unequal chapter sizes, deliberately shuffled rows, failures, tied and opposite results. Require agreement within 1e-9 points. Check the default seed 42 and 10,000 draws. Treat accepted malformed inputs that change scoring silently as defects.

As a compatibility check, replay the four archived B2 development comparisons and check every summary and flag against its earlier output. Use the existing frozen dev digest and preserve all 98 rows per system. No new generation, test data or changes to registered scores. Stop after these checks or 30 minutes of local CPU work. No new spend.
