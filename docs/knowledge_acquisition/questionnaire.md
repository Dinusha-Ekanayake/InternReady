# InternReady: knowledge acquisition questionnaire

**For:** seniors who have completed an internship, internship interviewers, industrial-training supervisors or career advisers.
**Time:** about 20 minutes. **Purpose:** to validate and correct the rules in InternReady before its certainty values are treated as anything more than drafts.

The questions follow MOLE's *cover-and-differentiate* method (lecture slides 126–127):
list the common problems, list what could explain each one, find what tells the explanations apart, then find the remedies and their priority.

Record the expert's name, role, organisation and the date with every answer. Then update each rule's `source`, `review_status` and, if agreed, its `cf` in `backend/knowledge/data/rule_docs.json` (see `rule_review.md`).

---

## About the expert

1. Your role (senior intern / interviewer / supervisor / adviser) and the organisation:
2. Roughly how many internship interviews have you sat in or taken?
3. Which roles: Software Engineering, AI/ML, both, other?

## Step 1: common problems (cover)

4. What are the most common reasons internship candidates do badly in the interview? List up to five.
5. Which of these do you see most often in **Software Engineering** candidates? In **AI/ML** candidates?

## Step 2: possible explanations

6. When a candidate struggles in the **technical** part, what are the usual causes? (e.g. weak fundamentals, little coding practice, nerves)
7. When a candidate struggles to **explain their project**, what are the usual causes? (e.g. did not build the core, never thought about design decisions)

## Step 3: telling explanations apart (differentiate)

8. What would you ask to tell a real knowledge gap apart from a slip? Is one wrong answer enough for you to conclude anything?
9. If a candidate says "not sure", do you treat it the same as a wrong answer? Why or why not?
10. If a candidate mainly did testing or documentation on a project, is that a problem? What would make it one?
11. How much weight do you give a candidate's own rating of their confidence compared with what they show you?

## Step 4: remedies and priorities

12. With **three days** left, what should a candidate prepare first, and what should they not attempt?
13. Would you ever advise building a new project shortly before an interview? With how much time left would it make sense?
14. If the candidate does not know the interview format, how should they split their time?
15. What alternative would you suggest when a candidate has nobody to do a mock interview with?

## Interview formats in practice (local context)

16. In your experience, what are the usual rounds of an internship interview at companies you know (coding test, technical Q&A, project discussion, HR)?
17. Is there anything about the internship or industrial-training process at your university or company that should change the advice?

## Reviewing the rules

18. Please look at `rule_review.md`. For each rule, mark **Agree / Disagree / Change**. If you agree with a rule but not its strength, suggest a value between 0.1 (weak support) and 1.0 (certain).
