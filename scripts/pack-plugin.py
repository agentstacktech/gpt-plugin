#!/usr/bin/env python3
"""Build the AgentStack ZIP for submission to the OpenAI Plugins portal.

Archive members use forward slashes and sit at the ZIP root (one plugin root,
no sibling wrapper). Skips .git and .publish.
"""

from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

SKIP_DIRS = {".git", ".publish"}

REQUIRED_PUBLISH = (
    "plugin.json",
    "mcp.json",
    "skills/get-started/SKILL.md",
    "skills/get-started/agents/openai.yaml",
    "skills/get-started/scripts/codex-connect.py",
    "skills/get-started/assets/icon.png",
    "assets/logo.png",
    "assets/logo-dark.png",
)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    manifest = root / "plugin.json"
    if not manifest.is_file():
        print(f"FAIL missing {manifest}", file=sys.stderr)
        return 1
    for rel in REQUIRED_PUBLISH:
        if not (root / rel).is_file():
            print(f"FAIL missing publish file {rel}", file=sys.stderr)
            return 1

    # Older Codex builds reject per-server extensions when importing from GitHub.
    # The OpenAI submission portal reads the OAuth mode from this extension.
    portal_mcp = json.loads((root / "mcp.json").read_text(encoding="utf-8"))
    extensions = portal_mcp["mcpServers"]["agentstack"].setdefault("extensions", {})
    portal_auth = root / "scripts/portal-mcp-auth.json"
    extensions.setdefault("com.openai", {})["auth"] = json.loads(portal_auth.read_text(encoding="utf-8"))

    out_dir = root / ".publish"
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "agentstack-plugin.zip"
    if dest.exists():
        dest.unlink()
    count = 0
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root)
            if any(part in SKIP_DIRS for part in rel.parts):
                continue
            if path.suffix.lower() == ".zip":
                continue
            arc = rel.as_posix()
            # The public directory package uses portable root manifests. Keep
            # Codex-only compatibility wiring in the GitHub source, not the ZIP.
            if arc in {
                "scripts/pack-plugin.py",
                "scripts/portal-mcp-auth.json",
                ".mcp.json",
                ".codex-plugin/plugin.json",
            }:
                continue
            if "\\" in arc or arc.startswith("/") or ".." in rel.parts:
                print(f"FAIL unsafe path {arc}", file=sys.stderr)
                return 1
            if arc == "mcp.json":
                zf.writestr(arc, json.dumps(portal_mcp, indent=2) + "\n")
            else:
                zf.write(path, arcname=arc)
            count += 1
    with zipfile.ZipFile(dest, "r") as zf:
        names = set(zf.namelist())
        for rel in REQUIRED_PUBLISH:
            if rel not in names:
                print(f"FAIL ZIP missing {rel}", file=sys.stderr)
                return 1
        if "mcp.json" not in names:
            print("FAIL ZIP missing mcp.json — hosts will not expose MCP", file=sys.stderr)
            return 1
        for codex_only in (".mcp.json", ".codex-plugin/plugin.json"):
            if codex_only in names:
                print(f"FAIL public ZIP includes Codex-only manifest {codex_only}", file=sys.stderr)
                return 1
    print(f"OK {dest} ({count} files, {dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
