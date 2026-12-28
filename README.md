# Game Forge Architect

An open **Agent Skill** (`agentskills.io`) for end-to-end 2D, 2.5D, and 3D game development, 4-pass real-time look-dev, headless Blender/Godot/RenderDoc/Unreal Insights automation, and zero-extra-cost 3D asset generation.

Works across **Google Antigravity (App / IDE / CLI)**, **Gemini CLI**, **Claude Code**, and **OpenCode**.

## Highlights

- **Dual-Mode Router:**
  - **Mode A (Browser Playable):** HTML5 Canvas 2D, SVG/DOM, 2.5D, and Three.js r183+ WebGPU/WebGL2 (`THREE.RenderPipeline` + TSL MRT selective bloom + AgX), with CrazyGames 2025–2026 Basic Launch / Full Launch 4-KPI gates built in.
  - **Mode B (Desktop Engine Pack):** Unreal Engine 5.9 (serialized Unreal MCP + `cli-anything-unrealinsights`), Godot 4.8 (`cli-anything-godot`), and headless Blender 5.1+ (`cli-anything-blender` + `bpy`, zero Blender MCP).
- **4-Pass Real-Time Look-Dev Pipeline:** Locks Pass-0 Linear Rec. 709 + AgX/ACES + HDR buffers *before* surface contrast, grounded lighting, horizon-matched dual fog, selective emissive bloom, and designer-first live tuning sliders.
- **Zero-Extra-Cost Google AI Ultra 20x Stack:** Routes 3D mesh generation to Microsoft **TRELLIS.2-4B** (MIT) on Google Colab (L4/A100) with a non-blocking FastAPI server, strict alpha-channel guard (never silently falls back to non-commercial `RMBG-2.0`), and Drive batch mode or free Cloudflare Quick Tunnel MCP bridge.
- **Hardened Verification Scripts:**
  - `scripts/blender_inspect_glb.py` — Headless Blender `--factory-startup` GLB QA inspector (`--out` clean JSON, `--strict` exit code, local+world+negative scale checks, `min_z` grounding, file size MB, UV & `Non-Color` map checks).
  - `scripts/slice_mocap_frames.py` — Timestamp-accurate pose frame & contact-sheet extractor (OpenCV/Pillow with automatic `ffmpeg` fallback).
  - `scripts/trellis2_mcp_bridge.py` — Stdio MCP bridge to Colab TRELLIS.2-4B with local alpha validation and friendly tunnel-recovery diagnostics.
  - `scripts/verify_setup.py` — Mode-aware (`--mode a|b|all`, `--strict`) preflight verifier and resolved `mcp_config.json` generator.

## Quick Install

### Via `skills` CLI
```bash
npx skills add markkirby125/game-forge-architect -g -y
```

### Manual Install (Antigravity / Gemini CLI / Claude Code / OpenCode)
Clone into your global skills directory so `SKILL.md` sits directly inside `game-forge-architect/`:

```bash
# Google Antigravity (Global — macOS / Linux)
git clone https://github.com/markkirby125/game-forge-architect.git \
  ~/.gemini/config/skills/game-forge-architect

# Or cross-client ~/.agents/skills/
git clone https://github.com/markkirby125/game-forge-architect.git \
  ~/.agents/skills/game-forge-architect
```

Then run the preflight check:
```bash
python3 ~/.gemini/config/skills/game-forge-architect/scripts/verify_setup.py --mode a
```

See [README_INSTALL.md](./README_INSTALL.md) for full Mode B desktop setup (CLI-Anything harnesses, Unreal 5.9 MCP, and Colab TRELLIS.2-4B).

## Repository Layout

```text
game-forge-architect/
├── SKILL.md                                   # Main Agent Skill entry point (frontmatter + 5-phase workflow)
├── README.md                                  # Project overview & quick install
├── README_INSTALL.md                          # Detailed desktop, CLI-Anything, MCP & Colab setup
├── CHANGELOG.md                               # Version history (v2.2 -> v2.3 hardening)
├── LICENSE                                    # MIT License
├── notebooks/
│   └── trellis2_ultra_colab.ipynb             # Colab TRELLIS.2-4B server + Drive batch notebook
├── references/
│   ├── cli_anything_harnesses.md              # Verified Blender, Godot, Unreal Insights & RenderDoc CLI commands
│   ├── engine_budgets_2026.md                 # Three.js r183+, Godot 4.8, UE 5.9, Blender 5.1+, CrazyGames 2026 gates
│   ├── gameplay_and_ai_invariants.md          # Graybox Bible, zero-GC loops, split-part rigging, TTRPG/Cloudflare
│   ├── lookdev_4pass_pipeline.md              # Ordered Pass 0-3 CG look-dev stack & prompt template
│   ├── stylized_and_2d_lookdev.md             # Translating the 12 CG primitives to 2D, pixel art & stylized 3D
│   ├── ultra_20x_tool_routing.md              # Zero-extra-cost Ultra 20x tool matrix & licensing guardrails
│   └── verification_and_critic.md             # Live sliders, 1-sec moving burst QA, RenderDoc/Insights & critic rubric
├── scripts/
│   ├── blender_inspect_glb.py                 # Headless Blender 5.1+ GLB QA JSON inspector
│   ├── slice_mocap_frames.py                  # Video-to-keyframe & contact-sheet slicer (cv2 + ffmpeg fallback)
│   ├── trellis2_mcp_bridge.py                 # Stdio MCP bridge for Colab TRELLIS.2-4B
│   └── verify_setup.py                        # Mode-aware toolchain preflight & MCP config generator
└── templates/
    ├── AGENTS.md.tmpl                         # Universal per-game agent guardrails
    ├── HANDOFF.md.tmpl                        # Scoped session-transfer template (<150 lines)
    ├── SPEC.md.tmpl                           # Static architecture, visual bible & Phase 2 Gate contract
    ├── TASKS.md.tmpl                          # Phased execution checklist (Phases 0-4)
    ├── godot48_lookdev_world_env.gd           # Godot 4.8 @tool 4-pass LookDevEnvironmentRig
    ├── mcp_config.json                        # Reference Unreal + Colab TRELLIS.2 MCP snippet
    └── threejs_webgpu_lookdev_starter.ts      # Three.js r183+ WebGPU RenderPipeline + MRT bloom + lil-gui starter
```

## License

MIT License — see [LICENSE](./LICENSE). Third-party open-source tools referenced by this skill (such as Blender, Godot, Three.js, CLI-Anything, and Microsoft TRELLIS.2-4B) remain subject to their respective licenses.
