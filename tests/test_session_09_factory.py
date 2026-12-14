"""Session 9 Factory unit tests verifying:
1. Third-Customer Project Switch & Coexistence (A1, L9.1):
   - harborflow-03 loads cleanly alongside website-01 and quotation-02 via config/projects/harborflow-03.yaml
     with distinct repo paths, write prefixes, target files, test targets, and generic task overrides
     (HF-S9-001, HF-S9-FAULT-001).
2. Strict 3-Customer Isolation & Sandbox Boundaries (A3, L9.3):
   - Executing a HarborFlow workflow run never modifies any Nordwerk (client-01-website S5 bilingual) or
     HansePack (client-02-quotation S8 HP-V2) file, both earlier products' tests still pass, and the
     workspace sandbox rejects cross-repo escapes, fixture/test writes, .env, and .git access.
3. End-to-End HarborFlow HF-V1 Vertical Slice & Contract Verification (A2, B1..B6, L9.2):
   - Architect -> Implementation -> QA delivers harborflow/engine.py matching 100% of unchanged customer
     fixtures (harborflow_orders.csv, carrier_events.jsonl, public_expected_HF_V1.json, SHA256SUMS.json)
     and rejecting all 10 records in invalid_events.jsonl (including cross-customer EV-BAD-004 unknown_order,
     strict UTC +00:00 rejection, untrusted note types, and duplicate_conflict).
4. Effective Quality Gate Blocking & No-Fallback Pre-QA Short-Circuit (A4, L9.3):
   - Controlled fault HF-S9-FAULT-001 (warning threshold 45 instead of 30) fails independent business tests,
     sets human_gate_status='escalate_to_human', blocks human approval, and supports explicit rejection.
   - Missing LLM rule keys fail without fallback and short-circuit before QA (0 QA LLM calls).
5. T9-T12 Budget & Risk Plan Integrity (C4, L9.4):
   - costs/cost-model.yaml records customer_project_03_budget_plan with separate Factory switch budget
     and explicit non-euro credit disclaimer without altering S6-S8 accounting.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from pathlib import Path

import pytest
import yaml
from langchain_core.messages import AIMessage

from src.agents.customer_delivery_workflow import (
    HANSEPACK_S8_CR02_REQUIRED_RULES,
    build_task_from_project_config,
    load_project_config,
    record_customer_human_review,
    render_python_module_from_contract,
    run_customer_delivery_workflow,
    run_product_test_tool,
    validate_product_workspace_path,
    validate_python_module_pre_gate,
    write_product_file_tool,
)
from src.agents.task_models import (
    CustomerDeliveryTask,
    ProductHandoverPayload,
    QAHandoverPayload,
)
from tests.test_session_06_factory import _create_s6_temp_nordwerk_checkout
from tests.test_session_08_factory import _seed_qbase_and_s8_tests

REPO_ROOT = Path(__file__).resolve().parents[1]
S9_DATA_DIR = REPO_ROOT / "task sheets" / "session-09" / "01_STUDENTS" / "data"

HARBORFLOW_S9_REQUIRED_RULES: dict[str, str] = {
    "rule_version": "HF-V1",
    "default_order_status": "PLANNED",
    "warning_threshold_minutes": "30",
    "critical_threshold_minutes": "90",
    "warning_action": "request_update",
    "critical_action": "notify_customer",
    "terminal_statuses": "DELIVERED,CANCELLED",
    "max_note_length": "2000",
}


def _snapshot_tree_hashes(root: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            rel = p.relative_to(root).as_posix()
            hashes[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return hashes


def _create_s9_temp_harborflow_checkout(
    tmp_path: Path, dirname: str = "client-03-harborflow"
) -> Path:
    """Create an isolated temporary HarborFlow checkout with unchanged S9 fixtures, FastAPI app, and tests."""
    product_dir = tmp_path / dirname
    (product_dir / "data").mkdir(parents=True, exist_ok=True)
    (product_dir / "docs").mkdir(parents=True, exist_ok=True)
    (product_dir / "harborflow").mkdir(parents=True, exist_ok=True)
    (product_dir / "tests").mkdir(parents=True, exist_ok=True)

    for fixture_name in (
        "DATA_DICTIONARY.md",
        "SHA256SUMS.json",
        "carrier_events.jsonl",
        "customers.json",
        "harborflow_orders.csv",
        "invalid_events.jsonl",
        "public_expected_HF_V1.json",
    ):
        raw_bytes = (S9_DATA_DIR / fixture_name).read_bytes()
        if fixture_name != "harborflow_orders.csv":
            raw_bytes = raw_bytes.replace(b"\r\n", b"\n")
        (product_dir / "data" / fixture_name).write_bytes(raw_bytes)

    (product_dir / "pytest.ini").write_text(
        "[pytest]\npythonpath = .\ntestpaths = tests\n",
        encoding="utf-8",
    )
    (product_dir / "docs" / "issue-01-session-09.md").write_text(
        "# Issue #1: [HF-S9-001] HarborFlow Session 9 Vertical Slice (HF-V1)\n"
        "Scope: HF-AC01..HF-AC06.\n",
        encoding="utf-8",
    )
    (product_dir / "docs" / "adr-01-vertical-slice.md").write_text(
        "# ADR-01: HarborFlow Vertical Slice Architecture\n"
        "CSV -> orders, JSONL -> events, uniqueness (customer_id, id), chronological (event_time, event_id).\n",
        encoding="utf-8",
    )
    (product_dir / "harborflow" / "__init__.py").write_text(
        '"""HarborFlow exception management package."""\n',
        encoding="utf-8",
    )
    (product_dir / "harborflow" / "engine.py").write_text(
        '"""TODO_FACTORY_GENERATION"""\n\n'
        "class DecisionValidationError(ValueError):\n"
        "    pass\n\n"
        "class DecisionConflictError(RuntimeError):\n"
        "    pass\n\n"
        "class HarborFlowStore:\n"
        "    def __init__(self, db_path=None):\n"
        "        raise NotImplementedError('TODO_FACTORY_GENERATION')\n\n"
        "def parse_utc_timestamp(value):\n"
        "    raise NotImplementedError('TODO_FACTORY_GENERATION')\n\n"
        "def load_orders_csv(csv_path):\n"
        "    raise NotImplementedError('TODO_FACTORY_GENERATION')\n\n"
        "def load_events_jsonl(jsonl_path):\n"
        "    raise NotImplementedError('TODO_FACTORY_GENERATION')\n\n"
        "def evaluate_order_exception(order_state):\n"
        "    raise NotImplementedError('TODO_FACTORY_GENERATION')\n",
        encoding="utf-8",
    )

    # Normative FastAPI wrapper matching contracts/API_CONTRACT.md
    (product_dir / "app.py").write_text(
        "from __future__ import annotations\n"
        "from typing import Any\n"
        "from fastapi import FastAPI, HTTPException, Query\n"
        "from harborflow import engine\n\n"
        "def create_app(db_path=None) -> FastAPI:\n"
        "    store = engine.HarborFlowStore(db_path=db_path)\n"
        "    api = FastAPI(title='HarborFlow Exception Management')\n\n"
        "    @api.get('/health')\n"
        "    def health() -> dict[str, Any]:\n"
        "        return {'status': 'ok', 'rule_version': engine.RULE_VERSION}\n\n"
        "    @api.post('/api/v1/import/orders')\n"
        "    def import_orders(payload: dict[str, Any]) -> dict[str, Any]:\n"
        "        if 'orders' not in payload or not isinstance(payload['orders'], list):\n"
        "            raise HTTPException(status_code=422, detail='Missing or invalid orders list')\n"
        "        return store.import_orders(payload['orders'])\n\n"
        "    @api.post('/api/v1/import/events')\n"
        "    def import_events(payload: dict[str, Any]) -> dict[str, Any]:\n"
        "        if 'events' not in payload or not isinstance(payload['events'], list):\n"
        "            raise HTTPException(status_code=422, detail='Missing or invalid events list')\n"
        "        return store.import_events(payload['events'])\n\n"
        "    @api.get('/api/v1/orders')\n"
        "    def get_orders(customer_id: str = Query(..., min_length=1)) -> dict[str, Any]:\n"
        "        return store.get_orders(customer_id)\n\n"
        "    @api.get('/api/v1/exceptions')\n"
        "    def get_exceptions(customer_id: str = Query(..., min_length=1)) -> dict[str, Any]:\n"
        "        return store.get_exceptions(customer_id)\n\n"
        "    @api.post('/api/v1/decisions')\n"
        "    def post_decision(payload: dict[str, Any]) -> dict[str, Any]:\n"
        "        try:\n"
        "            return store.record_decision(\n"
        "                customer_id=payload.get('customer_id'),\n"
        "                order_id=payload.get('order_id'),\n"
        "                action=payload.get('action'),\n"
        "                reviewer=payload.get('reviewer'),\n"
        "                decision=payload.get('decision'),\n"
        "                reason=payload.get('reason'),\n"
        "            )\n"
        "        except engine.DecisionValidationError as exc:\n"
        "            raise HTTPException(status_code=422, detail=str(exc)) from exc\n"
        "        except engine.DecisionConflictError as exc:\n"
        "            raise HTTPException(status_code=409, detail=str(exc)) from exc\n\n"
        "    @api.get('/api/v1/audit')\n"
        "    def get_audit(customer_id: str = Query(..., min_length=1)) -> dict[str, Any]:\n"
        "        return store.get_audit(customer_id)\n\n"
        "    api.state.store = store\n"
        "    return api\n",
        encoding="utf-8",
    )

    # Independent business & contract test suite against unchanged customer fixtures
    (product_dir / "tests" / "test_harborflow_s9.py").write_text(
        "import hashlib\n"
        "import json\n"
        "from pathlib import Path\n"
        "from fastapi.testclient import TestClient\n"
        "from app import create_app\n"
        "from harborflow.engine import load_events_jsonl, load_orders_csv\n\n"
        "REPO_ROOT = Path(__file__).resolve().parents[1]\n"
        "DATA_DIR = REPO_ROOT / 'data'\n\n"
        "def test_fixture_sha256_integrity():\n"
        "    sums = json.loads((DATA_DIR / 'SHA256SUMS.json').read_text(encoding='utf-8'))\n"
        "    for fname, meta in sums.items():\n"
        "        raw = (DATA_DIR / fname).read_bytes()\n"
        "        assert hashlib.sha256(raw).hexdigest() == meta['sha256'], fname\n\n"
        "def test_full_hf_v1_vertical_slice_matches_public_expected_and_rejects_invalid_events():\n"
        "    client = TestClient(create_app())\n"
        "    h = client.get('/health')\n"
        "    assert h.status_code == 200 and h.json() == {'status': 'ok', 'rule_version': 'HF-V1'}\n\n"
        "    orders = load_orders_csv(DATA_DIR / 'harborflow_orders.csv')\n"
        "    assert len(orders) == 30\n"
        "    ord_resp = client.post('/api/v1/import/orders', json={'orders': orders})\n"
        "    assert ord_resp.status_code == 200\n"
        "    assert ord_resp.json() == {'accepted': 30, 'duplicates': 0, 'rejected': []}\n\n"
        "    events = load_events_jsonl(DATA_DIR / 'carrier_events.jsonl')\n"
        "    assert len(events) == 35\n"
        "    ev_resp = client.post('/api/v1/import/events', json={'events': events})\n"
        "    assert ev_resp.status_code == 200\n"
        "    assert ev_resp.json() == {'accepted': 32, 'duplicates': 3, 'rejected': []}\n\n"
        "    expected = json.loads((DATA_DIR / 'public_expected_HF_V1.json').read_text(encoding='utf-8'))\n"
        "    for cust_id, cust_exp in expected['by_customer'].items():\n"
        "        got_orders = client.get('/api/v1/orders', params={'customer_id': cust_id})\n"
        "        assert got_orders.status_code == 200\n"
        "        assert got_orders.json() == {'customer_id': cust_id, 'orders': cust_exp['orders']}, cust_id\n\n"
        "        got_exc = client.get('/api/v1/exceptions', params={'customer_id': cust_id})\n"
        "        assert got_exc.status_code == 200\n"
        "        assert got_exc.json() == {\n"
        "            'customer_id': cust_id,\n"
        "            'rule_version': 'HF-V1',\n"
        "            'exceptions': cust_exp['exceptions'],\n"
        "        }, cust_id\n\n"
        "    # Verify all 10 invalid events (including cross-customer EV-BAD-004, +00:00 timestamp, duplicate_conflict)\n"
        "    invalid_events = load_events_jsonl(DATA_DIR / 'invalid_events.jsonl')\n"
        "    inv_resp = client.post('/api/v1/import/events', json={'events': invalid_events})\n"
        "    assert inv_resp.status_code == 200\n"
        "    inv_body = inv_resp.json()\n"
        "    assert inv_body['accepted'] == 0\n"
        "    assert inv_body['duplicates'] == 0\n"
        "    assert len(inv_body['rejected']) == 10\n"
        "    by_idx = {entry['index']: entry['code'] for entry in inv_body['rejected']}\n"
        "    assert by_idx[0] == 'unknown_order'\n"
        "    assert by_idx[1] == 'invalid_timestamp'\n"
        "    assert by_idx[2] == 'invalid_status'\n"
        "    assert by_idx[3] == 'unknown_order'\n"
        "    assert by_idx[4] == 'invalid_record'\n"
        "    assert by_idx[5] == 'invalid_timestamp'\n"
        "    assert by_idx[6] == 'invalid_timestamp'\n"
        "    assert by_idx[7] == 'invalid_record'\n"
        "    assert by_idx[8] == 'invalid_record'\n"
        "    assert by_idx[9] == 'duplicate_conflict'\n\n"
        "    # Verify NORD state is completely unchanged after cross-customer and conflicting invalid events\n"
        "    nord_after = client.get('/api/v1/orders', params={'customer_id': 'NORD'}).json()\n"
        "    assert nord_after['orders'] == expected['by_customer']['NORD']['orders']\n\n"
        "    # Verify top-level invalid payload returns HTTP 422\n"
        "    assert client.post('/api/v1/import/orders', json={'wrong': []}).status_code == 422\n"
        "    assert client.post('/api/v1/import/events', json={'events': 'not-a-list'}).status_code == 422\n\n"
        "    # Verify human decision & append-only audit contract\n"
        "    dec = client.post('/api/v1/decisions', json={\n"
        "        'customer_id': 'NORD',\n"
        "        'order_id': 'HF-NOR-003',\n"
        "        'action': 'request_update',\n"
        "        'reviewer': 'saad',\n"
        "        'decision': 'approved',\n"
        "        'reason': 'Checked 30-min warning delay with carrier.',\n"
        "    })\n"
        "    assert dec.status_code == 200\n"
        "    dec_json = dec.json()\n"
        "    assert dec_json['audit_id'] == 1\n"
        "    assert dec_json['external_notification_sent'] is False\n"
        "    audit = client.get('/api/v1/audit', params={'customer_id': 'NORD'}).json()\n"
        "    assert len(audit['decisions']) == 1 and audit['decisions'][0]['audit_id'] == 1\n"
        "    # Wrong action -> HTTP 409\n"
        "    assert client.post('/api/v1/decisions', json={\n"
        "        'customer_id': 'NORD', 'order_id': 'HF-NOR-003', 'action': 'notify_customer',\n"
        "        'reviewer': 'saad', 'decision': 'approved', 'reason': 'Mismatch action',\n"
        "    }).status_code == 409\n",
        encoding="utf-8",
    )
    return product_dir


class FakeS9ArchitectLLM:
    def invoke(self, messages):
        return AIMessage(
            content=json.dumps(
                {
                    "architecture_decisions": [
                        "Implement deterministic HarborFlow HF-V1 store in harborflow/engine.py with customer-scoped keys (customer_id, id).",
                        "Resolve current status by chronological max (event_time, event_id) with PLANNED fallback and 30/90 min warning/critical thresholds.",
                    ],
                    "ready_for_implementation": True,
                    "summary": "Planned HarborFlow Session 9 vertical slice engine.",
                }
            )
        )


class FakeS9ValidImplementationLLM:
    def invoke(self, messages):
        payload = {
            **HARBORFLOW_S9_REQUIRED_RULES,
            "summary": "Implemented deterministic HF-V1 HarborFlow order/event exception engine.",
        }
        return AIMessage(content=json.dumps(payload, ensure_ascii=False))


class FakeS9FaultyThresholdImplementationLLM:
    """Injects faulty warning threshold 45 instead of 30 so 30-min HF-NOR-003 fails QA."""

    def invoke(self, messages):
        payload = {
            **HARBORFLOW_S9_REQUIRED_RULES,
            "warning_threshold_minutes": "45",
            "summary": "Injected controlled fault: warning threshold 45 min instead of 30 min.",
        }
        return AIMessage(content=json.dumps(payload, ensure_ascii=False))


class FakeS9IncompleteImplementationLLM:
    """Omits warning_threshold_minutes and critical_action to verify strict no-fallback rejection."""

    def invoke(self, messages):
        bad = dict(HARBORFLOW_S9_REQUIRED_RULES)
        bad.pop("warning_threshold_minutes")
        bad.pop("critical_action")
        bad["summary"] = "Incomplete HF-V1 rule output."
        return AIMessage(content=json.dumps(bad, ensure_ascii=False))


class SpyS9QALLM:
    def __init__(self) -> None:
        self.calls = 0

    def invoke(self, messages):
        self.calls += 1
        return AIMessage(
            content=json.dumps(
                {
                    "status": "passed",
                    "summary": "Verified HarborFlow HF-V1 vertical slice and invalid event checks.",
                    "pytest_exit_code": 0,
                    "findings": [],
                    "human_approval_required": True,
                }
            )
        )


def test_s9_project_switch_coexistence_of_three_customers() -> None:
    """A1, L9.1: Verify website-01, quotation-02, and harborflow-03 coexist cleanly via project config."""
    nw_cfg = load_project_config("website-01")
    hp_cfg = load_project_config("quotation-02")
    hf_cfg = load_project_config("harborflow-03")

    assert nw_cfg["product_repo_path"] == "../client-01-website"
    assert hp_cfg["product_repo_path"] == "../client-02-quotation"
    assert hf_cfg["project_id"] == "harborflow-03"
    assert hf_cfg["customer_name"] == "HarborFlow"
    assert hf_cfg["session"] == 9
    assert hf_cfg["product_repo_path"] == "../client-03-harborflow"
    assert hf_cfg["allowed_write_prefixes"] == ["harborflow/"]
    assert hf_cfg["target_product_file"] == "harborflow/engine.py"
    assert hf_cfg["product_test_target"] == "tests/test_harborflow_s9.py"

    hf_task, hf_rules = build_task_from_project_config("harborflow-03", task_id="HF-S9-001")
    assert isinstance(hf_task, CustomerDeliveryTask)
    assert hf_task.project_id == "harborflow-03"
    assert hf_task.task_id == "HF-S9-001"
    assert hf_task.allowed_write_prefixes == ["harborflow/"]
    assert hf_task.target_product_file == "harborflow/engine.py"
    assert hf_task.product_test_target == "tests/test_harborflow_s9.py"
    assert hf_rules == HARBORFLOW_S9_REQUIRED_RULES
    assert "N-01" not in hf_rules
    assert "shipping_fee_cents" not in hf_rules

    fault_task, fault_rules = build_task_from_project_config(
        "harborflow-03", task_id="HF-S9-FAULT-001"
    )
    assert fault_task.task_id == "HF-S9-FAULT-001"
    assert fault_task.max_correction_loops == 1
    assert fault_rules["warning_threshold_minutes"] == "45"
    assert fault_rules["critical_threshold_minutes"] == "90"


def test_s9_customer_isolation_preserves_nordwerk_and_hansepack(tmp_path: Path) -> None:
    """A3, L9.3: Verify running HarborFlow never modifies Nordwerk or HansePack and sandbox blocks escapes."""
    nordwerk_dir = _create_s6_temp_nordwerk_checkout(tmp_path)
    hansepack_dir = _seed_qbase_and_s8_tests(tmp_path)
    # Render HP-V2 into temp HansePack checkout so its S8 test suite passes before & after HarborFlow
    hp_v2_code = render_python_module_from_contract(
        HANSEPACK_S8_CR02_REQUIRED_RULES,
        required_content=HANSEPACK_S8_CR02_REQUIRED_RULES,
    )
    (hansepack_dir / "quotation" / "calculator.py").write_text(
        hp_v2_code, encoding="utf-8", newline="\n"
    )
    harborflow_dir = _create_s9_temp_harborflow_checkout(tmp_path)
    runs_dir = tmp_path / "runs"

    nordwerk_before = _snapshot_tree_hashes(nordwerk_dir)
    hansepack_before = _snapshot_tree_hashes(hansepack_dir)

    # Sandbox must reject cross-repo traversal into Customer 01 or Customer 02
    for escaped in (
        "../client-01-website/site/index.html",
        "../client-01-website/site/en.html",
        "../client-02-quotation-s8/quotation/calculator.py",
    ):
        with pytest.raises(ValueError, match="escapes configured product workspace"):
            validate_product_workspace_path(
                harborflow_dir,
                escaped,
                for_write=True,
                allowed_write_prefixes=["harborflow/"],
            )

    # Sandbox must reject writes to customer fixtures, tests, app.py, .env, or .git
    for protected_rel in (
        "data/harborflow_orders.csv",
        "data/public_expected_HF_V1.json",
        "tests/test_harborflow_s9.py",
        "app.py",
    ):
        with pytest.raises(ValueError, match="outside allowed product directories"):
            write_product_file_tool(
                harborflow_dir,
                protected_rel,
                "# tampered",
                allowed_write_prefixes=["harborflow/"],
            )

    for secret_rel in (".env", ".git/config"):
        with pytest.raises(ValueError, match="protected path"):
            validate_product_workspace_path(
                harborflow_dir,
                secret_rel,
                for_write=True,
                allowed_write_prefixes=["harborflow/"],
            )

    hf_task, hf_rules = build_task_from_project_config(
        "harborflow-03",
        product_repo_path=str(harborflow_dir),
        task_id="HF-S9-001",
        workflow_id="WF-HARBORFLOW03-ISOLATION-TEST",
    )
    res = run_customer_delivery_workflow(
        hf_task,
        project_id="harborflow-03",
        required_content=hf_rules,
        architect_llm=FakeS9ArchitectLLM(),
        implementation_llm=FakeS9ValidImplementationLLM(),
        qa_llm=SpyS9QALLM(),
        runs_root=runs_dir,
    )
    assert res.project_id == "harborflow-03"
    assert res.final_qa_result is not None
    assert res.final_qa_result.status == "passed"
    assert res.human_gate_status == "pending_approval"

    # Both earlier customer repositories remain byte-for-byte unchanged and independently testable
    assert _snapshot_tree_hashes(nordwerk_dir) == nordwerk_before
    assert _snapshot_tree_hashes(hansepack_dir) == hansepack_before

    nw_exit, _ = run_product_test_tool(nordwerk_dir, "tests/test_website_s5.py")
    hp_exit, _ = run_product_test_tool(hansepack_dir, "tests/test_quotation_s8.py")
    assert nw_exit == 0
    assert hp_exit == 0


def test_s9_harborflow_vertical_slice_matches_public_expected_hf_v1_and_invalid_events(
    tmp_path: Path,
) -> None:
    """A2, B1..B6, L9.2: Verify multi-agent handover delivers harborflow/engine.py passing full HF-V1 suite."""
    harborflow_dir = _create_s9_temp_harborflow_checkout(tmp_path)
    runs_dir = tmp_path / "runs"

    # Pre-run placeholder MUST fail tests/test_harborflow_s9.py (RED)
    red_exit, _ = run_product_test_tool(harborflow_dir, "tests/test_harborflow_s9.py")
    assert red_exit != 0

    hf_task, hf_rules = build_task_from_project_config(
        "harborflow-03",
        product_repo_path=str(harborflow_dir),
        task_id="HF-S9-001",
        workflow_id="WF-HARBORFLOW03-S9-UNIT-001",
    )
    res = run_customer_delivery_workflow(
        hf_task,
        project_id="harborflow-03",
        required_content=hf_rules,
        architect_llm=FakeS9ArchitectLLM(),
        implementation_llm=FakeS9ValidImplementationLLM(),
        qa_llm=SpyS9QALLM(),
        runs_root=runs_dir,
    )

    assert res.iterations_used == 1
    assert isinstance(res.architect_result.handover, ProductHandoverPayload)
    assert res.architect_result.handover.to_role == "backend_api_engineer"

    imp = res.implementation_history[-1]
    assert imp.status == "completed"
    assert imp.written_file == "harborflow/engine.py"
    assert imp.handover.pre_gate_validation_passed is True
    assert isinstance(imp.handover, QAHandoverPayload)
    assert imp.handover.to_role == "qa_test_engineer"

    assert res.final_qa_result is not None
    assert res.final_qa_result.status == "passed"
    assert res.final_qa_result.pytest_exit_code == 0
    assert res.human_gate_status == "pending_approval"

    manifest = json.loads(Path(res.manifest_file).read_text(encoding="utf-8"))
    assert manifest["session"] == 9
    assert manifest["project_id"] == "harborflow-03"
    assert manifest["customer_task_id"] == "HF-S9-001"
    assert manifest["product_test_passed"] is True
    assert "harborflow/engine.py" in manifest["artifact_hashes"]

    rendered_code = (harborflow_dir / "harborflow" / "engine.py").read_text(encoding="utf-8")
    hf_contract = load_project_config("harborflow-03")["python_module_contract"]
    assert (
        validate_python_module_pre_gate(
            rendered_code,
            required_content=hf_rules,
            contract=hf_contract,
        )
        == []
    )
    assert "TODO_FACTORY_GENERATION" not in rendered_code

    report_path = Path(res.run_directory) / "workflow-report.json"
    rev_path = record_customer_human_review(
        report_path,
        reviewer="saad",
        decision="approved",
        tested_source_commit="1234567890abcdef1234567890abcdef12345678",
        rationale="Verified HF-V1 orders/events/exceptions against public_expected_HF_V1.json and invalid_events.jsonl.",
    )
    rev_data = json.loads(rev_path.read_text(encoding="utf-8"))
    assert rev_data["decision"] == "approved"
    assert rev_data["project_id"] == "harborflow-03"
    assert "HF-AC01" in rev_data["accepted_criteria"]
    assert "harborflow/engine.py" in rev_data["reviewed_artifact_hashes"]


def test_s9_quality_gate_blocks_faulty_threshold_and_missing_rules(tmp_path: Path) -> None:
    """A4, L9.3: Verify faulty HF-V1 threshold (45 vs 30) blocks approval and missing rules short-circuit QA."""
    harborflow_dir = _create_s9_temp_harborflow_checkout(tmp_path)
    runs_dir = tmp_path / "runs"

    # Case 1: Missing LLM rule keys -> strict no-fallback error + Pre-QA short-circuit (0 QA LLM calls)
    spy_qa_missing = SpyS9QALLM()
    missing_task, missing_rules = build_task_from_project_config(
        "harborflow-03",
        product_repo_path=str(harborflow_dir),
        task_id="HF-S9-001",
        workflow_id="WF-HARBORFLOW03-S9-MISSING-RULES",
        max_correction_loops=2,
    )
    res_missing = run_customer_delivery_workflow(
        missing_task,
        project_id="harborflow-03",
        required_content=missing_rules,
        architect_llm=FakeS9ArchitectLLM(),
        implementation_llm=FakeS9IncompleteImplementationLLM(),
        qa_llm=spy_qa_missing,
        runs_root=runs_dir,
    )
    assert res_missing.iterations_used == 2
    assert all(step.status == "error" for step in res_missing.implementation_history)
    assert all(step.written_file is None for step in res_missing.implementation_history)
    assert spy_qa_missing.calls == 0
    assert res_missing.human_gate_status == "escalate_to_human"
    assert "TODO_FACTORY_GENERATION" in (
        harborflow_dir / "harborflow" / "engine.py"
    ).read_text(encoding="utf-8")

    # Case 2: Controlled business fault (warning_threshold_minutes=45 instead of 30) -> QA fails & blocks gate
    fault_task, fault_rules = build_task_from_project_config(
        "harborflow-03",
        product_repo_path=str(harborflow_dir),
        task_id="HF-S9-FAULT-001",
        workflow_id="WF-HARBORFLOW03-S9-FAULT-001",
    )
    res_fault = run_customer_delivery_workflow(
        fault_task,
        project_id="harborflow-03",
        required_content=fault_rules,
        architect_llm=FakeS9ArchitectLLM(),
        implementation_llm=FakeS9FaultyThresholdImplementationLLM(),
        qa_llm=SpyS9QALLM(),
        runs_root=runs_dir,
    )
    assert res_fault.implementation_history[-1].status == "completed"
    assert "WARNING_THRESHOLD_MINUTES = 45" in (
        harborflow_dir / "harborflow" / "engine.py"
    ).read_text(encoding="utf-8")
    assert res_fault.final_qa_result is not None
    assert res_fault.final_qa_result.status == "failed"
    assert res_fault.final_qa_result.pytest_exit_code != 0
    assert res_fault.human_gate_status == "escalate_to_human"

    fault_report = Path(res_fault.run_directory) / "workflow-report.json"
    with pytest.raises(ValueError, match="pending_approval"):
        record_customer_human_review(
            fault_report,
            reviewer="felix",
            decision="approved",
            rationale="Must not approve when HF-V1 30-min warning threshold test failed.",
        )

    rej_path = record_customer_human_review(
        fault_report,
        reviewer="felix",
        decision="changes_requested",
        rationale="Controlled HF-V1 threshold fault (45 vs 30 min) failed tests/test_harborflow_s9.py; blocked by quality gate.",
    )
    rej_data = json.loads(rej_path.read_text(encoding="utf-8"))
    assert rej_data["decision"] == "changes_requested"


def test_s9_budget_plan_in_cost_model_and_existing_budgets_preserved() -> None:
    """C4, L9.4: Verify T9-T12 HarborFlow budget & risks are documented without disturbing S6-S8 actuals."""
    cost_model = yaml.safe_load(
        (REPO_ROOT / "costs" / "cost-model.yaml").read_text(encoding="utf-8")
    )
    p3 = cost_model["customer_project_03_budget_plan"]
    assert p3["project_id"] == "harborflow-03"
    assert p3["customer_name"] == "HarborFlow"
    assert "not euro" in p3["credit_disclaimer"].lower()
    assert float(p3["s9_s10_hf_v1_delivery_budget"]["total_s9_s10_delivery_budget_credits"]) == 738.0
    assert float(p3["s11_cr03_and_experiment_reserve_budget"]["total_s11_reserve_credits"]) == 325.0
    assert float(p3["s12_sealed_challenge_reserve_budget"]["total_s12_reserve_credits"]) == 375.0
    assert float(p3["total_s9_s12_customer_budget_credits"]) == 1438.0
    assert float(p3["separate_factory_switch_budget_s9_s12"]["planned_factory_switch_credits"]) == 150.0
    assert len(p3["key_project_switch_risks"]) >= 3

    # Confirm previous S6-S8 project balance remains intact
    assert (
        float(
            cost_model["credits_calculation"]["s6_s8_overall_project_balance"][
                "actual_s6_s8_known_customer_total_credits"
            ]
        )
        == 822.318
    )
