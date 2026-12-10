"""Exercise 2 — warn the human when a new result disagrees with the last approved one.

Start from labs/08_lab_notebook_signoff.py.
  * in `publish`, also save the approved value to the Store: namespace ("results", "Ba-137m"), key "last",
    value {"half_life_s": ..., "sigma_s": ...}
  * in `sign_off`, read that item (if it exists) and add to the interrupt payload:
      "previous": the last approved half-life, and "warning": True when the new value differs from it by more
      than 3 combined standard deviations (sqrt(s1**2 + s2**2)), else False
  * the Store is long-term memory: the warning must work across threads (runs), not only inside one
Done when: the solution test passes against your version (a second run of the same data gives warning False;
a run with a half-life you edit to 200 s gives warning True).
"""
import math

def disagrees(new: float, s_new: float, old: float, s_old: float) -> bool:
    # TODO: True when |new - old| > 3 * sqrt(s_new**2 + s_old**2)
    raise NotImplementedError
