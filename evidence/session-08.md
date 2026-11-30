# Session 8 Evidence – Customer Change `CR-02` (`HP-V2` Shipping Rule), Controlled `F-NEW` vs. `F-BASE` Experiment (`R-02`), Release Handover & T6–T8 Economic Balance (`quotation-02`)

- **Company / Factory Repository:** `HAW Agentic Software Factory` ([`agentic_ai_haw_2627`](https://github.com/mfadhilahm/agentic_ai_haw_2627))
- **Customer Project 02 Product Repository:** `HansePack Handelsgesellschaft` (`../client-02-quotation`, GitHub: [`client-02-quotation`](https://github.com/minhnyn/client-02-quotation))
- **Frozen Customer Project 01 Repository:** `Nordwerk Industrie-Service` (`../client-01-website`, GitHub: [`client-01-website`](https://github.com/mfadhilahm/client-01-website), unchanged at Session 5 final release [`84d5baf9fcfebd9b1c4772e63fcd6b92d70fc53f`](https://github.com/mfadhilahm/client-01-website/commit/84d5baf9fcfebd9b1c4772e63fcd6b92d70fc53f) / `v1.0.0-s5-rc`, `10/10` tests pass in `0.019s`)
- **Project ID / Session 8 Task IDs:** `quotation-02` / `HP-S8-CR02` (`CR-02` $\rightarrow$ **`HP-V2`** release `v1.1.0-hp-v2`), `R-02` (controlled `F-NEW` vs. `F-BASE` experiment on isolated `HP-V1` `Q-BASE`)
- **Versioned Change & Handover Specifications:**
  - Change Issue #3 & Impact Analysis (`Q06`, `Q10`, `Q11`): [`../client-02-quotation/docs/issue-03-session-08-cr02.md`](../../client-02-quotation/docs/issue-03-session-08-cr02.md)
  - Release Handover & Human Review Protocol (`HP-AC08`, `HP-AC09`): [`../client-02-quotation/docs/release-s8-handover.md`](../../client-02-quotation/docs/release-s8-handover.md)
- **Session:** Termin 8 (`2026-11-30`)
- **Team Members (Accountable Humans, Team Size = 6):** `yaw`, `saad`, `felix`, `minh`, `mirko`, `muhammad`

---

## Executive Summary & Version Matrix (`A1`–`A4`, `B4`–`B6`, `C1`, `D1`, `D2`)

| Reference Role | Repository | Commit SHA / Published Tag | Verification & Gate Status |
|---|---|---|---|
| **Frozen Nordwerk Product (`S5 Final`)** | `client-01-website` | `84d5baf9fcfebd9b1c4772e63fcd6b92d70fc53f` (`v1.0.0-s5-rc`) | Clean working tree (`git status --porcelain` empty); `10/10` S3–S5 tests pass (`0.019s`, German & English pages intact). |
| **`F-BASE` (Session 7 Factory Baseline)** | `agentic_ai_haw_2627` | `4d17878e406af7c4979f86f7387b081a2d449409` (`tag: F-BASE`) | Baseline Factory prior to Session 8 intervention (`R-02-BASELINE-002` reference). |
| **`F-NEW` (Session 8 Improved Factory)** | `agentic_ai_haw_2627` | `58e55bb57c4c52d6d1f82de02b218cc83871d21b` (`tag: F-NEW`, `factory_commit_clean: true`, `workflow_code_sha256: 0f91dfb2...`) | Adds **AST-based Python baseline extraction & delta-key merging** (`extract_verified_baseline_from_python_module`), deterministic export pre-gate check, and `s8_cr02_task` (`HP-V2`). Full Factory suite passes (`150 passed, 2 skipped` locally; green GitHub CI). |
| **`Q-BASE` (Historical `HP-V1` Candidate)** | `client-02-quotation` | `5c71731773f218a9cb1ad7d38368117bd2cd49ed` (`tag: Q-BASE`) | Preserved permanently on Git; used as the **identical isolated input** for both `R-02-BASELINE-002` (`F-BASE`) and `R-02-FNEW-001/002` (`F-NEW`). |
| **CR-02 Input Commit (`feat/s8-cr02-hp-v2`)** | `client-02-quotation` | `6f222c1c...` $\rightarrow$ `932a3e7acbfc9f00b7b3531a6fde04e375987c5f` | Added `docs/issue-03-session-08-cr02.md`, dynamic `RULE_VERSION` UI in `app.py`, `tests/test_quotation_s8.py`, and (`932a3e7`) dynamic CLI `--rule-version` default in `main.py` after `WF-QUOTATION02-S8-CR02` QA gate caught the hardcoded `"HP-V1"` default. |
| **`HP-V2` Product Release (`v1.1.0-hp-v2`)** | `client-02-quotation` | **`0779e773e2cbc64fcaa152e6938dffe6ef2669ca`** (`tag: v1.1.0-hp-v2` on `main`) | Delivered by **`WF-QUOTATION02-S8-CR02-002`** (`quotation/calculator.py` `SHA-256: f89596bf...`, `HP-V2`: `1500` ct `< 40000` ct, `0` ct `>= 40000` ct). Passes `6/6` tests (`56` subtests) in fresh checkout without Factory ([`evidence/session-08/product-pytest.txt`](session-08/product-pytest.txt)). **Technical Gate: `approved` (`saad`).** |
| **Customer Acceptance Status** | `client-02-quotation` | **`pending_customer_acceptance`** | Strictly distinguished from internal technical approval (`approved`); awaits instructor decision as customer. |

---

## 1. Customer Change Delivery `CR-02` (`HP-V2`) & Regression Gate (`A1`–`A3`, `B1`–`B6`, `D1`, `L8.1`, `L8.2`)

### 1.1 Impact Analysis & Mandatory Review Cases (`Q06`, `Q10`, `Q11`, `Q12`)
Documented in [`../client-02-quotation/docs/issue-03-session-08-cr02.md`](../../client-02-quotation/docs/issue-03-session-08-cr02.md) and verified in [`../client-02-quotation/tests/test_quotation_s8.py`](../../client-02-quotation/tests/test_quotation_s8.py) against unchanged customer fixtures (`HansePack_Katalog.json` `70f0e1a7...`, `HansePack_Referenzfaelle.json` `7deb994e...`):
- **`Q06` (`HP-BOX × 200` — Discount Before Shipping Threshold):** List amount `50000` ct, 10% discount `5000` ct $\rightarrow$ `goods_net_cents = 45000 >= 40000` $\rightarrow$ **`shipping_cents = 0`**, **`total_cents = 45000`** (was `1200` / `46200` under `HP-V1`).
- **`Q10` (`HP-FILM × 32` — Exact Inclusive Threshold):** `goods_net_cents = 40000 == 40000` $\rightarrow$ **`shipping_cents = 0`**, **`total_cents = 40000`** (was `1200` / `41200` under `HP-V1`).
- **`Q11` (`HP-FILM × 31` — Immediately Below Threshold):** `goods_net_cents = 38750 < 40000` $\rightarrow$ **`shipping_cents = 1500`**, **`total_cents = 40250`** (was `1200` / `39950` under `HP-V1`).
- **`Q12` (Multi-Line Web UI & JSON Download Review):** `HP-BOX × 50` + `HP-TAPE × 10` $\rightarrow$ `goods_net_cents = 15875`, **`shipping_cents = 1500`**, **`total_cents = 17375`**, `rule_version: "HP-V2"`, visible net course notice, zero `calculation_note` leakage (`CALCULATION_NOTE is None`).
- **Unchanged Rules Preserved (`B2`):** All 14 cases `Q01`–`Q14` keep identical line amounts, `0%`/`5%`/`10%` discounts, and `Decimal` `ROUND_HALF_UP` rounding (`Q04`, `Q13`, `Q14`); all 10 invalid cases `E01`–`E10` continue to raise `QuotationValidationError` in Python (`HTTP 400` in Web API).

### 1.2 Real Multi-Agent Execution & Genuine Quality Gate Blocking (`WF-QUOTATION02-S8-CR02` $\rightarrow$ `WF-QUOTATION02-S8-CR02-002`)
1. **Run 1 (`WF-QUOTATION02-S8-CR02`, blocked at QA gate — real cross-file bug caught!):**
   - Executed on `F-NEW` (`58e55bb`, `Ollama qwen3:4b@359d7dd4bcda`) against `client-02-quotation` `6f222c1`.
   - `software_architect` (`c32f5b42`) extracted the exact 3 delta keys (`["rule_version", "free_shipping_threshold_cents", "shipping_fee_cents"]`); `backend_api_engineer` (`ef147ad6`) updated `quotation/calculator.py` to `HP-V2` (`delta_mode: true`, `123` output tokens).
   - **`qa_test_engineer` (`b09fd693`, `eae34b2f`) caught a real bug outside the `quotation/` write sandbox:** `main.py` still hardcoded `--rule-version default="HP-V1"`, failing CLI `HP-V2` checks in `tests/test_quotation_s8.py` (`pytest_exit_code = 1`).
   - **Gate Consequence (`A3`, `D1`):** Workflow escalated to **`escalate_to_human`** (`5.4102` credits, `29.0712s`, `5` calls); `felix` recorded `decision: "changes_requested"` in [`runs/quotation-02/WF-QUOTATION02-S8-CR02/review.json`](../runs/quotation-02/WF-QUOTATION02-S8-CR02/review.json).
   - **Documented Human Intervention (`A2`):** `mirko` bound `main.py` `--rule-version` dynamically to `RULE_VERSION` (`client-02-quotation` commit `932a3e7`) and reset `quotation/calculator.py` for a clean Factory re-run.
2. **Run 2 (`WF-QUOTATION02-S8-CR02-002`, passed & approved $\rightarrow$ `v1.1.0-hp-v2` `0779e77`):**

| Step | Run ID | Agent (`Role`) | Human | Tool | Output / Metrics | Duration (s) | In / Out Tokens | Credits |
|---:|---|---|---|---|---|---:|---:|---:|
| **1** | `29f3b856-37a5-4d46-b2b4-bae34c8ab1ae` | `dev_architect_agent` (`software_architect`) | `minh` | `read_product_file_tool` | `delta_keys: ["rule_version", "free_shipping_threshold_cents", "shipping_fee_cents"]` | `9.6652` | `804` / `134` | `1.1181` |
| **2** | `7db86efc-bdfc-48dc-80d9-86bc1faf8482` | `dev_architect_agent` (`backend_api_engineer`) | `mirko` | `write_product_file_tool` | `quotation/calculator.py` (`f89596bf...`, `delta_mode: true`, `pre_gate: true`) | `4.4586` | `256` / `123` | `1.0546` |
| **3** | `e5781ca1-aa5f-4b03-8747-33ab8e787110` | `qa-test-agent` (`qa_test_engineer`) | `felix` | `run_product_test_tool` | `tests/test_quotation_s8.py` **PASSED (`6/6` tests, `56` subtests, `exit_code: 0`)** | `5.5099` | `403` / `93` | `1.0669` |
| **Total** | **3 calls (`iterations_used: 1`)** | **Ollama `qwen3:4b@359d7dd4bcda`** | **`saad` (Approver)** | **3 distinct tools** | **`pending_approval` $\rightarrow$ `decision: "approved"` (`v1.1.0-hp-v2` `0779e77`)** | **`19.6337`** | **`1463` / `350`** | **`3.2396`** |

- **Artifacts:** [`manifest.json`](../runs/quotation-02/WF-QUOTATION02-S8-CR02-002/manifest.json), [`workflow-report.json`](../runs/quotation-02/WF-QUOTATION02-S8-CR02-002/workflow-report.json), [`trace.jsonl`](../runs/quotation-02/WF-QUOTATION02-S8-CR02-002/trace.jsonl), [`changes.patch`](../runs/quotation-02/WF-QUOTATION02-S8-CR02-002/changes.patch) (`git apply --check` passed on `932a3e7`), [`review.json`](../runs/quotation-02/WF-QUOTATION02-S8-CR02-002/review.json).
- **Fresh Checkout Verification (`B4`):** Cloned `v1.1.0-hp-v2` (`0779e77`) into an isolated temporary directory without the Factory: `pytest tests/test_quotation_s8.py -v` passed **`6 passed, 56 subtests passed in 0.51s`** and standalone CLI confirmed `Q06=45000`, `Q10=40000`, `Q11=40250` ([`evidence/session-08/product-pytest.txt`](session-08/product-pytest.txt)).

---

## 2. Controlled Factory Experiment: `F-BASE` vs. `F-NEW` on `R-02` (`A4`, `C1`–`C3`, `L8.3`)

### 2.1 Controlled Setup & Named Intervention (`F-NEW` `58e55bb`)
- **Identical Conditions (`C1`):** Both variants executed `R-02` (*add `"calculation_note": "Net amounts; shipping shown separately."` to exported JSON*) on **fresh, isolated clones of the exact same `HP-V1` `Q-BASE` (`5c71731773f218a9cb1ad7d38368117bd2cd49ed`)** — never on the new `HP-V2` code — with identical `Ollama qwen3:4b@359d7dd4bcda` (`temperature=0.0`, `reasoning=false`, `json_mode=true`, `min_output_tokens=1024`), identical independent acceptance test (`tests/verify_r02_baseline.py`, verified **RED** `exit_code=1` before every run and **GREEN** `exit_code=0` after), zero solution carryover, and zero merges into `client-02-quotation` `main`.
- **Single Targeted Intervention (`F-NEW` `58e55bb`, tested in [`tests/test_session_08_factory.py`](../tests/test_session_08_factory.py)):**
  1. Added AST-based Python baseline extraction & delta-key merging (`extract_verified_baseline_from_python_module`) in [`src/agents/customer_delivery_workflow.py`](../src/agents/customer_delivery_workflow.py), so `architect_node` identifies only changed/added keys (`delta_keys = ["calculation_note"]` for `R-02`, `1` key instead of `15`) and `implementation_node` prompts only for those delta keys + `"summary"`, rejecting omissions without silent fallback.
  2. Added a deterministic export-contract AST check inside `validate_python_module_pre_gate`.
  - **One-Off Improvement Cost (Accounted Separately):** `0.50` person-hours = **`50.0` human credits** (`muhammad` `0.35 h`, `minh` `0.15 h`).

### 2.2 Raw Measurement Comparison (`F-BASE` vs. `F-NEW`, $n=2$ After Runs) (`C2`)

| Metric | **`F-BASE` (`4d17878`)**<br>[`R-02-BASELINE-002`](../runs/quotation-02/R-02-BASELINE-002/manifest.json) | **`F-NEW` (`58e55bb`) Run 1**<br>[`R-02-FNEW-001`](../runs/quotation-02/R-02-FNEW-001/manifest.json) | **`F-NEW` (`58e55bb`) Run 2**<br>[`R-02-FNEW-002`](../runs/quotation-02/R-02-FNEW-002/manifest.json) | Observed Change (`F-NEW` Mean vs. `F-BASE`) |
|---|---:|---:|---:|---|
| **Pre-Run `verify_r02_baseline.py`** | RED (`exit_code=1`) | RED (`exit_code=1`) | RED (`exit_code=1`) | Identical independent gate |
| **Post-Run Quality & Regressions** | **GREEN** (`13/13`, `116` subtests, `0` regr.) | **GREEN** (`13/13`, `116` subtests, `0` regr.) | **GREEN** (`13/13`, `116` subtests, `0` regr.) | `100%` pass rate maintained |
| **Patch Valid (`git apply --check`)** | Passed (`11` lines LF) | Passed (`11` lines LF) | Passed (`11` lines LF) | Byte-identical `calculator-r02.py` (`c549d980...`) |
| **Delta Mode / Keys Prompted** | `false` (`15` keys) | **`true` (`1` key: `calculation_note`)** | **`true` (`1` key: `calculation_note`)** | **`-93.3%` required JSON keys** |
| **Impl Output Tokens (`backend_api_engineer`)** | `356` | **`80`** | **`80`** | **`-77.5%`** *(exceeded $\ge 50\%$ target)* |
| **Impl Duration (`backend_api_engineer`)** | `7.7500 s` | **`3.8261 s`** | **`3.7793 s`** | **`-50.9%` mean (`3.8027 s`)** |
| **Total Input / Output Tokens (3 Steps)** | `1761` / `517` | `1314` / `242` | `1314` / `227` | **`-25.4%` in / `-54.6%` out** |
| **Total Workflow Duration (3 Steps)** | `17.2044 s` | `18.2032 s` *(cold model load in step 1)* | **`12.8438 s`** *(warm)* | `-25.3%` warm (`-9.8%` mean `15.52 s`) |
| **Agent Credits (3 Calls)** | `3.2280` | `3.2181` | **`3.1638`** | `-0.0371` mean (`-1.15%`, dominated by `3.0` fixed call base) |
| **Human Review / Manual Code Edits** | `0.15 h` (`15.0` cr) / `0` edits | `0.10 h` (`10.0` cr) / `0` edits | `0.10 h` (`10.0` cr) / `0` edits | Zero manual edits in all runs |

### 2.3 Honest Interpretation & Decision (`C3`)
- **What Changed & Why:** Moving Python modules onto AST baseline extraction + delta-key merging cut `implementation_node` output tokens by **`77.5%`** (`356` $\rightarrow$ `80`) and implementation latency by **`50.9%`** (`7.75s` $\rightarrow$ `3.80s`) with zero regressions, and immediately proved useful on `CR-02` as well (`delta_keys = 3`, `123` output tokens).
- **Sample-Size & Cost Caveats:** With $n=1$ baseline run (`R-02-BASELINE-002`, plus historical `R-02-BASELINE-001`) and $n=2$ `F-NEW` runs on a single small task (`R-02`), this is a **preliminary observation**, not a proof of general superiority. Economically, because each LLM call carries a fixed `1.0` credit base (`3.0` credits per 3-step run), direct agent credit savings are small (`~0.04` credits/run) and do **not** amortize the separate `50.0`-credit one-off development cost within 1–2 runs. The real justification is **reliability and token headroom on small local models (`qwen3:4b`)** (lower risk of omitted keys or timeout retries on incremental change requests).
- **Decision:** **Retain (`Beibehalten`)** `F-NEW` for incremental Python changes, keeping strict no-fallback validation on missing delta keys and placeholder files.

---

## 3. Complete T6–T8 Cost Balance & Reuse Evaluation (`C4`, `L8.4`)

All usage entries are recorded exclusively per person and activity without double-counting in [`costs/usage.csv`](../costs/usage.csv) and [`costs/cost-model.yaml`](../costs/cost-model.yaml) at official course rates.

### 3.1 Full Session 6–8 Project 02 (HansePack) Budget vs. Actual Table

| Cost Category | Planned Budget (S6–S8) | S6 (`16.11.`) | S7 (`23.11.` + `30.11.` Fix) | S8 (`30.11.`) | **S6–S8 Cumulative Actual** | Variance & Explanation |
|---|---:|---:|---:|---:|---:|---|
| **Customer Human Effort** *(Delivery + Review + Rework)* | `900.0000` *(600 S6/7 + 300 S8)* | `175.0000` *(1.75 h)* | `320.0000` *(3.20 h)* | `195.0000` *(1.95 h: 1.25 del + 0.15 rew + 0.55 rev)* | **`690.0000`** *(6.90 h)* | **`-210.0000` (`-23.3%` under plan):** Includes `0.15 h` `main.py` rework and `0.20 h` `R-02-FNEW` review. |
| **Multi-Agent Workflow Runs** *(All incl. Failures & Experiments)* | `35.0000` *(25 S6/7 + ~10 S8)* | `12.3969` *(2 wf, 7 calls)* | `24.0220` *(7 wf, 21 calls)* | `15.0317` *(4 wf, 14 calls: `8.6498` CR-02 + `6.3819` R-02)* | **`51.4506`** *(13 wf, 42 calls)* | **`+16.4506` over sub-plan:** Includes all failed/blocked runs (`S6-001`, `FAULT-001/002`, aborted CRLF probe, blocked `S8-CR02`) + 4 `R-02` runs (`S6` untraced probes remain `unknown`). |
| **GitHub Actions CI Runs** *(All incl. Failures)* | `11.0000` *(6 S6/7 + ~5 S8)* | `3.0000` *(3 runs)* | `8.0000` *(7 runs 23.11. [5 fail] + 1 run 30.11.)* | `1.0000` *(1 green run 30.11.)* | **`12.0000`** *(12 runs)* | **`+1.0000` over sub-plan:** Reflects all 5 failed Nov 23 CI runs transparently. |
| **Customer & Reserve Total (S6–S8)** | **`946.0000`** *(631 + 315)* | **`190.3969`** *(partial)* | **`352.0220`** | **`211.0317`** *(vs. 315 reserve)* | **`753.4506`** *(known partial)* | **`-192.5494` (`20.4%` under `946.0` customer budget; S8 used `67.0%` of `315.0` reserve).** |
| **Separate Factory Switch & Improvements (Human)** | **`150.0000`** *(1.50 h initial)* | `75.0000` *(0.75 h)* | `100.0000` *(0.75 h S7 + 0.25 h CI/patch fix)* | `50.0000` *(0.50 h one-off `F-NEW`)* | **`225.0000`** *(2.25 h)* | **`+75.0000` (`+0.75 h` over initial switch estimate):** Separates one-off Factory hardening & `F-NEW` from customer delivery. |
| **Combined Project 02 Total (Known)** | **`1096.0000`** | `265.3969` *(partial)* | `452.0220` | `261.0317` | **`978.4506`** *(known partial)* | Credits are abstract course units (not EUR); small sample/team size ($N=6$). |

### 3.2 Three Mandatory Reuse & Third-Customer Questions (`C4`, `L8.4`)
1. **Welche Fähigkeit aus Nordwerk wurde tatsächlich wiederverwendet?**
   - Die gesamte zentrale LangGraph-Pipeline in [`src/agents/customer_delivery_workflow.py`](../src/agents/customer_delivery_workflow.py) (`software_architect` $\rightarrow$ `backend_api_engineer` $\rightarrow$ `qa_test_engineer`), die deklarative Projektkonfiguration (`config/projects/website-01.yaml` & `config/projects/quotation-02.yaml`), die Pfad-Sandbox (`allowed_write_prefixes`), begrenzte Korrekturschleifen, das blockierende Quality Gate (`escalate_to_human` vs. `pending_approval`), separate Human-Review-Signatur (`record_customer_human_review`), `src/llm/factory.py` sowie JSONL-Tracing/Manifest-/Patch-Erzeugung. Alle 13 HansePack-Workflowläufe in S6–S8 nutzten diese Fähigkeiten unverändert, ohne `client-01-website` (`84d5baf`, `10/10` Tests) anzutasten.
2. **Welcher Aufwand blieb kundenspezifisch?**
   - Kunden-Issues & Auswirkungsanalysen (`issue-01/02/03`), unveränderliche JSON-Fixtures (`HansePack_Katalog.json`, `HansePack_Referenzfaelle.json`), Produkthülle & UI (`main.py`, `app.py`, `requirements.txt`, `README.md`), unabhängige Produkt-Testsuiten (`tests/test_quotation_s6/s7/s8.py`), das Projekttemplate (`config/projects/templates/quotation_02_calculator.py.tpl`) sowie manuelle UI-/Export- und Fresh-Checkout-Reviews (`690.0` Credits kundenspezifische Menschenzeit gegenüber `225.0` Credits Factory-Switch/-Verbesserung).
3. **Welche Factory-Investition würden wir für einen dritten Kunden beibehalten?**
   - **Beibehalten:** (a) Deklarative `config/projects/*.yaml` + strenge Pfad-Sandbox (`allowed_write_prefixes`), die echte Multi-Kunden-Isolation garantiert; (b) unabhängige externe Produkttests am blockierenden Quality Gate + Pre-QA-Short-Circuit (fingen sowohl den injizierten Rabattfehler `FAULT-001/002` als auch den realen `main.py`-Fehler in `WF-QUOTATION02-S8-CR02` zuverlässig ab); (c) ungekürzte LF-Patch-Erzeugung (`git apply --check`) und Python-AST-Delta-Extraktion (`F-NEW`) für zuverlässige inkrementelle Änderungen auf kleinen lokalen Modellen.
   - **Methodische Grenze:** Nordwerk (statische Website) und HansePack (Python-Rechenlogik + FastAPI-UI) sind unterschiedliche Produkte und werden bewusst **nicht** als direkter Vorher/Nachher-Benchmark verglichen.

---

## 4. Closure & Open Work (`D2`)

1. **External Customer Acceptance (`pending_customer_acceptance`):** Live demo and formal customer acceptance decision by the course instructor on `client-02-quotation` tag `v1.1.0-hp-v2` (`0779e77`).
2. **Optional Multi-File Sandbox Support (Post-Course):** Today `main.py` lies outside `allowed_write_prefixes: ["quotation/"]`, so the CLI default fix (`932a3e7`) required a documented human commit; for a third customer, explicitly scoping CLI/API entrypoints or keeping them human-owned remains a deliberate governance choice.
3. **Final Test Evidence Stored:** Full Factory pytest output (`150 passed, 2 skipped` locally, CI green on `main`) in [`evidence/session-08/pytest.txt`](session-08/pytest.txt) / [`pytest.xml`](session-08/pytest.xml) and fresh-checkout `HP-V2` product check in [`evidence/session-08/product-pytest.txt`](session-08/product-pytest.txt).
