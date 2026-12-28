#!/usr/bin/env python3
"""Preflight verifier and MCP config generator for Game Forge Architect (v2.3).

Checks (mode-aware via --mode a|b|all):
1. Core local tools (git, node, python3, uv, blender >= 5.1, godot, ffmpeg).
2. CLI-Anything headless game-dev harnesses (cli-hub, cli-anything-blender,
   cli-anything-godot, cli-anything-unrealinsights, cli-anything-renderdoc).
3. Python package dependencies (mcp, httpx, PIL, cv2, renderdoc bindings).
4. Antigravity global MCP config (~/.gemini/config/mcp_config.json) & live HTTP probes.
5. Local shared game-kit discovery (e.g., games/_shared/opengame-kits).

Optional:
    --mode a|b|all   Check requirements for Mode A (browser), Mode B (desktop), or both.
    --strict         Exit with code 1 if any required dependency for --mode is missing.
    --init-mcp       Print a clean, OS-resolved mcp_config.json with absolute paths.
    --write-mcp      Write the generated config to --mcp-config if missing.
"""
import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_MCP_CONFIG = Path.home() / ".gemini" / "config" / "mcp_config.json"
LEGACY_MCP_CONFIG = Path.home() / ".gemini" / "antigravity" / "mcp_config.json"


def check_binary(name: str, optional: bool = False) -> tuple[str, bool]:
    path = shutil.which(name)
    if path:
        return f"OK ({path})", True
    return ("OPTIONAL / NOT INSTALLED" if optional else "MISSING"), optional


def check_blender_version() -> str:
    blender = shutil.which("blender")
    if not blender:
        return "NOT INSTALLED"
    try:
        out = subprocess.check_output([blender, "--version"], text=True, timeout=5, stderr=subprocess.STDOUT)
        first = out.splitlines()[0].strip() if out.splitlines() else "unknown"
        m = re.search(r"(\d+)\.(\d+)", first)
        if m and (int(m.group(1)), int(m.group(2))) < (5, 1):
            return f"WARN ({first} — skill targets Blender 5.1+)"
        return f"OK ({first})"
    except Exception as exc:
        return f"WARN (unable to query version: {exc})"


def check_python_pkg(module_name: str, install_hint: str, optional: bool = False) -> tuple[str, bool]:
    found = importlib.util.find_spec(module_name) is not None
    if found:
        return "OK", True
    prefix = "OPTIONAL" if optional else "MISSING"
    return f"{prefix} ({install_hint})", optional


def probe_http(url: str, timeout: float = 4.0) -> str:
    if not url or "REPLACE-WITH" in url:
        return "SKIPPED (placeholder URL)"
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return f"REACHABLE (HTTP {resp.status})"
    except urllib.error.HTTPError as e:
        return f"LISTENING (HTTP {e.code})"
    except Exception as e:
        return f"UNREACHABLE ({e})"


def build_resolved_mcp_config() -> dict:
    bridge_script = (Path(__file__).resolve().parent / "trellis2_mcp_bridge.py").resolve()
    py_exec = sys.executable or "python3"
    default_export_dir = str((Path.home() / "UltraGameStudio" / "trellis_exports").resolve())
    return {
        "mcpServers": {
            "unreal-mcp": {
                "serverUrl": "http://127.0.0.1:8000/mcp"
            },
            "trellis2-colab": {
                "command": py_exec,
                "args": [str(bridge_script)],
                "env": {
                    "TRELLIS_API_URL": "https://REPLACE-WITH-TRYCLOUDFLARE-URL.trycloudflare.com",
                    "TRELLIS_API_KEY": "REPLACE-WITH-YOUR-32-CHAR-SECRET",
                    "TRELLIS_OUTPUT_DIR": default_export_dir,
                    "TRELLIS_DEFAULT_PRESET": "env_prop",
                },
            },
        }
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify Game Forge Architect v2.3 setup.")
    parser.add_argument(
        "--mode",
        choices=["a", "b", "all"],
        default="all",
        help="Validate Mode A (browser), Mode B (desktop/Blender/Colab), or all (default).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit with status 1 if any required dependency for --mode is missing.",
    )
    parser.add_argument(
        "--mcp-config",
        type=Path,
        default=DEFAULT_MCP_CONFIG,
        help=f"Path to Antigravity mcp_config.json (default: {DEFAULT_MCP_CONFIG})",
    )
    parser.add_argument(
        "--init-mcp",
        action="store_true",
        help="Print a resolved mcp_config.json (Unreal + Colab TRELLIS.2 only) with absolute paths.",
    )
    parser.add_argument(
        "--write-mcp",
        action="store_true",
        help="Write resolved mcp_config.json to --mcp-config if it does not already exist.",
    )
    args = parser.parse_args()

    if args.init_mcp or args.write_mcp:
        generated = build_resolved_mcp_config()
        rendered = json.dumps(generated, indent=2) + "\n"
        if args.write_mcp:
            target = args.mcp_config.expanduser()
            if target.exists():
                print(f"Refusing to overwrite existing {target}. Printing snippet instead:\n")
                print(rendered)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(rendered, encoding="utf-8")
                print(f"Wrote resolved MCP config to {target}")
        else:
            print(rendered)
        return

    need_b = args.mode in ("b", "all")
    missing_required: list[str] = []

    print(f"=== 1. Core Local Toolchain (mode={args.mode}) ===")
    core_tools = [
        ("git", False),
        ("node", False),
        ("python3", False),
        ("uv", not need_b),
        ("blender", not need_b),
        ("ffmpeg", True),
        ("godot", True),
    ]
    for tool, opt in core_tools:
        status, ok = check_binary(tool, optional=opt)
        print(f"  {tool:28s}: {status}")
        if not ok:
            missing_required.append(tool)
    if shutil.which("blender"):
        print(f"  {'blender version':28s}: {check_blender_version()}")

    if need_b:
        print("\n=== 2. CLI-Anything Headless Game-Dev Suite ===")
        harnesses = [
            ("cli-hub", True),
            ("cli-anything-blender", True),  # Direct bpy scripts work even before cli-anything-blender is installed
            ("cli-anything-godot", True),
            ("cli-anything-unrealinsights", True),
            ("cli-anything-renderdoc", True),
        ]
        for h, opt in harnesses:
            status, ok = check_binary(h, optional=opt)
            print(f"  {h:28s}: {status}")
            if not ok:
                missing_required.append(h)
        if os.environ.get("UNREALINSIGHTS_EXE"):
            print(f"  {'UNREALINSIGHTS_EXE':28s}: {os.environ['UNREALINSIGHTS_EXE']}")

        print("\n=== 3. Python Dependencies (Optional unless using MCP bridge / cv2 mocap) ===")
        for mod, hint, opt in [
            ("mcp", "pip install mcp (needed for trellis2_mcp_bridge.py)", True),
            ("httpx", "pip install httpx (needed for trellis2_mcp_bridge.py)", True),
            ("PIL", "pip install pillow (optional; ffmpeg fallback available)", True),
            ("cv2", "pip install opencv-python (optional; ffmpeg fallback available)", True),
            ("renderdoc", "add RenderDoc Python bindings to PYTHONPATH", True),
        ]:
            status, _ = check_python_pkg(mod, hint, optional=opt)
            print(f"  {mod:28s}: {status}")

    print("\n=== 4. Workspace Shared Kits ===")
    candidates = [
        Path.cwd() / "games" / "_shared" / "opengame-kits",
        Path.cwd().parent / "_shared" / "opengame-kits",
        Path.home() / "AI_projects" / "games" / "_shared" / "opengame-kits",
    ]
    found_kit = next((p for p in candidates if p.is_dir()), None)
    print(f"  {'opengame-kits':28s}: {'OK (' + str(found_kit) + ')' if found_kit else 'NOT DETECTED (optional)'}")

    if need_b:
        print("\n=== 5. Antigravity MCP Config & Live Endpoints (Unreal + Colab TRELLIS.2) ===")
        cfg_path = args.mcp_config.expanduser()
        if LEGACY_MCP_CONFIG.exists() and cfg_path != LEGACY_MCP_CONFIG:
            print(f"  [NOTE] Legacy config also exists at {LEGACY_MCP_CONFIG}; active config is {DEFAULT_MCP_CONFIG}.")

        if not cfg_path.exists():
            print(f"  mcp_config.json not found at {cfg_path}")
            print("  Run with --write-mcp (or --init-mcp) to generate a resolved config.")
        else:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            servers = cfg.get("mcpServers", {})
            print(f"  Config loaded : {cfg_path} ({len(servers)} servers: {list(servers.keys())})")

            for name, entry in servers.items():
                if not isinstance(entry, dict):
                    continue
                if "_comment" in entry:
                    print(f"  [WARN] '{name}' contains '_comment' key; remove for strict schema compatibility.")
                for arg in entry.get("args", []):
                    if isinstance(arg, str) and arg.startswith("~"):
                        print(f"  [WARN] '{name}' arg '{arg}' starts with '~' — MCP clients do NOT shell-expand '~'.")

            if "blender" in servers:
                print("  [NOTE] Found a 'blender' entry in mcp_config.json. This skill uses headless CLI-Anything / bpy instead.")

            if "unreal-mcp" in servers:
                ue_url = servers["unreal-mcp"].get("serverUrl") or servers["unreal-mcp"].get("url", "")
                print(f"  unreal-mcp    : {ue_url} -> {probe_http(ue_url)}")
                if ":8080/" in ue_url:
                    print("  [HINT] Unreal Engine 5.9 Unreal MCP defaults to port 8000 (http://127.0.0.1:8000/mcp).")

            if "trellis2-colab" in servers:
                env = servers["trellis2-colab"].get("env", {})
                t_url = env.get("TRELLIS_API_URL", "").rstrip("/")
                health_url = f"{t_url}/health" if t_url else ""
                print(f"  trellis2-colab: {health_url or '(unset)'} -> {probe_http(health_url)}")

    if args.strict and missing_required:
        print(f"\n[FAIL] Missing required tools for mode={args.mode}: {missing_required}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
