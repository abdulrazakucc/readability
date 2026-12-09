"""A model update must never silently reuse the previous model's outputs.

Rewrites and judge results are cached by id ("claude", "openai", "gemini"),
and those ids stay the same when the snapshot behind them changes.
"""

import json
from types import SimpleNamespace

from src.ai_rewrite import _is_stale, generate_one
from src.llm_judge import score_one
from src.provenance import sha256_text


class _FakeRewriter:
    model_id = "openai"
    provider = "openai"
    temperature = None
    reasoning_effort = "low"
    max_tokens = 100

    def __init__(self, model, text="new rewrite"):
        self.model = model
        self.text = text
        self.calls = 0

    def rewrite(self, prompt):
        self.calls += 1
        return {"text": self.text, "model_returned": self.model,
                "input_tokens": 1, "output_tokens": 1, "finish_reason": "stop"}


def _seed_rewrite(tmp_path, model):
    (tmp_path / "p__openai.txt").write_text("old rewrite")
    prov = tmp_path / "p__openai.provenance.json"
    prov.write_text(json.dumps({"model_requested": model}))
    return prov


def test_is_stale_detects_snapshot_change(tmp_path):
    prov = _seed_rewrite(tmp_path, "gpt-5.5-2026-04-23")
    assert _is_stale(prov, "gpt-6.2-astra")
    assert not _is_stale(prov, "gpt-5.5-2026-04-23")


def test_generate_one_regenerates_after_model_update(tmp_path):
    _seed_rewrite(tmp_path, "gpt-5.5-2026-04-23")
    r = _FakeRewriter("gpt-6.2-astra")
    res = generate_one(r, "p", "orig", "{ORIGINAL_TEXT}", tmp_path)
    assert r.calls == 1
    assert res.text == "new rewrite"
    prov = json.loads((tmp_path / "p__openai.provenance.json").read_text())
    assert prov["model_requested"] == "gpt-6.2-astra"


def test_generate_one_keeps_rewrite_from_same_model(tmp_path):
    _seed_rewrite(tmp_path, "gpt-6.2-astra")
    r = _FakeRewriter("gpt-6.2-astra")
    res = generate_one(r, "p", "orig", "{ORIGINAL_TEXT}", tmp_path)
    assert r.calls == 0
    assert res.text == "old rewrite"


def test_refusal_stop_reason_is_flagged(tmp_path):
    r = _FakeRewriter("claude-opus-5-5", text="")
    r.rewrite = lambda prompt: {"text": "", "model_returned": "claude-opus-5-5",
                                "input_tokens": 1, "output_tokens": 0,
                                "finish_reason": "refusal"}
    res = generate_one(r, "p", "orig", "{ORIGINAL_TEXT}", tmp_path)
    assert res.refusal


_JUDGMENT = json.dumps({"accuracy_1_5": 5, "completeness_1_5": 5, "added_errors_1_5": 1,
                        "note": "", "flagged_claims": []})


def _judge(model):
    calls = []

    def rewrite(prompt):
        calls.append(prompt)
        return {"text": _JUDGMENT}

    return SimpleNamespace(model=model, rewrite=rewrite), calls


def test_judge_cache_rescored_when_judge_model_changes(tmp_path):
    (tmp_path / "p__claude__openai.json").write_text(
        json.dumps({"judge_model": "gpt-5.5-2026-04-23", "accuracy": 1}))
    judge, calls = _judge("gpt-6.2-astra")
    rec = score_one(judge, "openai", "p", "claude", "orig", "rw", tmp_path)
    assert len(calls) == 1
    assert rec["judge_model"] == "gpt-6.2-astra"


def test_judge_cache_reused_for_same_judge_model(tmp_path):
    (tmp_path / "p__claude__openai.json").write_text(
        json.dumps({"judge_model": "gpt-6.2-astra", "rewrite_sha256": sha256_text("rw"),
                    "accuracy": 4}))
    judge, calls = _judge("gpt-6.2-astra")
    rec = score_one(judge, "openai", "p", "claude", "orig", "rw", tmp_path)
    assert calls == []
    assert rec["accuracy"] == 4


def test_judge_cache_rescored_when_rewrite_text_changes(tmp_path):
    (tmp_path / "p__claude__openai.json").write_text(
        json.dumps({"judge_model": "gpt-6.2-astra", "rewrite_sha256": sha256_text("old rw"),
                    "accuracy": 1}))
    judge, calls = _judge("gpt-6.2-astra")
    rec = score_one(judge, "openai", "p", "claude", "orig", "new rw", tmp_path)
    assert len(calls) == 1
    assert rec["rewrite_sha256"] == sha256_text("new rw")
