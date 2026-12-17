# mirror-histograms

Match two calendars of integer task lengths against a fixed total and break
the matches down by duration band and schedule phase. Each position denotes
availability, so duplicates collapse. No third-party dependencies; Python 3.10+.

For example, the first job can last 1, 2, 5 or 6 slots, and the second can
last 0, 1, 4 or 5. How many ways can they exactly fill six slots?

    >>> from mirror_histograms import PairIndex
    >>> jobs = PairIndex(9, [1, 2, 5, 6], [0, 1, 4, 5])
    >>> jobs.mask(6).bit_count()
    4
    >>> jobs.counts(6, [1, 3, 6, 9], period=3)
    ((0, 1, 1), (0, 0, 1), (1, 0, 0))
    >>> jobs.counts(6, [0, 9])
    ((4,),)

Each row covers the half-open interval between adjacent edges. Column r
counts matches whose **first** job has length congruent to r modulo the period.
Phase is absolute, not relative to a row boundary. Repeated edges give zero
rows. Use a positive width N, positions from 0 through N−1, a nondecreasing
sequence of at least two edges in [0,N], and a period from 1 through N.
Plain Python integers only. Targets outside [0,2N−2] have no matches.

The index packs availability into two N-bit integers, reversing the right set.
A shift aligns bit N−1−(total−x) with bit x, then a single AND tests all
possible left positions. Periodic masks and population counts produce each
histogram. Reuse the index across targets. Storage scales with the grid width,
not just the number of occupied positions; prefer sparse sets for widely
separated timestamps. Each query uses linear-width bit operations, plus
per-band masks and the output itself.

Run tests with `python -m unittest` and `python -m doctest README.md`.
