"""Conflict-resolution priorities (lecture slides 70, 71 and 87).

When several rules match at once they form the conflict set. Experta fires
the rule with the highest salience first. The levels encode the strategies
"known first", "gather evidence before concluding", "critical thing first"
and "simple first under a short deadline".
"""

SAL_CONTEXT = 100        # known facts first
SAL_ASK = 90             # gather evidence before concluding
SAL_CONFIRMED = 80       # critical thing first: gaps backed by two answers
SAL_SUSPECTED = 70       # gaps backed by a single piece of evidence
SAL_ASSUME_IGNORE = 60   # only once asking did not help
SAL_RECOMMEND = 50       # gap -> activity
SAL_PRIORITISE = 40      # heuristics: defer, order, boost
SAL_ALTERNATIVE = 30     # try another plan after a solution is found
