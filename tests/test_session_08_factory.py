"""Session 8 Factory unit tests verifying:
1. Targeted Factory Intervention F-NEW (A4, C1, L8.3):
   - extract_verified_baseline_from_python_module extracts verified AST constants from an existing
     Q-BASE calculator.py and returns {} on empty/placeholder files (strict no-fallback).
   - On R-02, architect_node computes delta_keys == ['calculation_note'] (1 key instead of 15),
     implementation_node prompts ONLY for the delta key + summary, merges with verified baseline,
     and rejects missing delta keys without silent fallback.
   - Deterministic export contract pre-gate inside validate_python_module_pre_gate catches missing
     calculation_note JSON export keys before external pytest.
2. Customer Change CR-02 (HP-V2) Configuration & End-to-End Delivery (A1, A2, A3, B1, B2, L8.1, L8.2):
   - HP-S8-CR02 loads cleanly from config/projects/quotation-02.yaml (rule_version='HP-V2',
     free_shipping_threshold_cents='40000', shipping_fee_cents='1500', target='tests/test_quotation_s8.py').
   - Delta mode computes exact 3 changed keys (rule_version, free_shipping_threshold_cents, shipping_fee_cents),
     delivers HP-V2 calculator passing Q01-Q14 (incl. Q06=45000, Q10=40000, Q11=40250) and E01-E10,
     and preserves unchanged Nordwerk isolation.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from langchain_core.messages import AIMessage

from src.agents.customer_delivery_workflow import (
    HANSEPACK_R02_REQUIRED_RULES,
    HANSEPACK_S7_REQUIRED_RULES,
    HANSEPACK_S8_CR02_REQUIRED_RULES,
    build_task_from_project_config,
    extract_verified_baseline_from_python_module,
    load_project_config,
    record_customer_human_review,
    render_python_module_from_contract,
    run_customer_delivery_workflow,
    run_product_test_tool,
    validate_python_module_pre_gate,
)
from tests.test_session_07_factory import (
    FakeS7ArchitectLLM,
    FakeS7QALLM,
    _create_s7_temp_hansepack_checkout,
)


def _seed_qbase_and_s8_tests(tmp_path: Path) -> Path:
    """Create a temp HansePack checkout at HP-V1 Q-BASE plus HP-V2 S8 test suite."""
    product_dir = _create_s7_temp_hansepack_checkout(tmp_path, dirname="client-02-quotation-s8")
    qbase_code = render_python_module_from_contract(
        HANSEPACK_S7_REQUIRED_RULES,
        required_content=HANSEPACK_S7_REQUIRED_RULES,
    )
    (product_dir / "quotation" / "calculator.py").write_text(
        qbase_code, encoding="utf-8", newline="\n"
    )
    (product_dir / "docs" / "issue-03-session-08-cr02.md").write_text(
        "# Issue #3: [HP-S8-CR02] HP-V2 Shipping Rule (1500 ct < 40000 ct, 0 ct >= 40000 ct)\n",
        encoding="utf-8",
    )
    (product_dir / "tests" / "test_quotation_s8.py").write_text(
        "import json\n"
        "from pathlib import Path\n"
        "import pytest\n"
        "from quotation.calculator import QuotationValidationError, calculate_quotation, export_quotation_json\n\n"
        "REF_PATH = Path(__file__).resolve().parents[1] / 'data' / 'HansePack_Referenzfaelle.json'\n\n"
        "def test_all_q01_to_q14_hp_v2_and_e01_to_e10():\n"
        "    data = json.loads(REF_PATH.read_text(encoding='utf-8'))\n"
        "    assert len(data['valid_cases']) == 14\n"
        "    for case in data['valid_cases']:\n"
        "        res = calculate_quotation(case['input']['items'])\n"
        "        exp_v2 = case['expected']['HP-V2']\n"
        "        assert res['rule_version'] == 'HP-V2'\n"
        "        assert res['goods_net_cents'] == exp_v2['goods_net_cents']\n"
        "        assert res['shipping_cents'] == exp_v2['shipping_cents']\n"
        "        assert res['total_cents'] == exp_v2['total_cents']\n"
        "        for got_l, exp_l in zip(res['lines'], case['expected_lines']):\n"
        "            assert got_l == exp_l\n"
        "    for case in data['invalid_cases']:\n"
        "        with pytest.raises(QuotationValidationError):\n"
        "            calculate_quotation(case['input']['items'])\n",
        encoding="utf-8",
    )
    return product_dir


class _FakeDeltaOnlyR02LLM:
    """Emits ONLY the single delta key (calculation_note) + summary, verifying F-NEW delta mode."""

    def __init__(self) -> None:
        self.prompts: list[str] = []

    def invoke(self, messages):
        self.prompts.append(str(messages[-1].content))
        return AIMessage(
            content=json.dumps(
                {
                    "calculation_note": "Net amounts; shipping shown separately.",
                    "summary": "Added calculation_note via Python AST delta mode.",
                }
            )
        )


class _FakeMissingDeltaR02LLM:
    """Omits calculation_note in delta mode to verify strict rejection with zero fallback."""

    def invoke(self, messages):
        return AIMessage(content=json.dumps({"summary": "Forgot delta key."}))


class _FakeDeltaOnlyCR02LLM:
    """Emits ONLY the 3 CR-02 shipping delta keys + summary."""

    def __init__(self) -> None:
        self.prompts: list[str] = []

    def invoke(self, messages):
        self.prompts.append(str(messages[-1].content))
        return AIMessage(
            content=json.dumps(
                {
                    "rule_version": "HP-V2",
                    "free_shipping_threshold_cents": "40000",
                    "shipping_fee_cents": "1500",
                    "summary": "Updated shipping rule to HP-V2 (1500 ct < 40000 ct).",
                }
            )
        )


def test_fnew_ast_python_baseline_extraction_and_export_pre_gate() -> None:
    """A4: Verify AST extraction on Q-BASE vs placeholder and deterministic export pre-gate."""
    # Placeholder must return empty baseline (strict no-fallback)
    assert extract_verified_baseline_from_python_module('"""TODO_FACTORY_GENERATION"""') == {}
    assert extract_verified_baseline_from_python_module("def broken(:") == {}

    qbase_code = render_python_module_from_contract(
        HANSEPACK_S7_REQUIRED_RULES,
        required_content=HANSEPACK_S7_REQUIRED_RULES,
    )
    extracted = extract_verified_baseline_from_python_module(qbase_code)
    assert extracted["rule_version"] == "HP-V1"
    assert extracted["shipping_fee_cents"] == "1200"
    assert extracted["free_shipping_threshold_cents"] == "50000"
    assert extracted["discount_tier_50_min_qty"] == "50"
    assert "calculation_note" not in extracted

    # Deterministic export pre-gate catches a module that sets CALCULATION_NOTE but lacks export_quotation_json
    broken_export_py = (
        'RULE_VERSION = "HP-V1"\n'
        'CALCULATION_NOTE = "Net amounts; shipping shown separately."\n'
        "class QuotationValidationError(ValueError): pass\n"
        "def load_catalogue(p=None): return {}\n"
        "def calculate_quotation(items): return {}\n"
    )
    findings = validate_python_module_pre_gate(
        broken_export_py,
        required_content={"calculation_note": "Net amounts; shipping shown separately."},
    )
    assert any("export pre-gate" in f.lower() for f in findings)


def test_fnew_r02_delta_mode_prompts_only_single_key_and_rejects_missing_delta(
    tmp_path: Path,
) -> None:
    """A4, C1, L8.3: F-NEW delta mode on R-02 sends only calculation_note to LLM and passes verify_r02_baseline.py."""
    product_dir = _seed_qbase_and_s8_tests(tmp_path)
    runs_dir = tmp_path / "runs"

    # Unmodified Q-BASE must be RED on verify_r02_baseline.py
    red_exit, _ = run_product_test_tool(product_dir, "tests/verify_r02_baseline.py")
    assert red_exit != 0

    # 1. Missing delta key must fail cleanly without fallback
    bad_task, bad_rules = build_task_from_project_config(
        "quotation-02",
        product_repo_path=str(product_dir),
        task_id="R-02",
        workflow_id="R-02-FNEW-MISSING-DELTA",
        max_correction_loops=1,
    )
    res_bad = run_customer_delivery_workflow(
        bad_task,
        project_id="quotation-02",
        required_content=bad_rules,
        architect_llm=FakeS7ArchitectLLM(),
        implementation_llm=_FakeMissingDeltaR02LLM(),
        qa_llm=FakeS7QALLM(),
        runs_root=runs_dir,
    )
    assert res_bad.human_gate_status == "escalate_to_human"
    assert res_bad.implementation_history[-1].status == "error"
    assert "missing required delta keys" in res_bad.implementation_history[-1].summary

    # 2. Delta-only R-02 LLM succeeds with delta_keys == ["calculation_note"]
    delta_llm = _FakeDeltaOnlyR02LLM()
    ok_task, ok_rules = build_task_from_project_config(
        "quotation-02",
        product_repo_path=str(product_dir),
        task_id="R-02",
        workflow_id="R-02-FNEW-UNIT-001",
    )
    res_ok = run_customer_delivery_workflow(
        ok_task,
        project_id="quotation-02",
        required_content=ok_rules,
        architect_llm=FakeS7ArchitectLLM(),
        implementation_llm=delta_llm,
        qa_llm=FakeS7QALLM(),
        runs_root=runs_dir,
    )
    assert res_ok.architect_result.handover is not None
    assert res_ok.architect_result.handover.delta_keys == ["calculation_note"]
    assert res_ok.implementation_history[-1].status == "completed"
    assert res_ok.final_qa_result is not None
    assert res_ok.final_qa_result.status == "passed"
    assert res_ok.final_qa_result.pytest_exit_code == 0
    assert res_ok.human_gate_status == "pending_approval"
    # Verify prompt only requested calculation_note + summary, not all 15 baseline keys
    assert '"calculation_note"' in delta_llm.prompts[0]
    assert '"discount_tier_50_percent"' not in delta_llm.prompts[0]


def test_s8_cr02_config_and_delta_delivery_passes_hp_v2_tests(tmp_path: Path) -> None:
    """A1, A2, A3, B1, B2, L8.1, L8.2: CR-02 (HP-V2) uses 3 delta keys and passes Q01-Q14 (HP-V2) & E01-E10."""
    cfg = load_project_config("quotation-02")
    assert "s8_cr02_task" in cfg

    product_dir = _seed_qbase_and_s8_tests(tmp_path)
    runs_dir = tmp_path / "runs"

    # Before CR-02, HP-V2 tests must be RED on HP-V1 Q-BASE
    pre_exit, _ = run_product_test_tool(product_dir, "tests/test_quotation_s8.py")
    assert pre_exit != 0

    cr02_task, cr02_rules = build_task_from_project_config(
        "quotation-02",
        product_repo_path=str(product_dir),
        task_id="HP-S8-CR02",
        workflow_id="WF-QUOTATION02-S8-CR02-UNIT",
    )
    assert cr02_task.task_id == "HP-S8-CR02"
    assert cr02_task.product_test_target == "tests/test_quotation_s8.py"
    assert cr02_rules["rule_version"] == "HP-V2"
    assert cr02_rules["free_shipping_threshold_cents"] == "40000"
    assert cr02_rules["shipping_fee_cents"] == "1500"

    cr02_llm = _FakeDeltaOnlyCR02LLM()
    res = run_customer_delivery_workflow(
        cr02_task,
        project_id="quotation-02",
        required_content=cr02_rules,
        architect_llm=FakeS7ArchitectLLM(),
        implementation_llm=cr02_llm,
        qa_llm=FakeS7QALLM(),
        runs_root=runs_dir,
    )
    assert res.architect_result.handover is not None
    assert set(res.architect_result.handover.delta_keys) == {
        "rule_version",
        "free_shipping_threshold_cents",
        "shipping_fee_cents",
    }
    assert res.final_qa_result is not None
    assert res.final_qa_result.status == "passed"
    assert res.final_qa_result.pytest_exit_code == 0
    assert res.human_gate_status == "pending_approval"

    patch_text = (Path(res.run_directory) / "changes.patch").read_text(encoding="utf-8")
    assert '-RULE_VERSION = "HP-V1"' in patch_text
    assert '+RULE_VERSION = "HP-V2"' in patch_text
    assert "-FREE_SHIPPING_THRESHOLD_CENTS = 50000" in patch_text
    assert "+FREE_SHIPPING_THRESHOLD_CENTS = 40000" in patch_text
    assert "-SHIPPING_FEE_CENTS = 1200" in patch_text
    assert "+SHIPPING_FEE_CENTS = 1500" in patch_text

    rev_path = record_customer_human_review(
        Path(res.run_directory) / "workflow-report.json",
        reviewer="saad",
        decision="approved",
        tested_source_commit="1234567890abcdef1234567890abcdef12345678",
        rationale="Verified HP-V2 Q01-Q14 (incl. Q06/Q10/Q11) and E01-E10.",
    )
    assert json.loads(rev_path.read_text(encoding="utf-8"))["decision"] == "approved"
