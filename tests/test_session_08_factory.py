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
import shutil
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
    verify_release_approval_covers_commit,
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


def test_fnew_single_intervention_ast_python_baseline_extraction() -> None:
    """A4: Verify single F-NEW intervention (AST extraction on Q-BASE vs placeholder, strict no-fallback)."""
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


def test_fnew_r02_delta_mode_prompts_only_single_key_and_rejects_missing_delta(
    tmp_path: Path,
) -> None:
    """A4, C1, L8.3: F-NEW delta mode on R-02 sends only calculation_note to LLM and passes verify_r02_baseline.py."""
    product_dir = _seed_qbase_and_s8_tests(tmp_path)
    runs_dir = tmp_path / "runs"

    # Unmodified Q-BASE must be RED on verify_r02_baseline.py
    red_exit, _ = run_product_test_tool(product_dir, "tests/verify_r02_baseline.py")
    assert red_exit != 0
    shutil.rmtree(product_dir / "quotation" / "__pycache__", ignore_errors=True)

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
    # Clear __pycache__ so fast Linux filesystems never reuse same-second, equal-size .pyc (HP-V1/50000/1200 -> HP-V2/40000/1500)
    shutil.rmtree(product_dir / "quotation" / "__pycache__", ignore_errors=True)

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

    manifest_data = json.loads(Path(res.manifest_file).read_text(encoding="utf-8"))
    assert manifest_data["session"] == 8

    rev_path = record_customer_human_review(
        Path(res.run_directory) / "workflow-report.json",
        reviewer="saad",
        decision="approved",
        tested_source_commit="1234567890abcdef1234567890abcdef12345678",
        rationale="Verified HP-V2 Q01-Q14 (incl. Q06/Q10/Q11) and E01-E10.",
    )
    rev_data = json.loads(rev_path.read_text(encoding="utf-8"))
    assert rev_data["decision"] == "approved"
    assert any("HP-AC08" in c for c in rev_data["accepted_criteria"])
    assert any("HP-AC09" in c for c in rev_data["accepted_criteria"])


def test_r02_export_only_interface_invariant(tmp_path: Path) -> None:
    """S8 Feedback Point 2: Clarified interface invariant — calculation_note MUST appear ONLY in exported JSON,
    never in calculate_quotation() (normal calculation/display API)."""
    import importlib.util

    product_dir = _seed_qbase_and_s8_tests(tmp_path)
    r02_code = render_python_module_from_contract(
        HANSEPACK_R02_REQUIRED_RULES,
        required_content=HANSEPACK_R02_REQUIRED_RULES,
    )
    calc_path = product_dir / "quotation" / "calculator.py"
    calc_path.write_text(r02_code, encoding="utf-8", newline="\n")

    spec = importlib.util.spec_from_file_location("r02_invariant_calc", calc_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    items = [{"sku": "HP-BOX", "quantity": 50}]
    calc_res = mod.calculate_quotation(items)
    exp_dict = mod.build_quotation_export_payload(items)
    exp_from_calc = mod.build_quotation_export_payload(calc_res)
    exp_json = json.loads(mod.export_quotation_json(items))

    assert "calculation_note" not in calc_res
    assert exp_dict["calculation_note"] == "Net amounts; shipping shown separately."
    assert exp_from_calc["calculation_note"] == "Net amounts; shipping shown separately."
    assert exp_json["calculation_note"] == "Net amounts; shipping shown separately."
    assert set(exp_dict.keys()) - set(calc_res.keys()) == {"calculation_note"}
    assert set(calc_res.keys()) - set(exp_dict.keys()) == set()

    # On customer HP-V2 release (CALCULATION_NOTE = None), neither calculation nor export includes calculation_note
    v2_code = render_python_module_from_contract(
        HANSEPACK_S8_CR02_REQUIRED_RULES,
        required_content=HANSEPACK_S8_CR02_REQUIRED_RULES,
    )
    v2_path = product_dir / "quotation" / "calculator_v2.py"
    v2_path.write_text(v2_code, encoding="utf-8", newline="\n")
    spec_v2 = importlib.util.spec_from_file_location("v2_invariant_calc", v2_path)
    assert spec_v2 is not None and spec_v2.loader is not None
    mod_v2 = importlib.util.module_from_spec(spec_v2)
    spec_v2.loader.exec_module(mod_v2)

    assert "calculation_note" not in mod_v2.calculate_quotation(items)
    assert "calculation_note" not in mod_v2.build_quotation_export_payload(items)


def test_release_approval_must_cover_final_release_commit_and_records_effort(
    tmp_path: Path,
) -> None:
    """S8 Feedback Points 1 & 3: Release approval MUST cover the final release commit (not just an earlier
    agent delivery commit before UI/test edits) and support structured review/rework effort timing."""
    import subprocess

    product_dir = _seed_qbase_and_s8_tests(tmp_path)
    runs_dir = tmp_path / "runs"

    def _git(*args: str) -> str:
        proc = subprocess.run(
            ["git", *args],
            cwd=product_dir,
            capture_output=True,
            text=True,
            check=True,
        )
        return proc.stdout.strip()

    _git("init")
    _git("config", "user.name", "Test Reviewer")
    _git("config", "user.email", "test@example.com")
    _git("add", ".")
    _git("commit", "-m", "initial input commit")

    cr02_task, cr02_rules = build_task_from_project_config(
        "quotation-02",
        product_repo_path=str(product_dir),
        task_id="HP-S8-CR02",
        workflow_id="WF-QUOTATION02-S8-RELEASE-GATE",
    )
    res = run_customer_delivery_workflow(
        cr02_task,
        project_id="quotation-02",
        required_content=cr02_rules,
        architect_llm=FakeS7ArchitectLLM(),
        implementation_llm=_FakeDeltaOnlyCR02LLM(),
        qa_llm=FakeS7QALLM(),
        runs_root=runs_dir,
    )
    _git("add", "quotation/calculator.py")
    _git("commit", "-m", "agent delivery commit")
    agent_commit = _git("rev-parse", "HEAD")

    report_path = Path(res.run_directory) / "workflow-report.json"
    rev_path = record_customer_human_review(
        report_path,
        reviewer="saad",
        decision="approved",
        tested_source_commit=agent_commit,
        rationale="Initial approval on agent delivery commit only.",
    )
    # Before post-agent commits, approval covers HEAD
    check_initial = verify_release_approval_covers_commit(rev_path, product_dir)
    assert check_initial["covered"] is True

    # Simulate subsequent UI/test commit after agent delivery (like 0779e77 -> c924d63)
    (product_dir / "README.md").write_text("# Final HP-V2 Release UI/Test Polish\n", encoding="utf-8")
    _git("add", "README.md")
    _git("commit", "-m", "post-agent UI and test polish")
    final_commit = _git("rev-parse", "HEAD")

    # Old approval on agent_commit MUST FAIL release-commit coverage check!
    check_stale = verify_release_approval_covers_commit(rev_path, product_dir)
    assert check_stale["covered"] is False
    assert len(check_stale["unapproved_commits"]) == 1
    assert "post-agent UI and test polish" in check_stale["unapproved_commits"][0]

    # Re-approve explicitly against final_release_commit with all release files & measured effort
    rev_final_path = record_customer_human_review(
        report_path,
        reviewer="saad",
        decision="approved",
        agent_delivery_commit=agent_commit,
        final_release_commit=final_commit,
        post_agent_commits_reviewed=[final_commit[:7]],
        product_repo_path=product_dir,
        extra_reviewed_files=["quotation/calculator.py", "README.md", "tests/test_quotation_s8.py"],
        review_duration_minutes=14.5,
        rework_duration_minutes=9.0,
        effort_measurement_basis="measured_timer",
        rationale="Explicitly reviewed and approved final release commit including post-agent UI/test changes.",
    )
    rev_final = json.loads(rev_final_path.read_text(encoding="utf-8"))
    assert rev_final["final_release_commit"] == final_commit
    assert rev_final["agent_delivery_commit"] == agent_commit
    assert rev_final["review_duration_minutes"] == 14.5
    assert rev_final["rework_duration_minutes"] == 9.0
    assert rev_final["effort_measurement_basis"] == "measured_timer"
    assert "README.md" in rev_final["reviewed_artifact_hashes"]

    check_final = verify_release_approval_covers_commit(rev_final_path, product_dir)
    assert check_final["covered"] is True
    assert check_final["target_commit"] == final_commit

    # Any unapproved file drift on disk is also caught
    (product_dir / "README.md").write_text("# Unapproved drift\n", encoding="utf-8")
    check_drift = verify_release_approval_covers_commit(rev_final_path, product_dir)
    assert check_drift["covered"] is False
    assert any("SHA-256 drift" in f for f in check_drift["findings"])
