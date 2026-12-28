# Engine Rules, Rendering APIs & Performance Budgets (2026)

Match look-dev, automation harnesses, and asset budgets to the exact runtime
engine before writing code.

## 1. Three.js (r183+ WebGPU & WebGL2) + Browser Portals
- **WebGPU Post-Processing API:** Use `THREE.WebGPURenderer` + `THREE.RenderPipeline`
  (renamed from `PostProcessing` in r183) + TSL node shaders (`three/tsl`).
  NEVER mix legacy `EffectComposer` GLSL passes into a `WebGPURenderer` graph.
  See `templates/threejs_webgpu_lookdev_starter.ts`.
- **Pass Ordering on `RenderPipeline`:**
  - Set `renderPipeline.outputColorTransform = false` whenever chaining LDR effects.
  - Run HDR effects (selective bloom, GTAO) BEFORE `renderOutput()`.
  - Run LDR effects (FXAA/SMAA, film grain, vignette) AFTER `renderOutput()`.
  - Invoke `renderPipeline.render()` (not `renderer.render()`), and set
    `renderPipeline.needsUpdate = true` when swapping tone mapping or `outputNode`.
- **Selective Bloom on WebGPU:** Use Multiple Render Targets
  (`scenePass.setMRT(mrt({ output, emissive }))`) so only true emissive surfaces
  glow — never sunlit walls.
- **WebGL2 Fallback:** Allocate a `HalfFloatType` render target before enabling
  thresholded bloom (`threshold > 1.0`), guard GLSL `pow(max(1e-4, ...), exp)`
  against Metal/ANGLE HalfFloat NaNs, and set `renderer.toneMapping = THREE.AgXToneMapping`
  (or `ACESFilmicToneMapping`) in Pass 0.
- **Workspace Kit Reuse:** If the workspace includes shared Three.js kits (e.g.,
  `games/_shared/opengame-kits/three-kits/` — `VisualKit.js`, `VfxKit.js`,
  `GameFeel.js`, `CollisionProbe.js`, `HumanoidRigController.js`), reuse them
  before writing duplicate VFX, BVH collision, or camera-feel boilerplate.
- **Mandatory Web Compression (`gltf-transform`):**
  - Geometry: **Meshopt** compression.
  - Textures & HDRIs: **KTX2 / Basis Universal** (`UASTC` for normals/hero maps,
    `ETC1S` for diffuse/skyboxes) so textures stay compressed in GPU VRAM.
- **Scalability Tiers (Auto-Detect at Boot):**
  - *Ultra (Desktop WebGPU):* DPR <= 2.0, 2–3 cascade soft shadows, SSR on
    water/wet roads, SMAA/TAA, flipbook VFX.
  - *High (WebGL2 Desktop):* DPR <= 1.5, 2-cascade shadows, reflection probes, SMAA.
  - *Performance (Mobile / 4 GB Chromebook):* DPR = 1.0, shadows off or crisp
    projected contact shadow, cubemap reflections, FXAA.
- **Browser Portal & CrazyGames 2026 Qualification Gates:**
  - **CrazyGames Pipeline:** Human QA → unpaid **Basic Launch** (`>= 7 days` AND
    `>= 500 plays`, auto-closes at 21 days; 1-time Restart in first 7 days) →
    **Full Launch** (SDK v3 + Full QA). New accounts are capped at **1 game**
    in review/Basic Launch until a "proven track record" (`>= 3` QA-reviewed,
    `>= 30%` accepted); 3 consecutive QA rejections trigger a **14-day cooldown**.
  - **CrazyGames 4 Basic Launch KPIs (rolling genre-cohort benchmarked):**
    1. Average Play Time: **`10+ min`** (category-relative)
    2. Day 1 Retention: **`10–15%`** (platform top-game avg `6.7%`)
    3. 1-Minute Gameplay Conversion: **`80%+`** (`< 10s` load, `<= 20 MB` initial)
    4. Click-Through Rate (CTR): **top 20%** of Basic Launch games in category
  - **CrazyGames Technical & QA Hard Caps:** Initial load **`<= 20 MB`** for
    Mobile Homepage eligibility (`<= 50 MB` general / no-SDK cap; `<= 250 MB`
    total with SDK; `<= 1,500` files); `<= 1` click into gameplay; text
    `>= 11 px` at `800×450` (`DPR = 1`); `144Hz/165Hz` fixed-step physics; no
    custom fullscreen buttons; hide rewarded-ad CTAs during Basic Launch when
    ads are disabled. *(Check `games/_shared/opengame-kits/references/crazygames-publish.md`
    when available.)*
  - **Other Portals & Edge:** Poki target `< 8 MB` initial; YouTube Playables
    `< 15 MiB` total; Cloudflare Workers Static Assets `< 25 MiB` per file
    (ship a `< 18 MB` Stage-1 shell and stream larger assets from **Cloudflare R2**).

## 2. Headless Blender 5.1+ (`cli-anything-blender` + `bpy`, NO Blender MCP)
- **Headless-First Control Architecture:**
  - **Do NOT install or invoke Blender MCP.** Drive Blender strictly via
    **`cli-anything-blender --json`** and/or direct
    `blender --background --factory-startup --python <script.py>` invocations.
  - Track scene state in versionable `*.blend-cli.json` project contracts; fall
    back to direct `bpy` scripts for `.glb` QA, decimation/LOD export, ORM
    packing, modular weapon pivots, and skeletal rigging.
- **Color Management Trap (Blender 5.x ACES 2.0 vs. Game Working Space):**
  - Blender 5.0+ ships native **ACES 2.0** (fixing legacy ACES 1.x hue skews)
    alongside **AgX**.
  - ALWAYS keep game asset `.blend` working space in **Linear Rec. 709** (not
    `ACEScg`) and NEVER bake display view transforms into exported albedo
    textures. Leave AgX/ACES strictly to the runtime engine.
- **Mandatory Headless Blender QA Gate:** Run
  `blender --background --factory-startup --python scripts/blender_inspect_glb.py -- <file.glb> --out report.json --strict`
  on every `.glb` before engine import to verify:
  1. Triangle budget, file size (MB), world bounding box, `min_z` grounding,
     and applied local + parent world scales (zero negative/mirrored scales).
  2. Presence of UV layers, loaded non-zero textures within resolution cap,
     and `Non-Color` color-space tagging on Normal/Roughness/Metallic/ORM/AO maps.
  3. **Visual 8-Angle Inspection (when available):** Pair JSON inspection with
     textured + clay multi-angle renders (e.g., `games/_shared/opengame-kits/blender-qa/glb-qa.py preview`).
  4. **Modular Hard-Surface Weapons:** Separate pivoted child meshes for slide,
     bolt, magazine, trigger, barrel shroud, and sight rail.
  5. **Split-Part Organic Characters:** Weight-paint discrete gear pieces to one
     clean skeleton and cull permanently occluded inner body faces.

## 3. Godot 4.8 (Headless `cli-anything-godot` + Forward+ / Mobile / Web Parity)
- **Headless Automation First:** Use `cli-anything-godot --json` (see
  `references/cli_anything_harnesses.md`) to create projects, inspect/edit
  `.tscn` trees, run/validate GDScript headlessly, and build export presets.
- **Query Active Renderer Properly at Runtime:**
  - Use `RenderingServer.get_current_rendering_method()` (NOT only
    `ProjectSettings.get_setting("rendering/renderer/rendering_method")`, which
    returns the desktop default even on `.mobile` / `.web` exports!).
  - **Forward+ (`forward_plus`):** Supports Volumetric Fog, SSR, SDFGI, SSIL,
    SSAO, and screen-space contact shadows.
  - **Mobile (`mobile`) & Web Compatibility (`gl_compatibility`):** NO Volumetric
    Fog, SSR, SDFGI, or SSIL (Mobile also lacks SSAO). Fall back automatically to
    `LightmapGI`, `ReflectionProbe`, and exponential depth fog.
- **Two Classic Godot 4.8 Runtime Traps:**
  1. *Editor Preview Sun Trap:* The editor viewport's preview sun and preview
     environment do NOT exist at runtime. Always place an explicit
     `DirectionalLight3D` and `WorldEnvironment` in the scene (`templates/godot48_lookdev_world_env.gd`).
  2. *Compatibility Black-Mesh Trap:* Without a `WorldEnvironment`, Forward+ and
     Mobile fall back to default clear-color ambient, whereas **Compatibility
     adds ZERO fallback ambient** (meshes render pure black on Web!).
- **Finite Volumetric Fog Trap:** Godot 4.8's volumetric fog terminates at
  `volumetric_fog_length`. In large outdoor maps, ALWAYS pair it with standard
  non-volumetric distance fog (`fog_enabled = true`) matching the horizon color.
- **Tone Mapping:** Set `Environment.TONE_MAPPER_AGX` (or `Environment.TONE_MAPPER_ACES`)
  in Pass 0 before tuning light energy or glow.

## 4. Unreal Engine 5.9 (Unreal MCP + `cli-anything-unrealinsights` + RenderDoc)
- **Verified MCP Defaults:**
  - Endpoint: `http://127.0.0.1:8000/mcp` (Streamable HTTP, default port `8000`,
    no auth, local loopback).
  - Editor Preferences Path: `Edit -> Editor Preferences -> Agentic Workflows -> Model Context Protocol`.
  - **Game-Thread Serialization Rule:** Unreal MCP executes tool calls **one at
    a time on the game thread**. NEVER fire overlapping concurrent MCP tool
    calls at the same Editor instance; verify project/editor identity from
    `serverInfo` / `_meta` before writing scene edits.
- **Hard 60+ FPS Gate (Verified via `cli-anything-unrealinsights` & RenderDoc):**
  - Never ship or move to a second map if Medium/High presets dip below `60 FPS`
    (`<= 16.6 ms`). On Windows, automate `.utrace` capture and top-timer hotspot
    exports using `cli-anything-unrealinsights --json analyze summary`, and
    audit heavy GPU passes (shadows, volumetrics, bloom) using
    `cli-anything-renderdoc --json actions summary`.
- **Asset & Material Budgets:**
  - Props: `<= 2K` textures, `<= 75k` triangles pre-retopo (TRELLIS.2 `env_prop`),
    LOD tiers / Nanite as appropriate, instanced static meshes for clutter.
  - Hero characters/weapons: `<= 4K` textures, `<= 150k` triangles per part
    before headless Blender retopo/decimation.
  - **TRELLIS.2 Issue #84 Guard:** Keep `decimation_target >= 55000` inside
    `o_voxel.postprocess.to_glb()` to prevent UV-unwrap crashes; decimate lower
    LODs afterward in headless Blender or Unreal.
- **Volumetric Fog & Collision Hygiene:** Clamp volumetric fog view distance,
  cap shadow-casting dynamic lights per cluster, enforce collision channels so
  flares/projectiles never sink through terrain, and fix coplanar z-fighting.
