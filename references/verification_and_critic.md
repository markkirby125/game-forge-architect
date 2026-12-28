# Verification, Live Sliders, Trace/GPU Gates & Playtest Critic Rubric (v2.2)

Never declare a game phase "done" off a single static screenshot or an unprofiled
editor run. Every visual and gameplay milestone must clear these checks.

## 1. Designer-First Live Tuning Panel (Mandatory)
Every prototype or scene MUST include live runtime controls:
- **Mode A (Browser):** Collapsible `lil-gui` (or lightweight DOM debug drawer,
  collapsed by default, toggle via `` ` `` or gear button) exposing:
  - *Look-Dev:* Sun elevation/azimuth, exposure, tone-mapping mode (AgX/ACES),
    fog density/range, bloom threshold/strength, AO intensity, motion-blur toggle.
  - *Gameplay:* Player speed, acceleration/drag, camera FOV/lag, hitstop ms,
    screen-shake scale, and SDK pause/mute simulation hooks.
- **Mode B (UE 5.9 / Godot 4.8 / Unity):** Exported Inspector/Details variables
  with clamped min/max sliders and tooltips on the World Lighting, Weather,
  Weapon Feel, and Post-Process manager actors.

## 2. 1-Second Multi-Frame Moving Burst Check
Static renders hide temporal rendering bugs introduced by the 4-pass stack.
Capture a **1-second burst (8–12 frames while moving the camera and character)**
after Pass 3:
- **Web (Mode A):** Playwright headless script stepping the loop or recording
  frames while strafing/rotating the camera.
- **Godot 4.8:** Movie Maker mode or headless script/camera flythrough via
  `cli-anything-godot`.
- **Unreal 5.9:** `stat fps` + `stat unit` overlay + short Sequencer / PIE clip.

Inspect the burst specifically for:
- Shadow acne, peter-panning (floating wheels/feet), or cascade seam popping.
- Screen-Space Reflection (SSR) edge cutoffs or shimmering puddles.
- Volumetric fog smearing or sudden far-clip termination.
- Bloom bleeding onto non-emissive white walls or HUD elements.
- Z-fighting on overlapping decals, floors, or modular wall seams.

## 3. Automated Trace & GPU Frame Gates (CLI-Anything)
When optimizing or debugging rendering/performance regressions on desktop:
- **Unreal Engine CPU/Frame Profiling (`cli-anything-unrealinsights`, Windows):**
  Run `cli-anything-unrealinsights --json -t <file.utrace> analyze summary --out <dir>`
  and inspect `summary.top_timers` and `summary.focus_threads` to catch game-thread
  or render-thread spikes exceeding `16.6 ms`.
- **GPU Frame Inspection (`cli-anything-renderdoc`, UE / Godot / Web):**
  1. Run `cli-anything-renderdoc -c frame.rdc --json actions summary` to audit
     total draw calls, dispatches, and clears.
  2. Run `actions find "Shadow"` / `actions find "Bloom"` and `pipeline state <id>`
     to verify Pass-0 HDR render-target formats and selective bloom isolation.
  3. Use `pipeline diff -b frame_after.rdc` or `preview diff` to verify that a
     look-dev pass stayed within GPU budget.

## 4. Narrated Playtest Critic Loop (Zero-Cost Ultra 20x Replacement)
1. Record a **2–5 minute screen capture** of a real playtest while narrating
   every rough edge out loud (feeling heavy, sightline confusion, ADS misalignment,
   projectile clipping, frame drops).
2. Drop the video directly into **Gemini** or **Antigravity** (or use **Gemini
   Live** screen share for real-time callouts).
3. Run a **fresh-context critic pass** using this strict rubric:

| Dimension | Pass Criteria | Fail Triggers |
|---|---|---|
| **1. Core Loop & Feel** | Responsive controls, clean start->play->restart, readable win/loss feedback | Sticky collisions, unskippable dead states, forced self-death to swap loadout |
| **2. Visual Clarity & Look-Dev** | Pass-0 AgX/HDR locked, crisp figure-ground contrast, grounded shadows, emissive-only bloom | Uniform plastic materials, washed-out fog, glowing white walls, unreadable projectiles |
| **3. Technical & Perf Budget** | Sustained `>= 60 FPS` (`<= 16.6 ms`), clean Insights/RenderDoc audit, zero console/shader errors | Frame spikes on particles/fog, GC stutters, unoptimized >4K prop textures |
| **4. Animation & Collision Hygiene** | Zero foot-sliding on core locomotion, aligned ADS sights, projectiles/flares collide cleanly | Fused-mesh stretching, flares sinking through terrain, z-fighting |

## 5. Bounded Adversarial Polish Cap
Limit automated critic -> fix -> re-verify loops to **at most 3 rounds per phase**.
Each round must emit atomic, timestamped bug tickets (`[MM:SS] Defect -> Exact
File/Actor -> Fix`) and apply them in scoped single-issue commits. If an issue
persists after Round 3, escalate to the user with measured metrics instead of
spinning tokens indefinitely.
