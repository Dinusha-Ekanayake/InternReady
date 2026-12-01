# InternReady: Implementation Instructions (for Claude Sonnet 5.5)

You are implementing **InternReady**, a rule-based Expert System for my CM3610 Expert Systems university assignment. Build the complete working system, following the phases below **in order**. Don't stop after a phase. Keep going until Phase 7 is done, unless something is truly blocked.

## Read first
1. `docs/InternReady_System_Plan.md`. **Section §0 "Final v1 build scope" is the binding scope** and overrides anything else in the plan. The other sections give the detailed design (inputs §7, conclusions §8, rule examples §9, CF §6.4, salience §6.3, ranking §6.6, demo cases §12, UI §13, structure §11).
2. Don't build anything listed as "Not in v1".

## Why this matters
The examiner grades whether the system **demonstrates the essential Expert System characteristics** from the lecture: narrow domain, the system leading the questions, incomplete information (ask/assume/ignore), alternative solutions, multiple solutions, level of assurance (certainty factors), recommendations rather than exact answers, explanations, and conflict resolution with forward chaining. Every feature below exists to make one of those visible. A simpler UI is acceptable. Missing reasoning features are not.

## Fixed technical decisions (don't change)
- **Backend:** Python 3.12, FastAPI, Pydantic v2, **Experta 1.9.4 as the only rule engine**. Don't use any other rule engine and don't hand-roll an if/else engine. All reasoning rules must be Experta `@Rule`s.
- **Experta compatibility:** Experta's dependency `frozendict 1.2` breaks on Python 3.10+. Create `backend/compat.py` that aliases `Mapping, MutableMapping, Sequence, Iterable, Hashable, Callable` from `collections.abc` onto `collections` when they're missing. Import `compat` before any `experta` import, everywhere, including the tests. This has been verified to work.
- **Frontend:** Vite + React + TypeScript (strict) + Tailwind CSS + shadcn/ui. Light theme only.
- **Prerequisite:** Node.js LTS must be installed. If `node --version` fails, stop and tell me to install Node.js LTS (e.g. `winget install OpenJS.NodeJS.LTS`), then continue with the backend phases and do the frontend afterwards.

---

## Phase 1: Backend setup
1. Create `backend/` with the structure in plan §11. Create a venv at `backend/.venv` using Python 3.12.
2. Write `backend/requirements.txt` pinning experta==1.9.4, fastapi, uvicorn, pydantic, pytest, pytest-cov, httpx (the latest stable versions that install).
3. Write `compat.py` and a quick smoke test (`tests/test_smoke.py`): two rules with different salience fire in salience order.

**Checkpoint:** `pytest` passes.

## Phase 2: Knowledge base data (domain knowledge, kept separate from the engine)
Create these in `backend/knowledge/data/`:
- `questions.json`: context questions C1–C4 and evidence questions E1–E7 exactly as in plan §7.1–7.2 (with the Skip/Unknown options listed there), plus **about 12–14 diagnostic MCQs** following §7.3.
  - Each MCQ has: id, role (SE / AI_ML / BOTH), area, topic, text, options, correct option, `follow_up_id` (a second question on the same topic), and a `why_asking` text naming the gap hypothesis it tests.
  - Write correct, clear, beginner-appropriate questions.
- `activities.json`: the activity frames from §8.2 (id, title, description, addresses gap, area, est_hours, prerequisite_of, `min_days` where relevant).
- `demo_cases.json`: complete answer sets for **D1–D6** from §12.
- `rule_docs.json`: one entry per rule: id, module (KB-1…KB-6), plain English, CF, salience, evidence IDs, `source: "Draft – pending expert review"`, `review_status: "draft"`.

## Phase 3: Engine (problem-solving knowledge)
In `backend/engine/`:
- `facts.py`: Experta Fact classes: Answer (question id, value, evidence CF), ContextFact, Gap (name, area, cf, status suspected/confirmed, evidence ids), Recommendation, AskQuestion, Assumption, NotConsidered, AlternativePlan.
- `certainty.py`: pure functions.
  - `rule_cf(rule_cf, premise_cfs) = rule_cf × min(premise_cfs)`
  - `combine(cf1, cf2) = cf1 + cf2 × (1 − cf1)`
  - a guard that **doesn't combine two contributions that share an evidence id** (keep the stronger one instead)
  - `label(cf)`: Strong ≥ 0.7, Suspected 0.4–0.69, Insufficient < 0.4
  - evidence CF constants: answered 1.0, assumed 0.5, self-rating 0.6
- `explanation.py`: a trace recorder. Every rule that fires records rule id, salience, the facts it matched, its conclusion and CF. Build the **Why?** text for each recommendation from the chain of rules that led to it. Provide **Why are you asking?** text for follow-ups.
- `questions.py`: the ask → assume → ignore policy from plan §0 / §3 #3.
- `planner.py`: pure functions for the priority score (§6.6), prerequisite ordering, deferring project-building when time_status is short, fitting the plan to days × hours per day, and a simple Day 1…N grouping. Activities that don't fit are listed as "If you have extra time".
- `engine.py`: `InternReadyEngine(KnowledgeEngine)` that includes all rule modules, plus a function `run_consultation(answers: dict) -> ConsultationResult`. It either returns the **next question to ask** (with why_asking) or the **final result**: area status, gaps with CF and label, ranked plan, day grouping, alternative plan, assumptions, not-considered list, practice questions per gap, and the full reasoning trace.

## Phase 4: Rules (about 25–30 total, as Experta @Rules)
In `backend/knowledge/rules_*.py`, one file per module (KB-1 Context, KB-2 Diagnostic, KB-3 Missing info, KB-4 Recommendation, KB-5 Priority/conflict, KB-6 Alternatives). Use the **salience levels in plan §6.3 exactly**, and follow the rule examples in §9, including:
- One wrong MCQ gives a **suspected** gap and asks the follow-up. A wrong follow-up gives a **confirmed** gap with a higher CF. Wrong then right stays suspected with a lower CF.
- Evidence questions (E3/E4/E5/E6/E7) produce project, behavioural and communication gaps.
- Multi-step chain (demo D3): an ML evaluation gap plus having a project leads to "review own project's evaluation".
- Short time leads to deferring "build a project". Prerequisites are ordered first.
- Unknown interview format leads to Plan B (ALT rules).
- A strong student with all answers correct gets "no major gaps", a light revision plan, and **no invented gaps**.

Every rule's id must match an entry in `rule_docs.json`.

**Checkpoint:** write the tests in Phase 6 for certainty, planner and rules now (TDD where practical), and make sure they pass.

## Phase 5: API
In `backend/api/`:
- **`POST /api/consult/step`**
  - Body: `{answers: {question_id: value}}`, containing all answers so far.
  - It's stateless: run a fresh engine each time.
  - Response is either `{status: "need_input", question, why_asking}` or `{status: "complete", result}`.
- **`GET /api/demo-cases`:** the D1–D6 answer sets.
- **`GET /api/knowledge`:** rule docs, activities and question metadata, for the KB viewer.
- Use Pydantic schemas for every request and response. Reject unknown question ids and invalid option values with clear 422 errors.
- CORS only for `http://localhost:5173`.

## Phase 6: Backend tests
`tests/` must include:
- `test_certainty.py`: including the double-count guard
- `test_planner.py`
- `test_rules.py`: suspected → follow-up → confirmed; ask/assume/ignore; Plan B; deferral; the strong student gets no gaps
- `test_kb_checks.py`:
  - every rule id has a rule_doc and the reverse
  - every gap has at least one activity
  - every MCQ is used by at least one rule
  - no contradictory conclusions
- `test_api.py`: FastAPI TestClient
- `test_demo_cases.py`: D1–D6 with their expected key outputs from §12

**Checkpoint:** `pytest --cov=engine --cov=knowledge --cov=api` passes, with ≥ 80% coverage on engine and knowledge.

## Phase 7: Frontend
1. Before writing UI code, invoke the `ui-ux-pro-max` or `frontend-design` skill and follow it. I want a clean, professional, distinctive look, not a default template. Keep it simple: correctness matters more than visual extras.
2. Scaffold with Vite (React + TS) in `frontend/`, add Tailwind and shadcn/ui. Put all API calls in `src/api/client.ts` and keep the types in `src/types.ts`, mirroring the backend schemas.
3. **Pages:**
   - **Welcome:** purpose, plus the disclaimer "Preparation advice, not a hiring prediction", and a Start button.
   - **Consultation wizard:**
     - a progress stepper (Context → Evidence → Diagnostics → Results)
     - one question per card
     - after each answer, call `/api/consult/step` and render whatever question comes back
     - follow-up questions show a "Why are you asking this?" popover
     - Skip buttons where allowed
     - loading and error states
   - **Results:**
     - preparation status per area
     - a ranked plan table (Priority · Activity · Hours · Confidence badge showing the CF value + label · an expandable **Why?** showing the rule chain)
     - the Day 1…N plan
     - the Alternative Plan card
     - the "Assumptions made" and "Not considered" lists
     - practice questions per gap
     - a **Reasoning trace** timeline (rule id, salience, conclusion, CF, in firing order)
   - **Knowledge Base viewer:** a table of all rules (id, module, plain English, CF, salience, review status) plus activities. This shows the KB is separate from the inference engine.
   - **A "Load demo case" picker** (D1–D6) in the header: it loads the answers and jumps to the results.
4. Make sure it looks good at 1280×720, with keyboard-accessible controls.

**Checkpoint:** `npm run build` succeeds with no TypeScript errors.

## Phase 8: Verification and README
1. Run the full backend test suite with coverage, plus `npm run build`.
2. Start the backend (`uvicorn api.main:app` from `backend/`), POST demo case D3 to `/api/consult/step`, and confirm a complete result with the expected chain.
3. Write the root `README.md`:
   - prerequisites
   - backend setup and run
   - frontend setup and run (`npm install`, `npm run dev`)
   - how to run the tests
   - a table **"How each ES characteristic is demonstrated"** pointing to the rule ids and files
   - a note that rules are drafts pending expert review

## Code quality rules
- Files under 400 lines, functions under 50 lines.
- No print, console.log or debug code.
- Clear names; pure functions for CF and planning; don't mutate inputs.
- Handle errors explicitly, with user-friendly messages in the UI.
- Do **not** git commit or push. I'll review first.

## Final report to me
Report:
- what was built
- the rule count per module
- test results and coverage (honestly, including any failures)
- the result of `npm run build`
- any deviation from the plan, and why
- the 3 best demo cases for a live demonstration, with what to click and what to point out
