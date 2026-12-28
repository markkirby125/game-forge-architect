---
name: game-forge-architect
description: >-
  End-to-end game development, 4-pass look-dev, and production architecture
  for 2D, 2.5D, and 3D games (Three.js r183+ WebGPU/WebGL, Godot 4.8, Unreal
  5.9, headless Blender 5.1+). Uses zero-extra-cost Google AI Ultra 20x tools
  (Colab TRELLIS.2-4B, Nano Banana 3, Flow/Omni, Lyria) and headless
  CLI-Anything harnesses. Use when designing, gray-boxing, generating 3D
  assets, upgrading PBR/lighting/post-FX, or profiling playable games. Not for
  gaming news, lore, reviews, or non-game web apps.
compatibility: >-
  Works in Google Antigravity (App/IDE/CLI), Gemini CLI, Claude Code, and
  OpenCode. Mode B desktop automation uses Python 3.10+, headless Blender 5.1+
  (cli-anything-blender / bpy), Godot 4.8 (cli-anything-godot), Unreal Engine
  5.9 (Unreal MCP + cli-anything-unrealinsights), and RenderDoc
  (cli-anything-renderdoc).
metadata:
  version: "2.3.0"
  default_stack: "google-ai-ultra-20x-cli-anything-headless"
---

# Game Forge Architect (v2.3 — Ultra 20x + CLI-Anything + 4-Pass Look-Dev)

Build playable, 60+ FPS, visually cohesive games without vague *"make it
realistic"* prompts, broken graybox geometry, wrong color-pipeline order,
fragile GUI bridges, context bloat, or surprise third-party API bills.

## Trigger Scope & Handoffs
- **Use when:** Designing, scoping, prototyping, building, rigging, optimizing,
  profiling, or upgrading visuals for any video game (browser 2D/3D, Godot 4.8,
  Unreal Engine 5.9, Unity, headless Blender pipelines, or AI-driven TTRPGs).
- **Do NOT use when:** Answering gaming news, lore, reviews, or purchase advice.
- **Handoffs:**
  - Non-game sites or SaaS dashboards -> defer to frontend design skills.
  - Pixel-matching uploaded shader/UI videos -> pair with iterative visual
    critic loops after locking gameplay here.

## Dual-Mode Execution Router
Route on turn 1 based on target platform:

| Mode | Trigger Scope | Primary Deliverable | Key Guardrails |
|---|---|---|---|
| **Mode A: Browser Playable** | HTML5 Canvas 2D, SVG/DOM card games, 2.5D raycasters, Three.js WebGPU/WebGL2 | Playable build + collapsible `lil-gui` drawer (` ` ` toggle) + keyboard & touch controls | Pure sim split, fixed-step `dt <= 0.05s` (`144Hz`-safe), zero-GC pools, Mulberry32 PRNG, Pass-0 AgX/HDR, CrazyGames/portal 4-KPI gates |
| **Mode B: Desktop Engine Pack** | Unreal 5.9, Godot 4.8, Unity, headless Blender 5.1+, multi-file TS/Cloudflare repos | Phased spec + repo scaffold (`AGENTS.md`, `SPEC.md`, `TASKS.md`, `HANDOFF.md`) + Colab TRELLIS.2-4B + CLI-Anything workflows | Zero-extra-cost Ultra 20x stack, headless CLI-Anything harnesses (NO Blender MCP), serialized UE5 MCP writes, `>= 60 FPS` gate |

## Hard Invariants (Never Violate)
1. **Zero-Extra-Spend Ultra 20x Lock:** Default strictly to Google AI Ultra 20x
   tools (Antigravity, Gemini, Jules, Nano Banana 3, Flow/Omni, Lyria, Gemini
   Notebook, Colab 2,000 CCUs + 30 TB Drive) plus free local/OSS software
   (headless Blender 5.1+, Godot 4.8, Unreal 5.9, RenderDoc, Mixamo, Microsoft
   TRELLIS.2-4B, Cloudflare Workers/R2). Never demand paid Claude, OpenAI,
   Tripo, Kling, ElevenLabs, Vercel, or ngrok keys unless explicitly requested.
   See [ultra_20x_tool_routing.md](./references/ultra_20x_tool_routing.md).
2. **CLI-Anything Headless-First Rule (NO Blender MCP):**
   - **Blender 5.1+:** Drive strictly via `cli-anything-blender --json` and
     direct `blender --background --factory-startup --python` (`bpy`) scripts
     (e.g., [blender_inspect_glb.py](./scripts/blender_inspect_glb.py)). NEVER
     install or invoke Blender MCP.
   - **Godot 4.8:** Drive project creation, `.tscn` scene editing, GDScript
     validation/execution, and export presets headlessly via
     `cli-anything-godot --json`.
   - **Profiling & GPU QA:** Use `cli-anything-unrealinsights --json` for UE
     `.utrace` CPU/frame profiling (Windows) and `cli-anything-renderdoc --json`
     for headless `.rdc` draw-call, shadow, bloom, and shader diff audits.
   - Load [cli_anything_harnesses.md](./references/cli_anything_harnesses.md) for
     exact commands.
3. **Graybox-Before-Graphics Gate:** Never generate final shaders, high-poly 3D
   assets, or volumetric lighting until movement, camera feel, sightlines, and
   the core loop pass **Phase 2 (Playable Graybox Gate)** in an untextured
   blockout.
4. **Pass-0 Color & HDR Lock (Before Lighting):** Lock Linear Rec. 709 working
   space, AgX (or ACES Filmic) display transform, HDR framebuffer, texture
   color-space tags (`sRGB` albedo/emissive; linear normal/ORM), and clean mesh
   UVs/tangents/bevels BEFORE placing lights. See
   [lookdev_4pass_pipeline.md](./references/lookdev_4pass_pipeline.md).
5. **Art-Style Proportionality:** Never force 3D volumetric fog or photorealistic
   PBR bloat onto 2D, pixel-art, or stylized arcade games. Translate the 12 CG
   primitives via [stylized_and_2d_lookdev.md](./references/stylized_and_2d_lookdev.md).
6. **Split-Part Characters, Modular Weapons & Headless Blender QA Gate:** Never
   submit a geared character as one fused mesh to 3D AI generators. Split into
   discrete parts at identical orthographic scale, pass Nano Banana 3
   transparent PNGs (`skip_bg_removal=true` — fails fast if opaque to avoid
   non-commercial `RMBG-2.0`), model mechanical weapons in headless Blender with
   separate pivoted sub-parts, and run
   `blender --background --factory-startup --python ./scripts/blender_inspect_glb.py -- <asset.glb> --out report.json --strict`
   on ALL `.glb` assets before engine import (pair with 8-angle visual sheets
   such as `games/_shared/opengame-kits/blender-qa/glb-qa.py preview` when
   available).
7. **Engine Concurrency, Workspace Reuse & API Safety:**
   - **Workspace Shared Kits:** Before writing duplicate Three.js VFX, collision,
     camera-feel, or portal-publishing helpers, check whether the workspace
     provides shared kits (e.g., `games/_shared/opengame-kits/`) and reuse them.
   - **Unreal 5.9 MCP:** Runs on port `8000` (`http://127.0.0.1:8000/mcp`) and
     executes tool calls **one at a time on the game thread** — NEVER fire
     overlapping parallel MCP writes at the same Editor instance.
   - **Three.js r183+ WebGPU:** Use `THREE.RenderPipeline` + TSL (never mix
     `EffectComposer`). Use [threejs_webgpu_lookdev_starter.ts](./templates/threejs_webgpu_lookdev_starter.ts).
   - **Godot 4.8:** Never rely on editor preview sun/environment; query
     `RenderingServer.get_current_rendering_method()` at runtime; pair finite
     volumetric fog with distant non-volumetric fog on Forward+. Use
     [godot48_lookdev_world_env.gd](./templates/godot48_lookdev_world_env.gd).
8. **Designer-First Live Sliders & 60+ FPS Gate:** Expose live tuning sliders
   (Inspector or collapsible `lil-gui` drawer toggled with `` ` ``) on every
   visual/gameplay system, reset context between phases, verify `>= 60 FPS`,
   and run a 1-second moving burst capture + trace/frame check before closing a
   visual milestone.

## 5-Phase Gated Workflow

### Phase 0: Rapid Scope & Budget Lock
- For broad requests, ask **one compact round (max 4 bullets)** locking:
  1. Mode (**A: Browser Playable** vs **B: Desktop Engine Pack** — UE 5.9 / Godot 4.8 / Headless Blender).
  2. Art Direction (**Photorealistic PBR**, **Stylized 3D**, or **2D Pixel/Vector**).
  3. Core Loop + **2 Explicit Non-Goals**.
  4. Target Hardware / Portal Budget (e.g., CrazyGames `<= 20 MB` Mobile Homepage & 4-KPI gates, Desktop `>= 60 FPS`).
- **Fast-Path Rule:** If the user says *"just build a prototype"* or supplies a
  detailed brief, state crisp defaults in 3 lines and start Phase 1.

### Phase 1: Architecture, Bible & Pipeline Lock
- Read [gameplay_and_ai_invariants.md](./references/gameplay_and_ai_invariants.md)
  and [engine_budgets_2026.md](./references/engine_budgets_2026.md).
- **Mode B:** Scaffold `AGENTS.md`, `SPEC.md`, `TASKS.md`, and `HANDOFF.md`
  from `./templates/`. For Godot projects, bootstrap and inspect `.tscn`/scripts
  via `cli-anything-godot --json`. Lock 1 style anchor + 2D top-down lane plan
  + 2D vertical cross-section before building assets.
- **Mode A:** Lock pure headless simulation separation, clamped fixed-step `dt`,
  zero-GC pools, seeded PRNG, `PlatformBridge` (standalone Basic Launch + drop-in
  SDK v3 hooks), and Pass-0 renderer setup.

### Phase 2: Playable Graybox Gate
- Deliver a playable untextured blockout with responsive controls, collision,
  `<= 1`-click entry, start -> play -> restart flow, and readable silhouettes.
- **Mode B:** Walk the approved graybox, capture 12–20 POI screenshots,
  overpaint in Nano Banana 3 against the style anchor, and register assets.
- **Gate:** Confirm core loop feels fun and clears `SPEC.md` Phase 2 Gate before
  entering Phase 3.

### Phase 3: Asset Production & 4-Pass Look-Dev
- Load [lookdev_4pass_pipeline.md](./references/lookdev_4pass_pipeline.md) (3D PBR)
  or [stylized_and_2d_lookdev.md](./references/stylized_and_2d_lookdev.md) (2D / Stylized),
  plus [cli_anything_harnesses.md](./references/cli_anything_harnesses.md) when
  running desktop harnesses.
- Execute in strict order, pausing to verify each pass:
  - **Pass 0 (Pipeline & Mesh Lock):** Linear Rec. 709, AgX/ACES, HDR target,
    sRGB/linear texture tags, UVs/tangents/bevels.
  - **Pass 1 (Surface Contrast):** Procedural wear/grime or packed ORM maps,
    normal maps, and spatially masked roughness contrast (matte vs. glossy).
  - **Pass 2 (Grounded Lighting):** 1 primary directional key light + sky/IBL
    fill, bias-tuned soft contact shadows, crevice AO, thin translucency/SSS,
    and tier-appropriate reflections (Probes/cubemaps or SSR).
  - **Pass 3 (Atmosphere, Post-FX & Sliders):** Horizon-matched fog (dual fog
    in Godot 4.8 / UE 5.9 exteriors), selective HDR bloom (WebGPU MRT emissive
    pass or HDR threshold `> 1.0`), optional motion-blur toggle (default OFF),
    and live tuning panel.
- **Mode B 3D Assets:** Route split-part organic characters and props to
  [trellis2_ultra_colab.ipynb](./notebooks/trellis2_ultra_colab.ipynb) (or
  [trellis2_mcp_bridge.py](./scripts/trellis2_mcp_bridge.py) passing explicit
  `output_dir`) and hard-surface weapons, rigs, ORM bakes, and QA checks to
  **headless Blender** (`cli-anything-blender --json` / `bpy`). Run
  [blender_inspect_glb.py](./scripts/blender_inspect_glb.py) with `--strict`
  before engine import.

### Phase 4: Verification, Performance Gate & Clean Handoff
- Load [verification_and_critic.md](./references/verification_and_critic.md) and
  [cli_anything_harnesses.md](./references/cli_anything_harnesses.md).
- Run `python3 ./scripts/verify_setup.py --mode a|b` and verify zero
  console/shader errors, `800×450` DPR=1 `>= 11px` legibility, and responsive
  touch controls (Mode A).
- Perform the **1-second moving multi-frame burst check** plus:
  - **Unreal (Windows):** Capture & summarize `.utrace` frame/timer hotspots via
    `cli-anything-unrealinsights --json analyze summary`.
  - **GPU Frame QA (UE / Godot / Web):** Inspect `.rdc` draw-call counts,
    shadow/bloom passes, and pipeline diffs via `cli-anything-renderdoc --json`.
  - **Godot Builds:** Validate scripts and build exports via `cli-anything-godot --json`.
- Verify `>= 60 FPS` and bundle/VRAM caps. Remind the user to run **Cell 7**
  (`STOP_AND_DISCONNECT = True`) in Colab right after exporting assets.

## Bundled Files Index
Load only the files needed for the current phase:
- [references/cli_anything_harnesses.md](./references/cli_anything_harnesses.md) — Verified commands for `cli-anything-blender`, `cli-anything-godot`, `cli-anything-unrealinsights`, `cli-anything-renderdoc`, and `cli-hub`.
- [references/lookdev_4pass_pipeline.md](./references/lookdev_4pass_pipeline.md) — Pass 0–3 CG look-dev stack & drop-in prompt.
- [references/ultra_20x_tool_routing.md](./references/ultra_20x_tool_routing.md) — Zero-extra-cost Ultra 20x routing, billing locks, licensing.
- [references/engine_budgets_2026.md](./references/engine_budgets_2026.md) — Three.js r183+ WebGPU, Godot 4.8, UE 5.9, headless Blender 5.1+, CrazyGames 2026 portal gates.
- [references/stylized_and_2d_lookdev.md](./references/stylized_and_2d_lookdev.md) — Translating the 12 CG primitives to 2D, Pixel Art, Stylized 3D.
- [references/gameplay_and_ai_invariants.md](./references/gameplay_and_ai_invariants.md) — Graybox Bible, zero-GC loops, split-part rigging, TTRPG/Cloudflare.
- [references/verification_and_critic.md](./references/verification_and_critic.md) — Sliders, 1-sec burst capture, RenderDoc/Insights gates, playtest critic rubric.
- `./templates/` — `AGENTS.md.tmpl`, `SPEC.md.tmpl`, `TASKS.md.tmpl`, `HANDOFF.md.tmpl`, `mcp_config.json`, `threejs_webgpu_lookdev_starter.ts`, `godot48_lookdev_world_env.gd`.
- `./scripts/` — `blender_inspect_glb.py`, `trellis2_mcp_bridge.py`, `slice_mocap_frames.py`, `verify_setup.py`.
- `./notebooks/` — `trellis2_ultra_colab.ipynb`.
