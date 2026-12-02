# InternReady

An explainable, rule-based **Expert System** that consults a computing undergraduate before an
internship interview, finds their preparation gaps, and recommends what to prepare first, and why,
for the time they have left. Built for the CM3610 Expert Systems assignment.

It plays the part of an experienced technical interviewer. It leads the conversation, handles
unknown answers, attaches a confidence to every conclusion, and explains every recommendation.

> Preparation advice, not a hiring prediction. Confidence values (certainty factors) are heuristic
> support for a gap, **not** the probability of passing or failing an interview.
> **All 31 rules are drafts pending expert review.** Each certainty value is marked *provisional* and
> documents its rationale; validate them with real interviewers or mentors using
> [`docs/knowledge_acquisition/`](docs/knowledge_acquisition/).

## Architecture (client/server expert system, lecture slide 89)

```
React client  ──JSON──▶  FastAPI server  ──▶  Experta inference engine  ──▶  Knowledge base
(UI)                     (stateless API)      (forward chaining, salience,    (rules + JSON frames)
                                               CF, planner, explanations)
```

| Lecture component | Where it lives |
|---|---|
| User interface | `frontend/` (React, TypeScript, Tailwind, shadcn/ui) |
| Inference engine | `backend/engine/` (Experta + certainty factors, planner, explanation facility) |
| Knowledge base | `backend/knowledge/` (31 rules in six modules + JSON frames in `data/`) |
| Domain vs problem-solving knowledge (slide 59) | `knowledge/` is kept separate from `engine/` |

The shell is **Experta** (a CLIPS-style Python rule engine). Experta pins an old `frozendict` that
breaks on Python 3.10+, so `backend/compat.py` restores the removed `collections` aliases. It is
imported before every `experta` import.

## Prerequisites

- Python 3.12 (3.10+ works with the shim)
- Node.js LTS (tested on Node 26) and npm

## Run it

Backend (from `backend/`):

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt     # Windows
# source .venv/bin/activate && pip install -r requirements.txt   # macOS / Linux
.venv/Scripts/python -m uvicorn api.main:app --reload --port 8000
```

Frontend (from `frontend/`):

```bash
npm install
npm run dev          # http://localhost:5173
```

The client calls `http://127.0.0.1:8000` by default; override it with `VITE_API_URL`. The server
allows CORS only from the Vite dev origins; override with `INTERNREADY_CORS_ORIGINS` (comma
separated).

## Tests

```bash
cd backend
.venv/Scripts/python -m pytest --cov=engine --cov=knowledge --cov=api --cov-report=term-missing
cd ../frontend
npm run build        # type-checks and builds
```

131 backend tests, 99% coverage of `engine/`, `knowledge/` and `api/`. They include the
certainty-factor maths (with the double-counting guard), the planner, every rule behaviour, the
API, the demo cases D1–D6, and knowledge-base **consistency and completeness** checks (every rule
documented, every gap has an activity, randomised consultations never contradict themselves).

## What the student sees

1. A short, system-led consultation: interview context, preparation so far, then diagnostic checks **only where an answer needs confirming** (for example a follow-up after a wrong or "not sure" answer).
2. **Expert recommendations** first: each with *Why*, a *confidence* (certainty factor), and an *alternative* way to do it, plus the rules behind it on request.
3. A panel **"Expert system features in this consultation"** that maps each lecture characteristic to what happened in that run (the same list the seniors' presentations use).
4. Secondary tabs: diagnosis with evidence, alternatives and missing information, a study schedule, and every rule fired.

## How each ES characteristic is demonstrated

| Characteristic (lecture) | Where | Demo case |
|---|---|---|
| Narrow domain | SE and AI/ML internship interview preparation: `knowledge/data/questions.json`, `roles.json` | all |
| System leads the questions | `engine/questions.py` (question order); rules **D-01**, **MI-01** ask follow-ups | D1, D5 |
| Incomplete information: ask / assume / ignore | **MI-01** ask, **MI-02** resolve, **MI-03** assume (labelled, CF 0.5), **MI-04** ignore: `knowledge/rules_missing.py` | D5 |
| Alternative solutions | Every recommendation lists an alternative way to do it (activity frames); **ALT-01**, **ALT-02** Plan B when the format is unknown; **ALT-03** minimum plan with 3 days or fewer: `knowledge/rules_alternative.py` | D4, D6 |
| Multiple solutions | **R-01** plus the planner produce several ranked activities: `knowledge/rules_recommend.py` | D2 |
| Level of assurance | Certainty factors: `engine/certainty.py`; rule strengths in `data/rule_docs.json` | all |
| Recommendations, not exact answers | Ranked plan with confidence, never pass/fail | all |
| Heuristics over theory | **P-01** (don't start a new project when short of time), **P-03**, **P-05**: `knowledge/rules_priority.py` | D3, D6 |
| Explanations | A plain-English *Why* on every recommendation, the full rule chain behind it (`engine/why.py`), "Why are you asking this?" (`why_asking`), and the full trace (`engine/explanation.py`) | all |
| Conflict set and conflict resolution | Salience levels in `knowledge/salience.py`; display ranking is separate in `engine/planner.py` | D2, D6 |
| Forward chaining | Experta engine: answers → gaps → activities → prioritised plan (`engine/engine.py`) | all |

### Demo cases (also loadable from the header in the UI)

| ID | Scenario | What to point out |
|---|---|---|
| D1 | SE, wrong OOP answer | Follow-up question; CF rises from Suspected to Strong; the same evidence is not counted twice |
| D2 | SE, several gaps | Independent evidence combined (CF 0.904); ranked plan |
| D3 | AI/ML, evaluation gap with a project | Multi-step chain D-02 → R-01 → R-02 → P-02 → P-03; prerequisites ordered; plan fitted to 7.5 h |
| D4 | SE, unknown interview format | Alternative Plan B |
| D5 | Skipped answers | Ask → assume (labelled, low CF) → ignore ("Not considered") |
| D6 | AI/ML, no project, 2 days left | Project building deferred; coursework presented instead; minimum plan (ALT-03); one activity left for "more time" |

## Project structure

```
backend/
  compat.py            Python 3.10+ shim for Experta
  api/                 FastAPI app, routes, Pydantic schemas
  engine/              certainty, planner, questions, facts, explanation, engine, result
  knowledge/           rules_*.py (KB-1 … KB-6), salience.py, loader.py, data/*.json
  tests/
frontend/src/          api/, hooks/, pages/, components/ (+ results/), types.ts
docs/                  InternReady_System_Plan.md (full design), IMPLEMENTATION_PROMPT.md,
                       knowledge_acquisition/ (expert questionnaire, rule review sheet)
```

## Known limits

- Rule strengths (CFs) are drafts until validated by real interviewers or mentors; every rule is
  marked `review_status: "draft"`.
- Two roles (SE, AI/ML) and four preparation areas only.
- Backward chaining, a what-if analysis and a feedback log are future work.
- The system asks diagnostic questions only for areas the interview covers, so an area outside the interview is reported as *not part of this interview* rather than assessed.
