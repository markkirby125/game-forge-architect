# CLI-Anything Headless Game-Dev Harness Playbook (v2.2)

Always prefer **CLI-Anything** (`--json`) headless harnesses over brittle GUI
automation or unnecessary MCP servers. Always run `--help` on a subcommand if
unsure of a flag, and always pass `--json` for structured agent consumption.

---

## 1. Headless Blender (`cli-anything-blender` + `bpy`)
- **Rule:** Never install or invoke any Blender MCP server.
- **Scene/Project Work:** Use `cli-anything-blender --json` with persistent
  `*.blend-cli.json` scene contracts (clean undo/redo + Git diffable state).
- **Custom Game-Asset Operations (`bpy`):** For `.glb` QA checks, LOD
  decimation, ORM texture channel packing, tangent/bevel checks, modular weapon
  pivots, and skeletal rigging, execute deterministic scripts via:
  ```bash
  blender --background --factory-startup --python scripts/blender_inspect_glb.py -- path/to/asset.glb --max-tris 75000 --max-tex 2048 --out report.json --strict
  ```

---

## 2. Headless Godot 4.x (`cli-anything-godot`)
Use `cli-anything-godot` for project scaffolding, `.tscn` scene editing,
GDScript validation/execution, and automated export builds without opening the
Godot editor.

### Install
```bash
cli-hub install godot
# Or direct pip fallback:
# pip install git+https://github.com/HKUDS/CLI-Anything.git#subdirectory=godot/agent-harness
npx skills add HKUDS/CLI-Anything --skill cli-anything-godot -g -y
```

### Verified Command Patterns
```bash
# 1. Verify Godot binary & version
cli-anything-godot --json engine status
cli-anything-godot engine version

# 2. Scaffold & inspect a project
cli-anything-godot project create --name "My Game"
cli-anything-godot --json -p ./my-game project info
cli-anything-godot --json -p ./my-game project scenes

# 3. Author & inspect .tscn scenes headlessly
cli-anything-godot -p ./my-game scene create scenes/Level1.tscn --root-type Node3D
cli-anything-godot --json -p ./my-game scene read scenes/Level1.tscn
cli-anything-godot -p ./my-game scene add-node scenes/Level1.tscn --name Player --type CharacterBody3D --parent .

# 4. Run & validate GDScript headlessly (SceneTree scripts)
cli-anything-godot -p ./my-game script run tools/build_navmesh.gd
cli-anything-godot -p ./my-game script inline 'print(ProjectSettings.get_setting("rendering/renderer/rendering_method"))'

# 5. Inspect & build export presets
cli-anything-godot --json -p ./my-game export presets
cli-anything-godot -p ./my-game export build --preset "Windows Desktop" --output build/game.exe
```

---

## 3. Unreal Insights Automated Profiling (`cli-anything-unrealinsights`)
Use `cli-anything-unrealinsights` (Windows, requires `UnrealInsights.exe` from
your Unreal installation) to enforce the **Phase 4 `>= 60 FPS` (`<= 16.6 ms`)**
gate objectively instead of eyeballing `stat fps`.

### Prerequisites & Env Overrides (Windows)
- `UnrealInsights.exe` installed with Unreal Engine (verified on UE 5.5 with
  UE 5.3-style compatibility handling for headless timing exporters).
- Optional env vars: `UNREALINSIGHTS_EXE`, `UNREAL_TRACE_SERVER_EXE`,
  `UNREALINSIGHTS_TRACE`, and `UNREALINSIGHTS_LIVE_EXEC` (for live commands).

### Verified Command Patterns
```powershell
# 1. Verify backend & Trace Store
cli-anything-unrealinsights --json backend info
cli-anything-unrealinsights --json store info
cli-anything-unrealinsights --json store latest --set-current

# 2. Run a bounded capture against your UE project
cli-anything-unrealinsights --json capture run `
  --project "D:\Projects\MyGame\MyGame.uproject" `
  --engine-root "D:\Program Files\Epic Games\UE_5.9" `
  --output-trace "D:\captures\perf_gate.utrace" `
  --channels "default,bookmark" `
  --exec-cmd "Trace.Bookmark PerfGateStart" `
  --wait --timeout 300

# 3. Or run continuous capture across turns (use --replace if replacing an active session)
cli-anything-unrealinsights --json capture start `
  --project "D:\Projects\MyGame\MyGame.uproject" `
  --engine-root "D:\Program Files\Epic Games\UE_5.9" `
  --output-trace "D:\captures\live_session.utrace"
cli-anything-unrealinsights --json capture status
cli-anything-unrealinsights --json capture snapshot "D:\captures\"

# 4. Export CSVs & generate agent-readable bottleneck summary (top_timers + focus_threads)
#    Tip: use equals-form wildcards like --timers=* and --counter=* so UnrealInsights parses them cleanly.
cli-anything-unrealinsights --json -t "D:\captures\perf_gate.utrace" export threads "D:\out\threads.csv"
cli-anything-unrealinsights --json -t "D:\captures\perf_gate.utrace" export timer-stats "D:\out\stats.csv" --timers=*
cli-anything-unrealinsights --json -t "D:\captures\perf_gate.utrace" analyze summary --out "D:\out\summary"
```
- Note: `live stop-trace` stops trace collection without killing the UE process,
  whereas `capture stop` terminates the harness-launched process tree.

---

## 4. RenderDoc GPU Frame & 4-Pass Look-Dev QA (`cli-anything-renderdoc`)
Use `cli-anything-renderdoc` to inspect `.rdc` GPU captures headlessly—ideal
for auditing **Pass 0–3** draw calls, shadow passes, selective bloom bleed,
render-target formats (confirming HDR float buffers!), and before/after
pipeline diffs across Unreal, Godot, and browser WebGPU/WebGL builds.

### Install
```bash
pip install cli-anything-renderdoc
npx skills add HKUDS/CLI-Anything --skill cli-anything-renderdoc -g -y
```
*(Requires the `renderdoc` Python module from your local RenderDoc installation.)*

### Verified Command Patterns
```bash
# 1. Start with capture summary & draw-call counts (always run actions summary first)
cli-anything-renderdoc -c frame.rdc --json capture info
cli-anything-renderdoc -c frame.rdc --json actions summary
cli-anything-renderdoc -c frame.rdc --json actions list --draws-only

# 2. Locate specific Pass 2/3 markers (Shadows, Volumetric Fog, Bloom, ToneMap)
cli-anything-renderdoc -c frame.rdc --json actions find "Shadow"
cli-anything-renderdoc -c frame.rdc --json actions find "Bloom"

# 3. Inspect render-target format (verify HDR buffer!), output textures, & pixel luminance
cli-anything-renderdoc -c frame.rdc --json pipeline state 42
cli-anything-renderdoc -c frame.rdc textures list
cli-anything-renderdoc -c frame.rdc textures save-outputs 42 -o ./renders/
cli-anything-renderdoc -c frame.rdc textures pick 100 200

# 4. Export human-readable shaders (HLSL / GLSL / SPIR-V disasm) & hardware GPU counters
cli-anything-renderdoc -c frame.rdc pipeline shader-export 42 --stage Fragment
cli-anything-renderdoc -c frame.rdc --json counters list
cli-anything-renderdoc -c frame.rdc --json counters fetch --ids 1,2,3

# 5. Compare two events or A/B captures (writes diff JSON and prints path; use -b for second capture)
cli-anything-renderdoc -c frame_a.rdc --json pipeline diff -b frame_b.rdc

# 6. Build portable inspection bundles (appends to recipe trajectory.json via _trajectory_path)
cli-anything-renderdoc -c frame.rdc --json preview capture
```

---

## 5. On-Demand Media Harnesses via `cli-hub`
With `cli-anything-hub` and `cli-hub-meta-skill` installed, agents can discover
and add optional supporting harnesses without bloating this skill:
```bash
cli-hub search --json audio    # e.g., cli-anything-audacity (SFX cleanup / Lyria stem trims)
cli-hub search --json image    # e.g., cli-anything-gimp, cli-anything-krita, cli-anything-inkscape
cli-hub search --json video    # e.g., cli-anything-obs-studio, cli-anything-kdenlive
```
