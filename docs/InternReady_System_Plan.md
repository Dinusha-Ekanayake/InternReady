# InternReady: Full System Plan

**Internship Interview Preparation Expert System**
CM3610 Expert Systems, individual assignment

> An explainable, rule-based Expert System. It consults computing undergraduates, identifies their internship interview preparation gaps, and recommends prioritised preparation activities that fit the time they have left. It handles incomplete information, uncertainty and alternative plans.

Slide references (e.g. *S70*) point to *3610 - Expert Systems-2026 (My Version)-v1.pptx*.

---

## 0. Final v1 build scope (this section OVERRIDES any conflicting detail below)

The rest of this document is the full design, used for the report and viva. **Build only what is listed here.** The aim is a clean, working system that demonstrates every ES characteristic, sized like an individual assignment.

| Item | Build in v1 | Not in v1 (mention as future work only) |
|---|---|---|
| Roles / areas | SE, AI/ML · 4 areas | Other roles |
| Inputs | C1–C4, E1–E7 (§7), each with Skip/Unknown where listed | — |
| Diagnostic MCQs | **≈ 12–14 total** (≈ 6 SE, ≈ 6 AI/ML, 1–2 shared behavioural), incl. follow-ups | A large question bank |
| Rules | **≈ 25–30** across the 6 KB modules | More rules |
| Uncertainty | MYCIN CF + labels + double-count guard (§6.4) | Bayes |
| Conflict resolution | Salience levels (§6.3) + separate display ranking (§6.6) | — |
| Missing info | Ask → assume (labelled, CF 0.5) → ignore ("Not considered") | — |
| Alternatives | Plan B when interview format is Unknown | What-if analysis |
| Planner | Priority score, prerequisites first, defer project-building when time is short, fit to total hours, simple "Day 1…N" grouping | Optimisation |
| Explanations | **Why?** per recommendation · **Why are you asking?** per follow-up · **Not considered** list · **Reasoning trace** | Separate "Why not?" engine |
| Backend | FastAPI, stateless `POST /api/consult/step`, `GET /api/demo-cases`, `GET /api/knowledge` | Auth, database, sessions |
| Frontend | React + TS + Tailwind + shadcn/ui: Welcome · Consultation wizard · Results · KB viewer · demo-case picker. Light theme | Dark mode, feedback page, mobile layout |
| Demo cases | **D1–D6** (§12) | D7–D10 |
| Tests | pytest: CF, planner, rules, KB consistency/completeness, API, D1–D6 · ≥ 80% coverage of `engine/` + `knowledge/` | Frontend unit tests, E2E |
| Rule sources | All marked "Draft – pending expert review" | — |
| Shell | **Experta only**, with `backend/compat.py` shim (verified working on Python 3.12) | Other engines |

**Experta on Python 3.12 (verified 2026-12-01):** `experta 1.9.4` pins `frozendict 1.2`, which uses `collections.Mapping` (removed in Python 3.10). Fix: before importing experta, alias the missing names from `collections.abc` (`Mapping`, `MutableMapping`, `Sequence`, `Iterable`, `Hashable`, `Callable`). A smoke test with salience ran correctly with this shim.

---

## 1. Assignment criteria and how this plan meets them

Assignment (S76): *"Search for several ES shells, download an Expert System Shell, study how to build an Expert System. Build an expert system … and do a demonstration. It should demonstrate the essential characteristics of an ES."*

| Criterion | How InternReady meets it | Plan section |
|---|---|---|
| Search several ES shells | A shell comparison table in the report and slides | §10 |
| Download and use a shell | Experta (Python, CLIPS-style rule engine) | §10 |
| Build an ES | A full consultation system with UI, inference engine and knowledge base | §4–§9 |
| Demonstration | 8–10 scripted demo cases covering complete, missing and conflicting evidence | §12 |
| Essential ES characteristics | Each characteristic is mapped to a concrete behaviour | §3 |

**Why this is a suitable ES problem** (S69, S73): the lecture lists *career guidance* and *counselling* as ES domains (S61, S73). Like a doctor, an interview mentor reasons from incomplete evidence, uses heuristics rather than exact formulas, gives recommendations rather than exact answers, and can explain the advice. A simple database lookup (MIS-style, S68, S90) can't do this. It needs conflict resolution and reasoning under uncertainty.

---

## 2. Problem, objectives, scope

### 2.1 Problem
A computing undergraduate gets an internship interview invitation. They face several competing preparation needs: technical fundamentals, coding, explaining their project, and communication. They often:
- don't know which of these are their real weaknesses (self-ratings are unreliable),
- don't know the interview format,
- have only a few days and a few hours per day,
- have no experienced mentor available (S69: "remote access to expertise", "reduce the cost of human experts").

### 2.2 The question the system answers
> **"Given my target role, my current evidence of preparation, the interview details and my remaining time, what should I prepare first, and why?"**

Expert role simulated: **an experienced technical interviewer or internship mentor.**

### 2.3 Objectives
1. Run a system-led consultation that collects context and evidence.
2. Diagnose preparation gaps from diagnostic answers, not only from self-ratings.
3. Recommend preparation activities and prioritise them under a time constraint.
4. Handle unknown and skipped information by asking, assuming or ignoring.
5. Give a confidence level for each conclusion and an explanation for each recommendation.
6. Offer alternative plans when key facts (e.g. the interview format) are unknown.

### 2.4 Scope

| In scope (v1) | Out of scope (future work) |
|---|---|
| Two roles: **Software Engineering (SE)** and **AI/ML** | Other roles (QA, DevOps, UI/UX, BA) and graduate jobs |
| Four preparation areas: **Technical fundamentals, Coding/problem solving, Project explanation, Behavioural communication** | Full mock interviews, speech or code grading |
| Option-based inputs + short diagnostic MCQs | Free-text NLP answers |
| Prioritised, time-fitted preparation plan | A full learning platform with content |
| Rule-based explanations | Company-specific interview predictions |

---

## 3. Essential ES characteristics → InternReady behaviour

Sources: S64–S66 (features), S70–S72 (how an ES works), S88 (features live in the IE).

| # | ES characteristic (lecture) | Concrete behaviour in InternReady | Demo case |
|---|---|---|---|
| 1 | **Operates in a narrow domain** (S64) | Internship interview preparation for SE and AI/ML only | All |
| 2 | **ES dominates in asking questions** (S64, S66) | The system leads the consultation. Follow-up questions depend on earlier answers (e.g. a wrong MCQ answer triggers a confirming question) | D1, D3 |
| 3 | **Processes incomplete information** (S72): *ask / assume / ignore* | **Ask:** follow-up question. **Assume:** default value, labelled "Assumed", with lowered CF. **Ignore:** rule skipped and listed under "Not considered because…" | D4, D5 |
| 4 | **Alternative solutions** (S70: after one rule fires, try another) | Main plan + alternative plan (e.g. "if a coding round is confirmed, use Plan B") | D4 |
| 5 | **Multiple solutions** (S66) | Several gaps and several recommendations in one consultation | D2 |
| 6 | **Level of assurance / uncertainty** (S65, S70: R1 20%, R2 80%) | Every conclusion has a numeric CF + label (Strong / Suspected / Weak evidence) | All |
| 7 | **Recommendations rather than exact answers** (S65) | "Prioritise…", "Consider…". The system never says "you will pass/fail" | All |
| 8 | **Heuristics and experience over theory** (S65) | Rules encode mentor and interviewer heuristics (e.g. "with less than 7 days, don't start a new project") | D6 |
| 9 | **Explanations** (S65: "doctor refers to rule used") | **Why?** shows the fired rules and the facts behind them. **Why not?** shows rules that didn't fire. **Why are you asking?** shows the hypothesis being tested | All |
| 10 | **Conflict set and conflict resolution** (S70, S71, S87) | All matching rules form the conflict set. Experta **salience** + strategy ordering decides which fires first (see §6.3) | D2, D6 |
| 11 | **Forward chaining** (S93, S111: XCON is data-driven) | Answers → gaps → activities → prioritised plan | All |

---

## 4. ES architecture (S59, S77, S80, S87, S88, S109)

The lecture's ES philosophy (S59) separates **domain knowledge** from **problem-solving knowledge**. That separation drives the architecture:

```
┌──────────── CLIENT: USER INTERFACE (React + TypeScript + Tailwind + shadcn/ui) ────┐
│  Consultation wizard · option inputs · MCQs · results · Why / Why-not / Why-ask    │
│  Knowledge Base viewer · Reasoning trace view                                      │
└───────────────▲──────────────────────────────────────────────────────┬────────────┘
                │ JSON: next question / results / explanations          │ JSON: answers
┌───────────────┴──────────── SERVER: REST API (FastAPI) ──────────────▼────────────┐
│  /api/consult/step · /api/questions · /api/demo-cases · /api/knowledge             │
└───────────────▲──────────────────────────────────────────────────────┬────────────┘
                │ results + trace                                       │ facts
┌───────────────┴──────────────────────────────────────────────────────▼────────────┐
│                         INFERENCE ENGINE  (Experta KnowledgeEngine)                │
│  Working memory (facts) · Pattern matching (Rete) · Conflict set · Salience-based  │
│  conflict resolution · Forward chaining                                            │
│  + Uncertainty module (CF calculation)   + Explanation facility (rule trace)       │
│  + Question manager (ask / assume / ignore)  + Planner (propose-and-revise)         │
└───────────────▲───────────────────────────────────────────────────────────────────┘
                │ rules + domain data
┌───────────────┴───────────────────────────────────────────────────────────────────┐
│                               KNOWLEDGE BASE                                       │
│  Rule base (production rules, Python/Experta)                                      │
│  Domain data (JSON): role frames · topics · diagnostic question bank ·             │
│                      activities (with hour estimates) · prerequisites              │
│  Explanation templates                                                             │
└───────────────────────────────────────────────────────────────────────────────────┘
```

| Lecture component | InternReady implementation |
|---|---|
| **User Interface** (S80: ask questions, give answers, certainty, reasons, missing info, visualisation, feedback) | React wizard: Context → Evidence → Diagnostics → Results. Confidence bars, a priority list, expandable explanations, a reasoning trace timeline, a Knowledge Base viewer, and a feedback form |
| **Client/server ES** (S89: "UI client, IE+KB on one server") | React client in the browser; FastAPI server hosts the Experta inference engine + knowledge base |
| **Inference Engine** (S87: search, FC/BC, conflict resolution) | Experta engine + salience strategy + CF module + planner |
| **Knowledge Base** (S84: KB made of modules) | Separate modules: Context rules, Diagnostic rules, Missing-info rules, Recommendation rules, Prioritisation rules, Alternative-plan rules |
| **DB connectivity** (S90: ES is weak at storage) | JSON files for the question bank and activities. An optional SQLite consultation log for feedback and evaluation |
| **MYCIN-style facilities** (S109: consultation, knowledge acquisition, explanation) | Consultation module, a knowledge-editing JSON format (a simple knowledge acquisition facility), and an explanation facility |

---

## 5. Knowledge engineering (S116–S118, S124–S131, S136–S149)

### 5.1 Roles (S117)
- **Domain experts:** interview mentors, industry interviewers, recent interns (seniors who completed internships), lecturers.
- **Knowledge engineer:** the student (you). You acquire the knowledge, model it, and encode it.

### 5.2 Knowledge acquisition plan
Use **MOLE's cover-and-differentiate steps** (S126–S127), because the core task is **diagnosis**:

1. **List the common "complaints"**: ask experts which preparation problems most often cause interns to fail interviews (e.g. "can't explain own project", "weak on fundamentals").
2. **For each symptom, list possible explanations**: e.g. the symptom "struggled in the technical interview" could mean a fundamentals gap, a coding-practice gap, or nerves/communication.
3. **Acquire differentiating knowledge**: which question or evidence tells the explanations apart? These become the **diagnostic MCQs and follow-up rules**.
4. **Acquire remedies and priorities**: what should the student do for each gap, how long does it take, and what comes first under a deadline?

Methods: short structured interviews (2–3 experts), a questionnaire for seniors, published interview-preparation guides, and the module's own reasoning patterns. Record **source and review status** for every rule (see §6.5).

### 5.3 Knowledge modelling with KADS (S142–S149)

Include these four diagrams in the report. They show knowledge-level modelling (Newell's knowledge level, S118–S119) before coding.

| KADS layer | InternReady model |
|---|---|
| **Domain layer** (S144: concepts and relations, like an ER/class diagram) | Concepts: Student, Role, Interview, Topic, PreparationArea, DiagnosticQuestion, Gap, Activity. Relations: Role *requires* Topic; Question *tests* Topic; Gap *addressed_by* Activity; Topic *prerequisite_of* Topic |
| **Inference layer** (S145: input → function → output, like a DFD) | Inference structure: **abstract** (raw answers → evidence) → **match** (evidence vs gap hypotheses) → **differentiate** (follow-up) → **classify** (confirmed/suspected gap) → **select** (activity) → **rank** (priority) |
| **Task layer** (S146: task structure, like a state diagram) | Task "Prepare interview plan" = Diagnose gaps (cover-and-differentiate) + Design plan (propose-and-revise) |
| **Strategic layer** (S147: control knowledge) | Control: gather context first → resolve missing info → diagnose → recommend → prioritise → explain. Implemented as **salience levels** (§6.3) |

### 5.4 Generic task view (S129, S137–S139)

| Sub-task | Generic task type | Problem-solving method | Classical ES analogy |
|---|---|---|---|
| Identify preparation gaps | **Analysis / Diagnosis / Classification** | **Cover-and-differentiate** (MOLE) | MYCIN (diagnosis) |
| Build a time-fitted plan | **Synthesis / Design / Planning** | **Propose-and-revise** (SALT) | XCON (configuration, FC) |

This mirrors MYCIN (S108): diagnose first, then recommend treatment, with treatment chosen by forward chaining "because many options are possible".

---

## 6. Knowledge base design

### 6.1 Knowledge representation (S85, S86, S92, S93)

| KR technique | Used for |
|---|---|
| **Production rules** (IF–THEN, MYCIN format with CF, S110) | All reasoning: diagnosis, missing info, recommendation, prioritisation |
| **Frames** (slot/filler, S85) | Role profiles, Activity descriptions, Question definitions (stored as JSON objects) |
| **Facts** | Working memory: answers, inferred gaps, recommendations |
| **Semantic relations** | Prerequisite links between topics (`prerequisite_of`) |

**Rule format (MYCIN-style, S110):**
```
RULE D-ML-03   [Diagnostic · AI/ML · Technical fundamentals]
IF    role = AI/ML
AND   answer(Q-ML-EVAL-1) = incorrect
AND   answer(Q-ML-EVAL-2) = incorrect
THEN  there is strongly suggestive evidence (0.8) of gap(ml_evaluation)
EXPLAIN "Two independent evaluation questions were answered incorrectly."
SOURCE  Expert interview #2 · REVIEW: validated
```

**Frame example (Activity):**
```
Activity: revise_ml_evaluation
  addresses:   gap(ml_evaluation)
  area:        Technical fundamentals
  est_hours:   3
  min_days:    1
  prerequisite_of: [prepare_project_walkthrough_ml]
  description: "Revise train/validation/test split, data leakage, precision/recall/F1."
```

### 6.2 Knowledge base modules (S84)

| Module | Contents | Approx. rules |
|---|---|---|
| KB-1 Context | Time status, relevant areas from role + format | 5 |
| KB-2 Diagnostic | MCQ answers + evidence → suspected or confirmed gaps | 10–12 |
| KB-3 Missing information | Ask / assume / ignore behaviour | 4–5 |
| KB-4 Recommendation | Gap → activity | 6–8 |
| KB-5 Prioritisation and conflict | Prerequisites, deadline heuristics, deferrals | 4–5 |
| KB-6 Alternatives | Conditional plans for unknown facts | 2–3 |
| **Total** | | **≈ 30–35** |

### 6.3 Conflict resolution strategy (S70, S71, S87)

The conflict set is all rules whose conditions match the current facts. Experta resolves it with **salience** (higher fires first). Salience levels encode the lecture's strategies, "critical thing first, simple first, known first" (S63, S87):

| Salience | Rule group | Lecture strategy |
|---|---|---|
| 100 | Context derivation (time status, relevant areas) | "known first" |
| 90 | Missing-information: ask follow-up | Gather evidence before concluding |
| 80 | Diagnostic: confirmed gaps (≥ 2 evidence items) | "critical thing first" |
| 70 | Diagnostic: suspected gaps (single evidence) | |
| 60 | Missing-information: assume / ignore (only if still unknown) | |
| 50 | Recommendation (gap → activity) | |
| 40 | Prioritisation / deferral | "simple first" under short deadlines |
| 30 | Alternative plans | "try another rule after a solution" (S70) |
| 10 | Explanation assembly | |

**Separate from conflict resolution:** the final **recommendation ranking** (§6.6) orders the advice shown to the user. Conflict resolution decides *which rule fires*; ranking decides *display order*.

### 6.4 Uncertainty handling (S94–S103, S109–S110)

**Method: MYCIN certainty factors**, the method used by the classical diagnostic ES taught in the module.

- **Evidence CF** for each fact: answered = 1.0; follow-up confirmed = 1.0; **assumed = 0.5**; self-rating only = 0.6.
- **Rule conclusion:** `CF(conclusion) = CF(rule) × min(CF(premises))`
- **Combining independent rules with the same conclusion:**
  `CF = CF1 + CF2 × (1 − CF1)` (both positive)
- **No double-counting:** if two rules use the *same* answer, only the stronger one contributes. Each rule declares its evidence IDs, and the CF module rejects overlapping combinations.
- **Labels:** CF ≥ 0.7 **Strong evidence** · 0.4–0.69 **Suspected** · < 0.4 **Insufficient evidence** (asks a follow-up if time allows).
- **Meaning:** CF is *heuristic support for a conclusion*, **not** a probability of passing or failing.

**Why CF and not Bayes' theorem** (S95–S103): Bayes needs priors such as P(gap) and likelihoods such as P(wrong answer | gap) from data. That population data doesn't exist for this domain. CFs can be elicited directly from experts, which is exactly why MYCIN used them. State this in the report as a design justification.

### 6.5 Rule documentation table (for the report)

| Rule ID | Plain English | CF | Evidence IDs | Source | Review status |
|---|---|---|---|---|---|
| D-ML-03 | Two wrong evaluation answers → ML evaluation gap | 0.8 | Q-ML-EVAL-1, Q-ML-EVAL-2 | Expert #2 | Validated |
| … | | | | | |

### 6.6 Prioritisation policy (kept separate from confidence)

Each recommended activity gets a **priority score**:

```
priority = importance × confidence × urgency_fit
importance  = role relevance (0–1) × format relevance (0–1; 0.7 if format unknown)
confidence  = CF of the gap it addresses
urgency_fit = 1.0 if est_hours fits in remaining time, else 0.5; 0 if deferred
```
Then apply **heuristic rules**: prerequisites first; with < 7 days, defer "start a new project"; foundational gaps before advanced topics.

The output shows **Priority** and **Confidence** as separate columns.

---

## 7. Consultation design (inputs)

### 7.1 Stage A: Interview context

| ID | Question | Options |
|---|---|---|
| C1 | Target internship role | SE · AI/ML |
| C2 | Known interview components (multi-select) | Coding test · Technical Q&A · Project discussion · HR/Behavioural · **Unknown** |
| C3 | Days until interview | 1–2 · 3–7 · 8–14 · 15+ |
| C4 | Preparation hours per day | < 1 · 1–2 · 3–4 · 5+ |

### 7.2 Stage B: Evidence

| ID | Question | Options |
|---|---|---|
| E1 | Coding practice in the last month | None · Occasional (< 10 problems) · Regular (10+) · Skip |
| E2 | Do you have a project relevant to this role? | Yes · No |
| E3 | Your contribution to that project | Built core parts · Built some parts · Mainly docs/testing · Skip |
| E4 | Can you explain its design decisions and limitations? | Yes, confidently · Partly · No · Skip |
| E5 | Specific feedback from a previous interview (multi) | None/first interview · Technical knowledge · Coding · Project explanation · Communication |
| E6 | Communication confidence in interviews | Low · Medium · High · Skip |
| E7 | Prepared answers to common behavioural questions? | Yes · No |

### 7.3 Stage C: Diagnostic MCQs (small bank, ≈ 2 per topic)

| Role | Area | Topic | Example question |
|---|---|---|---|
| SE | Fundamentals | OOP | "Which concept lets a subclass provide its own version of a parent method?" |
| SE | Fundamentals | Data structures | "Average time to look up a key in a hash map?" |
| SE | Fundamentals | Databases | "Which JOIN returns only matching rows from both tables?" |
| SE | Coding | Complexity | "Time complexity of two nested loops over n items?" |
| AI/ML | Fundamentals | Evaluation | "Why must the test set stay unseen during training?" |
| AI/ML | Fundamentals | Overfitting | "High training accuracy, low test accuracy indicates…?" |
| AI/ML | Fundamentals | Metrics | "Best metric for a highly imbalanced fraud dataset?" |
| AI/ML | Project | Project evaluation | "How did you split data in your project?" (options include "I don't know") |
| Both | Behavioural | STAR | "Which structure suits 'tell me about a challenge you faced'?" |

**Adaptive behaviour:** one wrong answer gives a *suspected* gap and triggers a **follow-up question** on the same topic. Two wrong answers make it *confirmed*. One wrong answer and one correct answer stay *suspected* with a lower CF.

---

## 8. Conclusion catalogue

### 8.1 Intermediate conclusions (facts inferred)
`time_status(short|medium|long)` · `relevant_area(area, weight)` · `format_unknown` ·
`gap(se_oop)` · `gap(se_data_structures)` · `gap(se_databases)` · `gap(coding_practice)` · `gap(ml_evaluation)` · `gap(ml_overfitting)` · `gap(ml_metrics)` · `gap(project_ownership)` · `gap(project_explanation)` · `gap(behavioural_prep)` · `gap(communication)` · `no_relevant_project`

### 8.2 Final recommendations (activities)
| Activity | Addresses | Est. hours |
|---|---|---|
| Revise OOP principles with examples | se_oop | 2 |
| Revise core data structures and complexities | se_data_structures | 3 |
| Practise SQL joins and queries | se_databases | 2 |
| Daily easy coding problems (arrays/strings) | coding_practice | 1/day |
| Revise data splitting, leakage and evaluation | ml_evaluation | 3 |
| Revise overfitting and regularisation | ml_overfitting | 2 |
| Revise metrics for imbalanced data | ml_metrics | 1.5 |
| Prepare a 2-minute project walkthrough (contribution, decisions, limitations) | project_explanation / project_ownership | 2 |
| Review your own project's evaluation choices | ml_evaluation + project | 1.5 |
| Prepare 5 STAR stories | behavioural_prep | 2 |
| Do 1–2 mock interviews with a peer | communication | 2 |
| Build a small relevant project (long time only) | no_relevant_project | 15+ |

---

## 9. Example rules (one per module)

```
CTX-01  IF days ∈ {1–2, 3–7}                           THEN time_status = short
CTX-04  IF format = Unknown                            THEN format_unknown; all areas relevant (weight 0.7)

D-SE-01 IF role = SE AND Q-SE-OOP-1 = wrong             THEN suspected gap(se_oop) (0.5); ASK Q-SE-OOP-2
D-SE-02 IF gap(se_oop) suspected AND Q-SE-OOP-2 = wrong THEN gap(se_oop) (0.8)
D-PR-01 IF E3 = "Mainly docs/testing" AND C2 ∋ Project discussion
                                                       THEN gap(project_ownership) (0.7)
D-PR-02 IF E4 ∈ {Partly, No}                           THEN gap(project_explanation) (0.7)
D-BH-01 IF E5 ∋ Communication OR E6 = Low              THEN gap(communication) (0.6)

MI-01   IF E1 = Skip AND role = SE                     THEN ASK follow-up "How many problems have you solved?"
MI-02   IF E1 still unknown after follow-up            THEN ASSUME E1 = Occasional (CF 0.5, labelled)
MI-03   IF E6 = Skip                                   THEN IGNORE D-BH-01 component; report in "Not considered"

R-01    IF gap(ml_evaluation)                           THEN recommend revise_ml_evaluation
R-02    IF gap(ml_evaluation) AND E2 = Yes AND role = AI/ML
                                                       THEN recommend review_own_project_evaluation   ← multi-step chain
P-01    IF time_status = short AND recommended(build_small_project)
                                                       THEN defer build_small_project; recommend project_walkthrough instead
P-02    IF recommended(A) AND recommended(B) AND prerequisite_of(A, B)
                                                       THEN order A before B

ALT-01  IF format_unknown AND role = SE
                                                       THEN alternative plan B: "If a coding round is confirmed,
                                                            shift 40% of time to coding practice"
```

**Multi-step reasoning chain (demo highlight):**
```
Facts: role = AI/ML · has project · Q-ML-EVAL-1 wrong · follow-up Q-ML-EVAL-2 wrong · 3 days · 2 h/day
D-ML-01 → suspected gap(ml_evaluation) 0.5 → ASK follow-up
D-ML-02 → gap(ml_evaluation) 0.8 (Strong)
R-01    → revise_ml_evaluation
R-02    → review_own_project_evaluation (links the gap to the project)
P-02    → revise_ml_evaluation BEFORE project walkthrough (prerequisite)
P-01    → defer "build project" (short time)
Planner → 6 h available → fits revise (3 h) + review (1.5 h) + walkthrough (1.5 h)
```

---

## 10. Shell selection (S121–S135)

| Option | Category | Pros | Cons | Decision |
|---|---|---|---|---|
| **Experta** | Python rule engine (CLIPS-inspired, Rete) | Python UI integration; salience; used by previous students | No built-in CF or explanations; old package (check Python version) | **Selected** |
| CLIPS / clipspy | Classic ES shell (C) + Python binding | Mature, real "shell", fast | Separate rule language; UI integration harder | Considered |
| Pyke | Python logic/rule engine | FC + BC | Only works on older Python versions; poor UI compatibility (seniors dropped it) | Rejected |
| Drools | Java business rules engine | Industrial strength | Heavy setup for an individual project | Rejected |
| Prolog (SWI) | *Logic programming language*, not a shell | Native BC, clean rules | UI integration; it's a language, not a shell | Mentioned only |
| Exsys Corvid | Commercial ES development tool | Full shell with UI | Licence cost | Mentioned only |

**Approach (S121):** *Expert System Shell* + custom extensions. Experta provides the inference engine (working memory, Rete matching, conflict resolution, forward chaining). We add the CF module, explanation facility, question manager and planner around it, plus a client/server UI (FastAPI REST API + React web client).

**Phase 0 check:** install Experta and run a 3-rule test. Experta pins an old `frozendict`, so it may need a Python 3.9 virtual environment, or a minimal, documented compatibility shim.

---

## 11. Project structure

```
InternReady/
├── backend/
│   ├── compat.py               # Python 3.10+ shim for Experta (collections.Mapping etc.) – import first
│   ├── api/
│   │   ├── main.py             # FastAPI app, CORS, routers
│   │   ├── routes.py           # /api/consult/step, /api/demo-cases, /api/knowledge
│   │   └── schemas.py          # Pydantic request/response models
│   ├── engine/                 # PROBLEM-SOLVING knowledge (S59)
│   │   ├── facts.py            # Fact classes (Answer, Gap, Recommendation, …)
│   │   ├── engine.py           # InternReadyEngine(KnowledgeEngine) + run_consultation()
│   │   ├── certainty.py        # CF calculation + double-count guard
│   │   ├── explanation.py      # Rule trace, Why / Why-ask
│   │   ├── questions.py        # Question manager (ask / assume / ignore)
│   │   └── planner.py          # Priority scoring + time fitting (propose-and-revise)
│   ├── knowledge/              # DOMAIN knowledge (S59)
│   │   ├── rules_context.py    # KB-1
│   │   ├── rules_diagnostic.py # KB-2
│   │   ├── rules_missing.py    # KB-3
│   │   ├── rules_recommend.py  # KB-4
│   │   ├── rules_priority.py   # KB-5
│   │   ├── rules_alternative.py# KB-6
│   │   └── data/
│   │       ├── questions.json  # Context, evidence and diagnostic questions
│   │       ├── activities.json # Activity frames (hours, prerequisites)
│   │       ├── demo_cases.json # D1–D6 answer sets
│   │       └── rule_docs.json  # Rule ID → plain English, CF, module, salience, source, review status
│   ├── tests/
│   │   ├── test_certainty.py
│   │   ├── test_planner.py
│   │   ├── test_rules.py
│   │   ├── test_kb_checks.py   # Consistency + completeness
│   │   ├── test_api.py
│   │   └── test_demo_cases.py  # D1–D6 as automated tests
│   └── requirements.txt
├── frontend/                   # Vite + React + TypeScript + Tailwind + shadcn/ui
│   └── src/
│       ├── api/client.ts       # All fetch calls
│       ├── types.ts            # Mirrors backend schemas
│       ├── pages/              # Welcome, Consultation (wizard), Results, KnowledgeBase
│       └── components/         # QuestionCard, ConfidenceBadge, PlanTable, WhyPanel,
│                               # ReasoningTrace, AlternativePlan, DemoCasePicker
├── docs/
│   ├── InternReady_System_Plan.md
│   └── IMPLEMENTATION_PROMPT.md
└── README.md
```

The domain knowledge (`knowledge/`) is kept separate from the problem-solving engine (`engine/`), following the ES philosophy on S59 (ease of maintenance, reusability).

---

## 12. Demonstration cases (testing and demo script)

| ID | Scenario | Characteristics shown |
|---|---|---|
| D1 | SE, full info, one wrong OOP answer → follow-up → confirmed | System-led questions, CF increasing with evidence |
| D2 | SE, several gaps (OOP, coding, behavioural) | Multiple solutions, conflict resolution, ranking |
| D3 | AI/ML, 3 days, evaluation confusion, has project | Multi-step chain, prerequisite ordering, time fitting |
| D4 | SE, interview format **Unknown** | Alternative plans (Plan A / Plan B) |
| D5 | Several **Skip** answers | Ask → assume (labelled, low CF) → ignore |
| D6 | No project, 2 days left | Heuristic deferral ("don't build a new project now") |
| D7 | Conflicting evidence (self-rates High, MCQs wrong) | Evidence beats self-rating, CF reasoning |
| D8 | Strong student, all correct | "No major gaps found", light revision plan; shows the system doesn't invent gaps |
| D9 | AI/ML, 15+ days, no project | Long plan, project building allowed |
| D10 | Previous feedback: "couldn't explain project" | Feedback-driven diagnosis |

**Verification and validation** (S124: consistency and completeness of the KB):
- **Consistency:** no two rules give contradictory conclusions for the same facts (automated test).
- **Completeness:** every gap has at least one activity, and every question is used by at least one rule.
- **Correctness:** each demo case has an expected output, checked by `test_demo_cases.py`.
- **Expert validation:** 1–2 experts review the outputs of the demo cases.

---

## 13. User interface plan (S80–S81, S89)

**Stack:** React + TypeScript (Vite), Tailwind CSS, shadcn/ui components, talking to the FastAPI server.

**API contract (stateless):** the client sends *all answers so far* to `POST /api/consult/step`. The server runs the engine on them and returns either
`{status: "need_input", question, why_asking}` (the next context, evidence or follow-up question) or
`{status: "complete", result}` (gaps, plan, schedule, alternatives, assumptions, not-considered, trace).
Re-running the small KB on every step is fast and keeps the server simple (no session store).
Other endpoints: `GET /api/questions` (static question definitions), `GET /api/demo-cases`, `GET /api/knowledge` (rule docs + frames for the KB viewer).

**Screens:**

1. **Welcome:** purpose, disclaimer ("preparation advice, not a hiring prediction").
2. **Context:** C1–C4 (dropdowns, multi-select).
3. **Evidence:** E1–E7 (radio buttons with *Skip*).
4. **Diagnostics:** MCQs one by one; the follow-ups appear dynamically; each has a **"Why are you asking this?"** expander.
5. **Results:**
   - Preparation status per area (Strong / Needs attention / Unknown)
   - **Prioritised plan** table: Priority · Activity · Hours · Confidence (CF + label) · [Why?]
   - **Day-by-day schedule** fitted to the available hours
   - **Alternative plan** (if conditions are unknown)
   - **Assumptions made** and **Not considered** lists
   - Practice questions per gap
   - **Full reasoning trace** (fired rules in order, with salience and CF)
6. **Feedback:** "Was this useful?" (S80: feedback). Logged for evaluation.
7. **Knowledge Base viewer:** browse all rules (plain English, CF, module, salience, source, review status) and the frames. Shows the KB is separate from the IE (S59).

**Design notes:** a progress stepper across the consultation stages; one question per card; keyboard-friendly; light and dark themes; works on a laptop projector at 1280×720 for the demo; a sidebar "Load demo case" picker for D1–D10.

---

## 14. Development phases

| Phase | Work | Output |
|---|---|---|
| 0. Setup | Install Experta (check Python version), 3-rule spike, repo structure | A running "hello rules" engine |
| 1. Knowledge acquisition | Expert questionnaire, 2–3 interviews, MOLE-style elicitation | Acquisition notes, draft rule table |
| 2. Knowledge modelling | KADS diagrams (domain, inference, task, strategic) | Diagrams for the report |
| 3. KB encoding | JSON frames (roles, questions, activities); rule modules KB-1…KB-6 | ≈ 30–35 rules |
| 4. Engine extensions | CF module, question manager, explanation facility, planner | Tested modules |
| 5. UI | FastAPI endpoints + React consultation, results and KB viewer | A working end-to-end system |
| 6. Testing | Unit tests, demo-case tests, KB consistency/completeness checks | Passing test suite |
| 7. Validation | Expert review of the demo outputs; adjust CFs and rules | Updated rule docs |
| 8. Deliverables | Report, presentation, demo rehearsal | Submission |

**Tiers (so there is always something to demo):**
- **Must:** Phases 0–6 core: inputs, MCQs, FC rules, CF, priority, Why explanations, ask/assume/ignore, alternatives.
- **Should:** "Why are you asking?", day-by-day schedule, reasoning trace view.
- **Could:** "What would change this plan?" (what-if), backward-chaining goal verification, SQLite feedback log.

---

## 15. Presentation outline (follows the senior format)

1. Title: InternReady, CM3610
2. Problem
3. Solution and objectives
4. Why an ES (vs MIS or an LLM: explainability, S74, S115)
5. Architecture (UI · IE · KB) + KADS inference structure
6. Knowledge acquisition and representation (rules + frames, MYCIN-style CF)
7. Consultation flow (stages A–C → results)
8. ES shell comparison and choice (Experta)
9. **ES characteristics table** (the §3 table)
10. Live demo (D3, D4, D5)
11. Limitations and future work
12. Thank you / Q&A

---

## 16. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Experta incompatible with the installed Python | Phase 0 check; Python 3.9 venv or a minimal documented shim |
| Two codebases (API + React) add build time | Stateless API with one main endpoint; build the backend and its tests first, then the UI |
| CF values look arbitrary | Document the source and review status for every rule; explain the CF meaning |
| Scope creep | Freeze at 2 roles / 4 areas / ≈ 35 rules; tiered features |
| One MCQ treated as proof of a weakness | Follow-up questions; confirmed only with ≥ 2 pieces of evidence |
| Advice inappropriate under time pressure | Deadline heuristics (P-rules) and time fitting by the planner |
| Over-claiming (BC, probability) | Claim only forward chaining and heuristic CF unless BC is actually implemented |
| Assignment mentions marks for a *local* application (S76) | Optional: add a light local framing later (e.g. rules reviewed by local interviewers) without changing the system design |
