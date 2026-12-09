"""Project paths, config loader, and constants.

Treat this module as the single source of truth for where files live and which
config a script is running under. Importing modules should never hard-code paths.
"""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

load_dotenv()

REPO_ROOT = Path(__file__).resolve().parents[1]

# --- Filesystem layout -------------------------------------------------------

DATA_DIR = REPO_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
CLEANED_DIR = DATA_DIR / "cleaned"
REWRITES_DIR = DATA_DIR / "rewrites"
SCORES_DIR = DATA_DIR / "scores"
REVIEW_DIR = DATA_DIR / "review"

# The blinded human review (Aim 3 primary) scored the rewrites of the June 2026
# model panel (claude-opus-4-8, gpt-5.5-2026-04-23, gemini-3.1-pro-preview). The
# rewrite arm was later rerun on newer models, which replaced data/rewrites and
# data/scores/{rewrites,deltas}.csv. Anything joined to the human scores must use
# the panel the humans actually read, frozen here. Never point a human-score join
# at SCORES_DIR / "deltas.csv": model_id is unchanged across panels, so the join
# would succeed silently and pair old ratings with new rewrites.
HUMAN_REVIEW_PANEL_DIR = DATA_DIR / "archive" / "panel_2026_06"
HUMAN_REVIEW_DELTAS_PATH = HUMAN_REVIEW_PANEL_DIR / "scores" / "deltas.csv"
def current_model_names() -> dict[str, str]:
    """model_id -> display name for the panel in config/models.yaml (the current run)."""
    import yaml
    with open(CONFIG_DIR / "models.yaml", encoding="utf-8") as f:
        specs = yaml.safe_load(f)["models"]
    return {m["id"]: m.get("display_name", m["model"]) for m in specs}


HUMAN_REVIEW_MODEL_NAMES = {
    "claude": "Claude Opus 4.8",
    "openai": "GPT-5.5",
    "gemini": "Gemini 3.1 Pro",
}

CONFIG_DIR = REPO_ROOT / "config"
PROMPTS_DIR = REPO_ROOT / "prompts"
REPORTS_DIR = REPO_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"

# Publication raster resolution. JAMA asks for >=300 dpi for halftones and >=600
# for line art and combination art; every figure here is line/combination art, so
# 600 is the floor. Set in one place so no figure can silently ship at screen dpi.
FIGURE_DPI = 600
LITERATURE_DIR = REPO_ROOT / "literature"

MANIFEST_PATH = DATA_DIR / "manifest.csv"

ALL_DIRS = [
    DATA_DIR,
    RAW_DIR,
    CLEANED_DIR,
    REWRITES_DIR,
    SCORES_DIR,
    REVIEW_DIR,
    CONFIG_DIR,
    PROMPTS_DIR,
    REPORTS_DIR,
    FIGURES_DIR,
]


def ensure_dirs() -> None:
    for d in ALL_DIRS:
        d.mkdir(parents=True, exist_ok=True)


# --- Procedures (locked) -----------------------------------------------------

PROCEDURES = ("tavr", "cta", "laao")
PROCEDURE_LABELS = {
    "tavr": "Pre-TAVR cardiac CT",
    "cta": "Coronary CTA",
    "laao": "LAAO / Watchman CT",
}


# --- Config loader -----------------------------------------------------------

@dataclass(frozen=True)
class ProjectConfig:
    raw: dict[str, Any]
    path: Path
    sha256: str

    def get(self, *keys: str, default: Any = None) -> Any:
        node: Any = self.raw
        for k in keys:
            if not isinstance(node, dict) or k not in node:
                return default
            node = node[k]
        return node


def load_config(path: str | Path | None = None) -> ProjectConfig:
    p = Path(path) if path else CONFIG_DIR / "default.yaml"
    with p.open("rb") as f:
        body = f.read()
    sha = hashlib.sha256(body).hexdigest()
    raw = yaml.safe_load(body) or {}
    return ProjectConfig(raw=raw, path=p.resolve(), sha256=sha)


# --- API keys ----------------------------------------------------------------

def get_api_key(provider: str) -> str | None:
    env_map = {
        "anthropic": "ANTHROPIC_API_KEY",
        "openai": "OPENAI_API_KEY",
        "google": "GOOGLE_API_KEY",
    }
    return os.environ.get(env_map.get(provider, ""))
