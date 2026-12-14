# Session 9 – Person B (Software Factory) Handover & Sync Guide (`harborflow-03`)

- **Branch:** `feat/s9-harborflow-factory` (`agentic_ai_haw_2627`)
- **Project ID / Default Task:** `harborflow-03` / `HF-S9-001` (`session: 9`, `HF-AC01`–`HF-AC06`)
- **Target Product Repo:** `../client-03-harborflow`
- **Agent Write Sandbox:** `allowed_write_prefixes: ["harborflow/"]` (target file: `harborflow/engine.py`)
- **Product QA Gate Target:** `tests/test_harborflow_s9.py`

---

## 1. Contract Between Person A (`client-03-harborflow`) and Person B (`harborflow/engine.py`)

When the Factory runs `HF-S9-001`, it writes **`harborflow/engine.py`** (pure Python stdlib, zero Factory/LLM runtime imports) exposing the following normative symbols:

| Symbol | Signature / Behavior |
|---|---|
| Constants | `RULE_VERSION = "HF-V1"`, `DEFAULT_ORDER_STATUS = "PLANNED"`, `WARNING_THRESHOLD_MINUTES = 30`, `CRITICAL_THRESHOLD_MINUTES = 90`, `WARNING_ACTION = "request_update"`, `CRITICAL_ACTION = "notify_customer"`, `TERMINAL_STATUSES_CSV = "DELIVERED,CANCELLED"`, `MAX_NOTE_LENGTH = 2000` |
| `parse_utc_timestamp(value)` | Strict UTC parser (`YYYY-MM-DDTHH:MM:SSZ`); rejects `+00:00`, invalid dates, non-strings |
| `load_orders_csv(csv_path)` | Reads `data/harborflow_orders.csv` without modifying the fixture |
| `load_events_jsonl(jsonl_path)` | Reads `data/carrier_events.jsonl` or `data/invalid_events.jsonl` without modifying the fixture |
| `evaluate_order_exception(order_state)` | Deterministic HF-V1 exception classification (`30 <= delay < 90` -> `warning`/`request_update`; `>= 90` -> `critical`/`notify_customer`; `DELIVERED`/`CANCELLED` -> `None`) |
| `HarborFlowStore(db_path=None)` | In-memory (`db_path=None`) or SQLite-persistent (`db_path="harborflow.db"`) store with:<br>• `import_orders(orders)` -> `{"accepted", "duplicates", "rejected"}`<br>• `import_events(events)` -> `{"accepted", "duplicates", "rejected"}` (enforces `(customer_id, order_id)` scoping, `unknown_order`, `duplicate_conflict`, `invalid_timestamp`, `invalid_status`, `invalid_record`, untrusted `note` data)<br>• `get_orders(customer_id)` -> `{"customer_id", "orders": [...]}` sorted by `order_id` with `(event_time, event_id)` max and `PLANNED` fallback<br>• `get_exceptions(customer_id)` -> `{"customer_id", "rule_version", "exceptions": [...]}` sorted by `order_id`<br>• `record_decision(customer_id=..., order_id=..., action=..., reviewer=..., decision=..., reason=...)` -> returns audit entry with `audit_id`, `recorded_at`, `external_notification_sent: False` (raises `DecisionValidationError` -> HTTP 422, `DecisionConflictError` -> HTTP 409)<br>• `get_audit(customer_id)` -> `{"customer_id", "decisions": [...]}` ordered by `audit_id` |

> **Important for Person A's Initial Commit:** Place a stub `harborflow/engine.py` containing `TODO_FACTORY_GENERATION` in the initial commit of `client-03-harborflow` so `tests/test_harborflow_s9.py` is demonstrably **RED** before the Factory run and **GREEN** after the agent generates the implementation.

---

## 2. Factory Reuse vs. HarborFlow-Specific Adaptation (`A1`, `C3`)

| Layer | Reusability Classification | Concrete Files |
|---|---|---|
| **Reused Unchanged from S1–S8** | 100% Generic Factory Core | `src/llm/factory.py`, `src/observability/tracing.py`, `src/agents/task_models.py`, `src/agents/dev_architect_agent.py`, `src/agents/qa_test_agent.py`, workspace sandbox (`validate_product_workspace_path`, `read_product_file_tool`, `write_product_file_tool`, `run_product_test_tool`), AST baseline extraction (`extract_verified_baseline_from_python_module`), AST pre-gate (`validate_python_module_pre_gate`), Pre-QA Short-Circuit, bounded retry graph, and `record_customer_human_review`. |
| **Small Generic Upgrade (S9)** | Generic Multi-Project Capability | `src/agents/customer_delivery_workflow.py`: added generic `_resolve_task_override_block` (`tasks:` mapping in any customer YAML), contract-driven `template_defaults`, and generic Python module prompt wording (zero customer-3 hardcoding). |
| **HarborFlow-Specific Config & Template** | Declarative Project 03 Adaptation | `config/projects/harborflow-03.yaml`, `config/projects/templates/harborflow_03_engine.py.tpl`, `tests/test_session_09_factory.py`, and `customer_project_03_budget_plan` in `costs/cost-model.yaml`. |

---

## 3. Sync Execution Checklist (Real Ollama Run + Review + Freeze)

Once Person A pushes the initial `client-03-harborflow` commit (and `feat/s9-harborflow-factory` is cleanly committed with `git status` clean):

1. **Verify pre-run RED state on `../client-03-harborflow`:**
   ```bash
   (cd ../client-03-harborflow && python -m pytest tests/test_harborflow_s9.py -q)
   ```
2. **Execute real Ollama `qwen3:4b` Factory run (`A2`):**
   ```bash
   LLM_PROVIDER=ollama LLM_MODEL=qwen3:4b .venv/bin/python -m src.agents.customer_delivery_workflow run \
     --project-id harborflow-03 \
     --product-repo ../client-03-harborflow \
     --task-id HF-S9-001 \
     --workflow-id WF-HARBORFLOW03-S9-001
   ```
3. **Verify clean patch applicability (`git apply --check`), independent product tests & public smoke test (`B1`–`B6`):**
   ```bash
   git -C ../client-03-harborflow diff --stat
   (cd ../client-03-harborflow && python -m pytest tests/test_harborflow_s9.py -v)
   # Start app in separate shell: uvicorn app:app --host 127.0.0.1 --port 8000
   HARBORFLOW_URL=http://127.0.0.1:8000 .venv/bin/python -m pytest "task sheets/session-09/03_TOOLS/public_blackbox" -q
   ```
4. **Commit product result in `../client-03-harborflow` and record named human gate review (`D1`):**
   ```bash
   .venv/bin/python -m src.agents.customer_delivery_workflow review \
     --report runs/harborflow-03/WF-HARBORFLOW03-S9-001/workflow-report.json \
     --reviewer saad \
     --decision approved \
     --tested-commit <ACTUAL_PRODUCT_COMMIT_SHA> \
     --rationale "Verified HF-V1 orders/events/exceptions against public_expected_HF_V1.json, invalid_events.jsonl cross-customer rejection, and public smoke test."
   ```
5. **Finalize `evidence/session-09.md` & `costs/usage.csv` (`C1`–`C4`, `D2`):**
   - Record all real human hours (measured timer, split by `Factory Switch & Adaptation`, `Customer Delivery`, `Human Review`, `Rework`), all real Ollama agent runs (including any failed attempts), and all GitHub Actions CI runs (including failures).
   - Link frozen Nordwerk (`84d5baf`), frozen HansePack (`c924d63` / `v1.1.0-hp-v2`), Factory commit, Product input/output commits, Run-ID, `review.json`, risks, and max 3 next steps for Session 10.
