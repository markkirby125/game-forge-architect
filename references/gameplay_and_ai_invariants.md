# Gameplay, Simulation & AI-Driven Game Architecture Invariants

Visual polish never rescues broken feel, GC stutter, or hallucinated game state.
Lock these invariants during **Phase 1 (Architecture)** before writing content.

## 1. "The Bible" Workflow (Spatial Design Before Assets)
1. **1 Master Style Anchor:** Lock palette, weather, lighting angle, and mood
   with one Nano Banana 3 image.
2. **2D Tactical Layout First:** Draft a labelled top-down lane, cover, and
   sightline blueprint plus a **2D vertical cross-section** verifying elevation,
   stairs, rooftops, and flanking routes.
3. **Playable Graybox Blockout:** Build and playtest untextured geometry first.
   Iteration here costs almost zero tokens and prevents rebuilding final assets.
4. **Automated POI Overpaints:** Capture 12–20 camera screenshots from playable
   angles in the approved graybox, overpaint them in Nano Banana 3 against the
   style anchor, and extract reusable tileable PBR textures at the end.

## 2. Mode A: Browser Real-Time Engineering Invariants
- **Pure Headless Simulation Separation:** Keep physics, collision, wave
  spawning, and scoring in pure TypeScript modules (`src/engine/simulation.ts`)
  decoupled from DOM/Canvas/Three.js renderers so unit tests (`vitest`) run
  headlessly.
- **Zero-GC Frame Loop:** Pre-allocate fixed-size object pools (`pools.ts`) for
  projectiles, enemies, particles, and floating text at run start. Avoid `new`
  allocations and `.filter()` inside per-frame `stepRun()`.
- **Clamped Delta & Pause Safety:** Always guard `requestAnimationFrame` with
  `if (state.paused) return;` and clamp `dt = Math.min(Math.max(rawDt, 0), 0.05)`.
- **Deterministic Seeding:** Use **Mulberry32 PRNG** (`state.rng()`) — never
  `Math.random()` — for daily runs, loot drafts, and procedural waves.
- **Strict `PlatformBridge` Boundary:** Gameplay code never calls `localStorage`,
  `window.ytgame`, CrazyGames, or Poki SDKs directly; route pause, mute, save,
  and score hooks through `src/platform/bridge.ts`.
- **Unified Input Parity:** Support desktop keyboard/mouse AND mobile touch
  (floating joystick / large tap targets) from Phase 2 onward.

## 3. Mode B: Split-Part Characters, Modular Weapons & AI Mocap
- **Split-Part Organic Characters:** Isolate bare base body + separate
  orthographic 4-view sheets (front, back, left, right) at **identical scale**
  on transparent backgrounds for helmet, torso/harness, arms, pants, boots, and
  packs. Generate via TRELLIS.2-4B, inspect headlessly in Blender
  (`scripts/blender_inspect_glb.py`), rig to one shared skeleton (Mixamo /
  Rigify), weight-paint gear, and cull permanently occluded inner faces (use
  alpha/vertex-mask shaders instead of permanent deletion for swappable armor).
- **Hard-Surface Mechanical Weapons:** Build via **headless Blender**
  (`cli-anything-blender` + deterministic `bpy` scripts — never Blender MCP)
  with discrete pivoted child parts (magazine, bolt, slide, trigger, shroud) so
  reloads animate real parts cleanly.
- **Animation Strategy:** Use free Mixamo / Unreal Mannequin locomotion for
  standard walk/run/crouch cycles. Reserve **Google Flow / Omni** video-to-frame
  mocap (`scripts/slice_mocap_frames.py`) for bespoke weapon ADS, reloads, and
  hero combat poses — and critique combat readability/windup frames before wiring
  animations in-engine.

## 4. AI-First & TTRPG / Narrative Game Invariants
When building LLM-powered tabletop, tavern, or narrative games:
- **Deterministic Authoritative State vs. Generative Narrative:** Keep hard
  state (HP, gold, inventory, initiative, dice rolls, acoustics/FOV) inside a
  deterministic reducer (e.g., `boardgame.io` + `@dice-roller/rpg-dice-roller` +
  `rot-js` + `Dexie.js` debounced IndexedDB persistence).
- **Zod-Validated Structured Mutations:** Every narrative effect with mechanical
  consequences MUST emit validated JSON moves checked against real entity IDs
  before committing; reject invalid mutations rather than desyncing UI and state.
- **Scoped Context Virtualiser:** Never inject the entire campaign DB into LLM
  prompts. Virtualise only the active scene, participating entities, recent
  resolution logs (`< 1,500–2,000` tokens), and active plugin tool schemas.
- **Cloudflare Workers Edge Only (No Vercel):** Use a stateless **Hono** proxy on
  Cloudflare Workers for API key vaulting, provider normalization, and signed
  JWT module entitlements served from **Cloudflare R2** — zero local daemon bloat.
- **Namespaced Plugin Contract:** Isolate every add-on/DLC state slice under
  `G.customModuleState[plugin.id]` and preserve orphaned slices gracefully if a
  player loads a save after disabling a module.
