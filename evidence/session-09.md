# Session 9 – Customer 03 HarborFlow (`HF-V1` Vertical Slice)

**Team:** Group 01 (`muhammad`, `minh`, `yaw`, `saad`, `felix`, `mirko`) | **Session/date:** Session 9 (`2026-12-14`) | **Freeze (Europe/Berlin):** `2026-12-14T12:25:00+01:00`

---

## 1. Product and Factory identity (`A1`, `B6`, `D1`, `D2`)

- **Product repository:** [`SebHau99/client-03-harborflow`](https://github.com/SebHau99/client-03-harborflow)
  - Initial scaffold SHA: `cd3cae2` (fixtures, `docs/issue-01-session-09.md`, `docs/adr-01-vertical-slice.md`, API shell, RED stub)
  - Contract-aligned RED pre-run SHA: `3fb1679` (aligned `app.py`, `import_data.py`, `harborflow/engine.py` stub, and `tests/test_harborflow_s9.py` to `HarborFlowStore` contract)
  - Post-gate human fix SHA: `c645cc3` (probed `engine.parse_utc_timestamp` in `/health` instead of literal placeholder string in `app.py`, caught by `WF-HARBORFLOW03-S9-005`)
  - Delivered & approved SHA: `c1dbc52646ea8aa27f13af049029b2d1df810fe3` (`c1dbc52`)
  - Released tag: none yet (Session 9 vertical slice; full RC tag planned for Session 10)
  - Git worktree clean: `yes`
- **Factory repository:** [`mfadhilahm/agentic_ai_haw_2627`](https://github.com/mfadhilahm/agentic_ai_haw_2627)
  - Input SHA (end of Session 8): `c0e7ae6`
  - Project-switch & generic upgrade SHAs: `99d0836` → `17a6e23` (HarborFlow config, template, 3-customer tests, T9–T12 budget) → `84d78db` → `6a6655c` → `1562d06` (generic dynamic Ollama `json_schema` support for Python module handovers) → `6ef65ea` (archived live runs `WF-HARBORFLOW03-S9-001..006` & human gate approval on `c1dbc52`)
  - Output SHA / Freeze Tag: `f8d32a4` (initial freeze with live Issue #1) → final Session 9 freeze tag `s9-freeze` (adds CI `#39` billing, raw Factory/product pytest logs, and retrospective human estimates)
  - Configuration file: [`config/projects/harborflow-03.yaml`](../config/projects/harborflow-03.yaml) (write sandbox: `allowed_write_prefixes: ["harborflow/"]`; template: [`config/projects/templates/harborflow_03_engine.py.tpl`](../config/projects/templates/harborflow_03_engine.py.tpl))
  - Architecture Decision Record (product repo): [`docs/adr-01-vertical-slice.md`](https://github.com/SebHau99/client-03-harborflow/blob/c1dbc52646ea8aa27f13af049029b2d1df810fe3/docs/adr-01-vertical-slice.md)
  - Git worktree clean: `yes` (at freeze commit)
- **Previous customer 01 / 02 freeze commits (unchanged & separately runnable):**
  - Customer 01 (Nordwerk): [`mfadhilahm/client-01-website@84d5baf`](https://github.com/mfadhilahm/client-01-website/commit/84d5baf9fcfebd9b1c4772e63fcd6b92d70fc53f) (`v1.0.0-s5-rc`)
  - Customer 02 (HansePack): [`minhnyn/client-02-quotation@2427af7`](https://github.com/minhnyn/client-02-quotation/commit/2427af7910c2a90605fcab12cb92f18921b87bf4) (`v1.1.0-hp-v2`)
  - Evidence they remain unchanged: separate repositories and untouched project configs (`config/projects/website-01.yaml`, `config/projects/quotation-02.yaml`), verified automatically by `tests/test_session_09_factory.py::test_s9_customer_isolation_preserves_nordwerk_and_hansepack` (PASSED on isolated temporary project copies; actual frozen customer repos remain untouched at `84d5baf` and `2427af7`).
- **Customer issue and explicit acceptance criteria:**
  - Live GitHub Issue #1 (5 clarification questions & 6 explicit assumptions `A1`–`A6`): [`SebHau99/client-03-harborflow#1`](https://github.com/SebHau99/client-03-harborflow/issues/1) (version-controlled mirror: [`docs/issue-01-session-09.md`](https://github.com/SebHau99/client-03-harborflow/blob/c1dbc52646ea8aa27f13af049029b2d1df810fe3/docs/issue-01-session-09.md))
  - Scope in Session 9: `HF-AC01`, `HF-AC02`, `HF-AC03`, `HF-AC04`, `HF-AC05`, `HF-AC06` (core negative cases incl. cross-customer `unknown_order` and untrusted `note`).
  - Explicitly deferred (not pre-empted): `HF-AC07` (browser UI), `HF-AC08` (full human decision/audit UI flow), `HF-AC09` (PostgreSQL restart persistence) → Session 10; `HF-AC10` (`CR-03`) → Session 11; `HF-AC11` (`CR-04`) → Session 12.

---

## 2. Real agent/human chain (`A2`, `A3`)

All six delivery attempts ran against a live local Ollama `qwen3:4b` model (`provider=ollama`, `model=qwen3:4b`) with real workspace tools restricted to `allowed_write_prefixes: ["harborflow/"]`.

| Real workflow / LLM run IDs | Provider + model + Factory SHA | Structured capability → capability | Tool actions | Product diff / commit | Human intervention |
|---|---|---|---|---|---|
| [`WF-HARBORFLOW03-S9-001`](../runs/harborflow-03/WF-HARBORFLOW03-S9-001/workflow-report.json) (`00189360`, `9a9f3b77`, `db0f9bc0`) | `ollama` / `qwen3:4b` on `17a6e23` | `software_architect` → `backend_api_engineer` → Pre-QA short-circuit (`qa_test_engineer`, 0 LLM calls) | `read_product_file_tool` | None (blocked before write; `3fb1679` unchanged) | `felix` recorded `changes_requested` (`review.json`): `qwen3:4b` omitted `warning_action` / `max_note_length`; no default fallback permitted. |
| [`WF-HARBORFLOW03-S9-002`](../runs/harborflow-03/WF-HARBORFLOW03-S9-002/workflow-report.json) (`da682b93`, `6ae4804e`, `e748843c`, `e42949f7`) | `ollama` / `qwen3:4b` on `17a6e23` | `software_architect` → `backend_api_engineer` (4 bounded retries) → Pre-QA short-circuit | `read_product_file_tool` | None (blocked before write) | `felix` recorded `changes_requested`; `yaw` diagnosed wrapper-JSON echo and fixed prompt + repo URL (`84d78db`). |
| [`WF-HARBORFLOW03-S9-003`](../runs/harborflow-03/WF-HARBORFLOW03-S9-003/workflow-report.json) (`b53ef1c9`, `27d0783d`, `b090068f`) | `ollama` / `qwen3:4b` on `84d78db` | `software_architect` → `backend_api_engineer` → Pre-QA short-circuit | `read_product_file_tool` | None (blocked before write) | `felix` recorded `changes_requested`; `yaw` replaced nested JSON handover prompt with flat key-value list (`6a6655c`). |
| [`WF-HARBORFLOW03-S9-004`](../runs/harborflow-03/WF-HARBORFLOW03-S9-004/workflow-report.json) (`d3e92a22`, `3d01e515`, `57fc6686`) | `ollama` / `qwen3:4b` on `6a6655c` | `software_architect` → `backend_api_engineer` → Pre-QA short-circuit | `read_product_file_tool` | None (blocked before write) | `felix` recorded `changes_requested`; `yaw` added generic dynamic `json_schema` structured output to Ollama calls (`1562d06`). |
| [`WF-HARBORFLOW03-S9-005`](../runs/harborflow-03/WF-HARBORFLOW03-S9-005/workflow-report.json) (`e90214e5`, `57be8701`, `3a2a115c`, `45f1f5c5`, `c345d402`) | `ollama` / `qwen3:4b` on `1562d06` | `software_architect` → `backend_api_engineer` → `qa_test_engineer` (2 iterations) | `read_product_file_tool`, `write_product_file_tool`, `run_product_test_tool` | [`changes.patch`](../runs/harborflow-03/WF-HARBORFLOW03-S9-005/changes.patch) (`harborflow/engine.py`, not committed) | **Genuine QA gate catch:** `harborflow/engine.py` passed `test_02..test_05` (100% HF-V1 rules), but `test_01` failed because human-authored `app.py` (outside agent sandbox) contained the literal `TODO_FACTORY_GENERATION` string. `felix` rejected; `yaw` fixed `app.py` in `c645cc3` (5.0 min measured rework). |
| [`WF-HARBORFLOW03-S9-006`](../runs/harborflow-03/WF-HARBORFLOW03-S9-006/workflow-report.json) (`5ee8ad57`, `c9a619eb`, `9b95c9a1`) | `ollama` / `qwen3:4b` on `1562d06` | `software_architect` → `backend_api_engineer` → `qa_test_engineer` (1 iteration, PASSED) | `read_product_file_tool`, `write_product_file_tool`, `run_product_test_tool` | [`changes.patch`](../runs/harborflow-03/WF-HARBORFLOW03-S9-006/changes.patch) → committed as [`c1dbc52`](https://github.com/SebHau99/client-03-harborflow/commit/c1dbc52646ea8aa27f13af049029b2d1df810fe3) (`harborflow/engine.py`, SHA-256 `50fb7b86...`) | `saad` verified diff/patch, `5/5` S9 tests, live `uvicorn` server, and `2/2` public smoke tests; recorded `approved` in [`review.json`](../runs/harborflow-03/WF-HARBORFLOW03-S9-006/review.json) (6.0 min measured review). |

- **Unsuccessful attempts, loops, retry bounds, warnings and unknowns:** Runs `S9-001` through `S9-004` failed strictly at implementation output validation (no silent default fallback) and were intercepted by the bounded retry loop and Pre-QA short-circuit (10 deterministic short-circuits = 0 wasted QA LLM calls). Run `S9-005` proved that the QA gate blocks release even when `harborflow/engine.py` is correct if a surrounding product file (`app.py`) fails contract checks.
- **No inference from mocked tests:** Unit tests in `tests/test_session_09_factory.py` validate Factory routing, sandbox enforcement, and gate mechanics deterministically; actual LLM execution is proven exclusively by the archived live Ollama traces (`runs/harborflow-03/WF-HARBORFLOW03-S9-001..006/trace.jsonl`).

---

## 3. Independent checks and gate (`A3`, `A4`, `B1`–`B6`)

- **Product command and result (`client-03-harborflow@c1dbc52`):**
  - Command: `python -m pytest tests/test_harborflow_s9.py -v`
  - Result: **`5 passed, 18 subtests passed`** (raw log archived at [`evidence/session-09/product-s9-pytest.txt`](session-09/product-s9-pytest.txt))
  - Coverage:
    - `test_01_fixture_provenance_sha256_and_zero_factory_dependency` (`B6`, `HF-AC01`): all 6 customer fixtures match `data/SHA256SUMS.json` byte-for-byte; zero Factory/LLM imports; no stub remaining.
    - `test_02_health_contract_and_csv_orders_import_and_query` (`B1`, `HF-AC02`): `/health` returns `HF-V1`; CSV orders import idempotently and query scoped by `customer_id` sorted by `order_id`.
    - `test_03_jsonl_events_import_ordering_stale_event_and_planned_fallback` (`B2`, `B3`, `HF-AC03`, `HF-AC04`): JSONL events scoped by `(customer_id, order_id)`; effective status determined by `(event_time, event_id)` regardless of import order (stale later-arriving event verified); `PLANNED` fallback verified.
    - `test_04_hf_v1_exceptions_boundaries_and_terminal_statuses` (`B4`, `HF-AC05`): matches customer-provided `data/public_expected_HF_V1.json` verbatim (`warning`/`request_update` at 30–89 min, `critical`/`notify_customer` at >= 90 min, boundaries 29/30/89/90, terminal statuses `DELIVERED`/`CANCELLED` suppressed).
    - `test_05_negative_invalid_events_and_cross_customer_isolation` (`A3`, `B5`, `HF-AC06`): `data/invalid_events.jsonl` rejected with expected error codes including cross-customer `unknown_order`, `invalid_timestamp` (`+00:00`), `duplicate_conflict`, and inert untrusted `note` handling.
- **Factory command and result (`agentic_ai_haw_2627`):**
  - Command: `.venv/Scripts/python.exe -m pytest tests/test_session_09_factory.py -v`
  - Result: **`5 passed`** (raw log archived at [`evidence/session-09/factory-s9-pytest.txt`](session-09/factory-s9-pytest.txt); verifies coexistence of all 3 customers, Nordwerk/HansePack isolation on temporary copies, HF-V1 fixture verification, quality gate blocking faulty thresholds/missing rules, and budget plan preservation).
- **Black-box / independent reference evidence:**
  - Started standalone FastAPI service (`uvicorn app:app --host 127.0.0.1 --port 8000`) and executed official course smoke test `HARBORFLOW_URL=http://127.0.0.1:8000 pytest "task sheets/session-09/03_TOOLS/public_blackbox" -q` → **`2 passed in 0.12s`** (verified alongside live `import_data.py`: 30 orders, 32+3 events, 7 `NORD` HF-V1 exceptions; recorded in `WF-HARBORFLOW03-S9-006/review.json`).
- **Intentionally invalid input / RED state & gate proof:**
  - Pre-run RED state on `3fb1679` (`TODO_FACTORY_GENERATION` stub in `harborflow/engine.py`) failed `tests/test_harborflow_s9.py` as designed.
  - Controlled faulty-rule gate check in `tests/test_session_09_factory.py::test_s9_quality_gate_blocks_faulty_threshold_and_missing_rules` confirmed invalid thresholds block release.
  - Real QA gate rejection in `WF-HARBORFLOW03-S9-005` (`felix`, `changes_requested`) → human fix `c645cc3` → clean approval in `WF-HARBORFLOW03-S9-006` (`saad`, `approved` on `c1dbc52`) → release gate check [`evidence/session-09/release-approval-check.txt`](session-09/release-approval-check.txt) (`"covered": true`, `"unapproved_commits": []`).

---

## 4. Human oversight / customer status (`D1`)

- **Reviewer and timestamp (timezone):** `saad`, `2026-12-14T11:49:03+01:00` (`2026-12-14T10:49:03Z`, recorded in [`runs/harborflow-03/WF-HARBORFLOW03-S9-006/review.json`](../runs/harborflow-03/WF-HARBORFLOW03-S9-006/review.json))
- **Exact product SHA reviewed:** `c1dbc52646ea8aa27f13af049029b2d1df810fe3`
- **Tests / diff / API actually checked:**
  - Verified `git apply --check` on `WF-HARBORFLOW03-S9-006/changes.patch` (exit 0) and SHA-256 hashes of all 7 reviewed product files (`harborflow/engine.py`, `app.py`, `import_data.py`, `README.md`, `docs/issue-01-session-09.md`, `docs/adr-01-vertical-slice.md`, `tests/test_harborflow_s9.py`).
  - Executed `pytest tests/test_harborflow_s9.py` (`5 passed, 18 subtests`), live `uvicorn app:app --port 8000`, `import_data.py`, and official `test_smoke_public.py` (`2 passed`).
- **Residual warnings / open items:**
  1. Human effort for `saad` (6.0 min final review) and `yaw` (5.0 min rework) was stopwatch-timed (`measured_timer`); the remaining Session 9 hours reflect full-session attendance across all 6 engineers (`5.00 h` per person for 10:00–15:00 = `30.00 h` total, explicitly tagged `session_attendance_allocation`).
  2. Session 10 scope (`HF-AC07` browser UI, `HF-AC08` human decision/audit UI flow, `HF-AC09` PostgreSQL restart persistence) remains open by plan, pending instructor FAQ responses on [`client-03-harborflow#1`](https://github.com/SebHau99/client-03-harborflow/issues/1).
- **Technical team decision:** `released` (Session 9 vertical slice technically approved on `c1dbc52`).
- **Instructor's customer acceptance:** `pending` (`pending_customer_acceptance`).

---

## 5. Measurement, cost, reuse & T9–T12 budget (`C1`, `C2`, `C3`, `C4`)

- **Ledger links:** [`costs/usage.csv`](../costs/usage.csv) (all Session 9 agent, CI, measured human, and unknown entries) and [`costs/cost-model.yaml`](../costs/cost-model.yaml) (`customer_project_03_budget_plan`).
- **Project-switch measurement (`C1`):**
  - Factory switch path: `c0e7ae6` → `99d0836` / `17a6e23` (declarative config + template) → `84d78db` / `6a6655c` / `1562d06` (generic Ollama `json_schema` upgrade) → `6ef65ea` (live runs + review).
  - Product delivery path: `cd3cae2` → `3fb1679` (RED pre-run) → `c645cc3` (human `app.py` fix) → `c1dbc52` (GREEN vertical slice).
  - Actual workflow execution counts: **6 workflows** (`WF-HARBORFLOW03-S9-001..006`), **13 implementation iterations** (`2 + 4 + 2 + 2 + 2 + 1`), **21 real Ollama LLM calls**, **10 deterministic Pre-QA short-circuits** (0 LLM calls), total LLM duration `127.9968s`, `14,684` input tokens, `3,172` output tokens.
- **Exact GitHub Actions CI run list checked against GitHub API (`2026-12-14`):**
  - [`#36` (`49266355518`)](https://github.com/mfadhilahm/agentic_ai_haw_2627/actions/runs/49266355518) — `2026-12-14T10:34:32Z`, commit `17a6e23`, `success` (`1.0` credit) — HarborFlow config & 3-customer tests.
  - [`#37` (`49269573106`)](https://github.com/mfadhilahm/agentic_ai_haw_2627/actions/runs/49269573106) — `2026-12-14T10:52:53Z`, commit `6ef65ea`, `success` (`1.0` credit) — Archived S9 Ollama runs & human gate approval.
  - [`#38` (`49271777591`)](https://github.com/mfadhilahm/agentic_ai_haw_2627/actions/runs/49271777591) — `2026-12-14T11:05:36Z`, commit `7cc6998`, `success` (`1.0` credit) — Session 9 cost ledger & `evidence/session-09.md` freeze verification.
  - [`#39` (`49272565448`)](https://github.com/mfadhilahm/agentic_ai_haw_2627/actions/runs/49272565448) — `2026-12-14T11:10:02Z`, commit `f8d32a4`, `success` (`1.0` credit) — Live GitHub Issue #1 link & CI `#38` verification.
  - [`#40` (`49275183566`)](https://github.com/mfadhilahm/agentic_ai_haw_2627/actions/runs/49275183566) — `2026-12-14T11:24:47Z`, commit `89cbab4`, `success` (`1.0` credit) — CI `#39` billing & trace rounding verification.
  - [`#41` (`49275282489`)](https://github.com/mfadhilahm/agentic_ai_haw_2627/actions/runs/49275282489) — `2026-12-14T11:25:21Z`, commit `9e969cf`, `success` (`1.0` credit) — Raw pytest logs & `s9-freeze` tag verification.
  - *(Note: CI runs `#32`–`#35` on `2026-12-14` belonged to Session 8 remediation commits `c9084a8`..`c0e7ae6`; `SebHau99/client-03-harborflow` has 0 GitHub Actions runs configured. Pushing this 5 h/person update will trigger CI `#42`.)*
- **Session 9 cost summary (`C2`, full-session attendance 5.00 h/person × 6 engineers = 30.00 h):**

| Cost category | Quantity | Credits | Basis / Notes |
|---|---:|---:|---|
| Agent runs (`WF-HARBORFLOW03-S9-001..006`, all attempts incl. failures) | 6 workflows / 13 iter / 21 LLM calls | `22.7006` | Exact from `trace.jsonl` (`3.2828 + 4.3528 + 3.2160 + 3.1791 + 5.4614 + 3.2085`) |
| GitHub Actions CI (`#36`–`#41`) | 6 runs | `6.0000` | Verified via GitHub API (all `success`) |
| Human Review & Rework (`saad` 6.0 min, `yaw` 5.0 min) | `0.1833` h | `18.3300` | `measured_timer` in `WF-HARBORFLOW03-S9-006/review.json` |
| **Directly measured / trace-verified subtotal** | — | **`47.0306`** | 100% stopwatch / trace / GitHub API verified |
| Human Customer Delivery & Intermediate Reviews (`saad` 4.90h, `yaw` 3.4167h, `felix` 5.00h, `mirko` 5.00h, `muhammad` 2.50h) | `20.8167` h | `2,081.6700` | `session_attendance_allocation` (each member sums to `5.00 h` for 10:00–15:00) |
| **Customer Delivery Subtotal (`HF-S9-001`)** | `21.0000` h human + agent + CI | **`2,128.7006`** | `2,100.00` human + `22.7006` agent + `6.0000` CI |
| Separate Factory Switch & Adaptation (`minh` 5.00h, `yaw` 1.50h, `muhammad` 2.50h) | `9.0000` h | `900.0000` | `session_attendance_allocation` |
| **Combined Session 9 Total** | `30.0000` h (6 × `5.00 h`) | **`3,028.7006`** | `47.0306` measured/traced + `2,981.6700` full-session attendance allocation |

- **Genuine reuse vs. HarborFlow-specific effort (`C3`):**

| Layer | Classification | Concrete Artifacts |
|---|---|---|
| **100% Reused Unchanged (S1–S8)** | Generic Factory Core | `src/observability/tracing.py`, `src/agents/task_models.py`, `src/agents/dev_architect_agent.py`, `src/agents/qa_test_agent.py`, workspace sandbox (`validate_product_workspace_path`, `read/write/run_product_*_tool`), AST pre-gate (`validate_python_module_pre_gate`), Pre-QA short-circuit, bounded retry graph, `record_customer_human_review`, `verify_release_approval_covers_commit`. *(Note: AST delta extraction was reused in the Factory codebase, while greenfield delivery `S9-006` ran with `delta_mode=false`.)* |
| **Small Generic Upgrade (S9)** | Multi-Customer Factory Improvement | `src/llm/factory.py` (reused provider abstraction, generically extended with dynamic Ollama `json_schema` structured output in `1562d06`) and `src/agents/customer_delivery_workflow.py` (`_resolve_task_override_block` for declarative `tasks:` maps + flat-KV implementation prompt) — reusable for all future Python customers. |
| **HarborFlow-Specific (S9)** | Customer 03 Adaptation | `config/projects/harborflow-03.yaml`, `config/projects/templates/harborflow_03_engine.py.tpl`, `tests/test_session_09_factory.py`, and product repo `client-03-harborflow` (`app.py`, `import_data.py`, `tests/test_harborflow_s9.py`, `docs/*`). |

- **Reasoned T9–T12 credit budget & bottleneck/risk analysis (`C4`):**
  - *Disclaimer:* Course credits are abstract effort units (`100` credits/human-hour, not euro prices or cash ROI).
  - **Planned Customer 03 Budget (`costs/cost-model.yaml` → `customer_project_03_budget_plan`):**
    - T9–T10 (`HF-V1` vertical slice + full UI/audit/PostgreSQL RC): `738.0` credits (`700.0` human + `30.0` agent + `8.0` CI)
    - T11 reserve (`CR-03` / `HF-V2` + controlled experiment): `325.0` credits (`300.0` human + `25.0` agent/CI)
    - T12 reserve (`CR-04` / sealed live partner challenge): `375.0` credits (`350.0` human + `25.0` agent/CI)
    - **Total T9–T12 customer budget:** `1,438.0` credits (plus `150.0` credits separate one-off Factory switch budget).
  - **Observed Bottlenecks & Key Risks:**
    1. *Small-model JSON reliability (`qwen3:4b`):* Caused 4 failed runs (`S9-001..004`, `14.03` agent credits) until generic dynamic `json_schema` (`1562d06`) eliminated BPE quote-nesting glitches; `S9-006` then succeeded in 1 iteration (`3.21` credits).
    2. *Contract alignment between human product shell and Factory template:* Required `3fb1679` and `c645cc3` after `S9-005`; mitigated going forward by pinning shared symbol contracts in `docs/` before scaffolding.
    3. *Human time-tracking gaps:* Three Session 9 human blocks lacked stopwatch timers and had to be recorded as `unknown`; enforce mandatory stopwatch logging per commit/review in T10–T12.
    4. *Domain risks for T10:* PostgreSQL restart persistence (`HF-AC09`), strict UTC timestamp validation, cross-customer isolation (`(customer_id, order_id)`), and inert rendering of untrusted `note` strings in the browser UI (`HF-AC07`).

---

## 6. Next steps (maximum three) (`D2`)

1. **Incorporate instructor FAQ responses on [`client-03-harborflow#1`](https://github.com/SebHau99/client-03-harborflow/issues/1):** Validate assumptions `A1`–`A6` against the instructor's answers before locking Session 10 requirements.
2. **Deliver Session 10 full RC (`HF-AC07`, `HF-AC08`, `HF-AC09`):** Add the small browser view (with XSS-safe rendering of untrusted `note` strings), complete human decision + append-only audit workflow (`POST /api/v1/decisions`, `GET /api/v1/audit`), and switch persistence to PostgreSQL with restart survival tests.
3. **Close human timing gaps & run controlled fault-injection gate for HarborFlow:** Record stopwatch-timed human effort for all Session 10 tasks in `costs/usage.csv` and execute a controlled HarborFlow fault-gate + recovery run before tagging the Session 10 Release Candidate.
