"""Load the harness configuration and engagement manifests."""
from __future__ import annotations

import copy
import os
from pathlib import Path
from typing import Any

import yaml

HARNESS_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = HARNESS_ROOT / "config" / "default.yaml"
# Engagement manifests. A container run points this at the stripped copies that
# `finharness export-pack` writes (no grading section). Env: FINHARNESS_MANIFESTS_DIR
ENGAGEMENTS_DIR = Path(os.environ.get("FINHARNESS_MANIFESTS_DIR") or HARNESS_ROOT / "engagements").expanduser()


def _merge(base: dict, over: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def load_dotenv(path: Path = HARNESS_ROOT / ".env") -> None:
    """Read KEY=VALUE lines from the harness's .env (git-ignored). Real environment variables win."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip().removeprefix("export ").strip()
        v = v.strip().strip('"').strip("'")
        if k and v and not os.environ.get(k):
            os.environ[k] = v


def load_config(extra: str | Path | None = None) -> dict[str, Any]:
    load_dotenv()
    cfg = yaml.safe_load(DEFAULT_CONFIG.read_text(encoding="utf-8"))
    if extra:
        cfg = _merge(cfg, yaml.safe_load(Path(extra).read_text(encoding="utf-8")) or {})
    env = os.environ
    if env.get("FINHARNESS_ENGAGEMENTS_ROOT"):
        cfg["engagements_root"] = env["FINHARNESS_ENGAGEMENTS_ROOT"]
    if env.get("FINHARNESS_WORK_ROOT"):
        cfg["work_root"] = env["FINHARNESS_WORK_ROOT"]
    if env.get("FINHARNESS_MODEL"):
        cfg["agent"]["model"] = env["FINHARNESS_MODEL"]
    if env.get("FINHARNESS_JUDGE_MODEL"):
        cfg["grading"]["judge"]["model"] = env["FINHARNESS_JUDGE_MODEL"]
    return cfg


def resolve(path: str | Path, base: Path = HARNESS_ROOT) -> Path:
    p = Path(path).expanduser()
    return (p if p.is_absolute() else base / p).resolve()


def engagements_root(cfg: dict) -> Path:
    """`auto` means a `packs` folder inside the harness if there is one, otherwise the parent folder."""
    v = str(cfg.get("engagements_root") or "auto")
    if v == "auto":
        return (HARNESS_ROOT / "packs").resolve() if (HARNESS_ROOT / "packs").is_dir() else HARNESS_ROOT.parent.resolve()
    return resolve(v)


def runs_dir(cfg: dict) -> Path:
    return resolve(cfg["runs_dir"])


def plugin_dir(cfg: dict, override: str | None = None) -> Path:
    return resolve(override or cfg["plugin"]["path"])


def load_engagement(eid: str) -> dict[str, Any]:
    p = ENGAGEMENTS_DIR / f"{eid.upper()}.yaml"
    if not p.exists():
        raise SystemExit(f"No engagement manifest {p}")
    m = yaml.safe_load(p.read_text(encoding="utf-8"))
    m["_manifest_path"] = str(p)
    return m


def all_engagement_ids() -> list[str]:
    return sorted(p.stem for p in ENGAGEMENTS_DIR.glob("E*.yaml"))


def plugin_info(pdir: Path) -> dict[str, Any]:
    """Name, version and a content hash of the plugin, so runs can be compared by version."""
    import hashlib
    import json

    meta = {}
    pj = pdir / ".claude-plugin" / "plugin.json"
    if pj.exists():
        meta = json.loads(pj.read_text())
    h = hashlib.sha256()
    for f in sorted(pdir.rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts and not f.name.endswith(".pyc"):
            h.update(str(f.relative_to(pdir)).encode())
            h.update(f.read_bytes())
    return {"name": meta.get("name", pdir.name), "version": meta.get("version", "?"),
            "path": str(pdir), "content_sha256": h.hexdigest()[:16]}
