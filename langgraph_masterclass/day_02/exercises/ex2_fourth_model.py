"""Exercise 2 — add a fourth model to the parallel fits in labs/08_decay_model_comparison.py.

Model: "exp+background" — the background is NOT measured but fitted, with common.decay.fit_exp_plus_background.
  * add the name to the list the quality gate fans out over (one more Send, no new edges needed)
  * handle it in the fit worker
  * run the lab: which model wins now, and is its uncertainty honest? (hint: the grid search ignores the
    uncertainty of the fitted background, so its sigma is too small)
Done when: the 4th model appears in every round and the test in day_02/tests passes against your version.
"""
from common import decay

MODELS = ["no background", "background subtracted", "constant"]   # TODO: add "exp+background"

def fit_one(job: dict) -> dict:
    # TODO: return decay.fit_exp_plus_background(job["times"], job["counts"]) for the new model
    raise NotImplementedError
