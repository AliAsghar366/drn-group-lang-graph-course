"""Exercise — add a 'fact_checker' specialist to Lab 7.
After the analyst writes and BEFORE the reviewer runs, a fact_checker must verify that every cited id like [n2]
exists in CORPUS. If an id is unknown, the review must become "REVISE: unknown source [nX]".
Hints: (1) a new node returning Command(goto="supervisor"); (2) teach the supervisor the new step;
(3) keep the context rule — the fact checker only needs `analysis` and the corpus ids."""
