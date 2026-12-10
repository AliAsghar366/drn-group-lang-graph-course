"""Exercise 2 — add an `outlier_filter` node to the decay pipeline (labs/05_decay_pipeline.py).

The file common/data/ba137m_glitch.csv has one bin hit by a burst of electrical noise (t = 70 s).
Goal: between `load` and `subtract_background`, a node `outlier_filter` drops any bin whose counts differ from
the median of its neighbours (up to two on each side) by more than 5 standard deviations (sigma = sqrt(median)).
  * return a partial update with the cleaned `times` and `counts`, and `dropped`: the list of dropped times
  * why the median and not the mean? try the mean first and see which bins get dropped
  * rewire the edges and check the drawn graph shows the new node
Done when: pytest day_01 -q passes the outlier test against your file (copy it over the solution path to check),
and the glitch run's mean rate matches the clean run's to within 0.3 counts/s
(not exactly: dropping an early, busy bin lowers the mean a little — explain why in one sentence).
"""
import math

def outlier_filter(run: dict) -> dict:
    times, counts = run["times"], run["counts"]
    # TODO: for each bin, take the median of its neighbours, compare |count - median| with 5 * sqrt(median)
    # TODO: return {"times": kept_times, "counts": kept_counts, "dropped": dropped_times}
    raise NotImplementedError
