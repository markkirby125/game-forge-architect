# Changelog

## v2.3.0 (2026-12-28) — Independent Audit & Hardening Release

### Critical Fixes
- **Colab Server (`notebooks/trellis2_ultra_colab.ipynb`):** Offloaded synchronous PyTorch/o_voxel inference to `asyncio.to_thread()` inside `gpu_lock` so `/health` probes and Cloudflare Quick Tunnels no longer stall during generation.
- **Commercial Licensing Guard (`trellis2_ultra_colab.ipynb` & `scripts/trellis2_mcp_bridge.py`):** Removed silent fallback to non-commercial `RMBG-2.0` when `skip_bg_removal=True` receives an opaque image; now fails fast locally and with HTTP `400` server-side, and emits `X-Used-Bg-Removal`.
- **Godot 4.8 Template & Docs (`templates/godot48_lookdev_world_env.gd`, `references/engine_budgets_2026.md`):** Switched runtime renderer detection to `RenderingServer.get_current_rendering_method()` (fixing broken Mobile/Web fallback detection), guarded null `environment`, and fixed the documented enum name to `Environment.TONE_MAPPER_AGX`.

### Script, Template & Notebook Improvements
- **`scripts/blender_inspect_glb.py`:** Added `--out <file.json>` (avoids Blender stdout noise), `--strict` exit code, `--max-mb` file-size budget, parent/Armature world-scale and negative-scale checks, `min_z_meters` grounding, zero-size texture detection, and `Non-Color` color-space checks for PBR data maps. Standardized `--factory-startup` invocations across docs.
- **`scripts/slice_mocap_frames.py`:** Replaced integer-step FPS rounding with exact timestamp accumulation, added `--max-frames` safety cap, verified `cv2.imwrite`, and added full `ffmpeg` fallback for both frame extraction and `contact_sheet.png`.
- **`scripts/trellis2_mcp_bridge.py`:** Wired `TRELLIS_DEFAULT_PRESET` env var, MIME-type detection, actionable HTTP `502`/`503`/`530` Cloudflare tunnel errors, and resolved `blender_inspect_glb.py` paths.
- **`scripts/verify_setup.py`:** Added `--mode a|b|all`, `--strict`, Blender `>= 5.1` version check, `ffmpeg` check, and optional shared workspace kit detection.
- **`templates/threejs_webgpu_lookdev_starter.ts`:** Configured `sunLight.shadow.camera` frustum (`±25m`), zero-size container guards, `render()`, `dispose()`, 4 GB Chromebook `lowGraphics` toggle, and `` ` `` drawer toggle.
- **`notebooks/trellis2_ultra_colab.ipynb`:** Replaced double 4B VRAM load in Cell 3 with `snapshot_download` cache pre-warming, added 30s DNS retry loop for Cloudflare Quick Tunnels in Cell 5, and preserved prior `batch_manifest.json` records on resume in Cell 6.

### Documentation & Skill Hygiene
- Aligned Phases 0–4 and the Phase 2 Playable Graybox Gate across `SKILL.md`, `templates/SPEC.md.tmpl`, `templates/TASKS.md.tmpl`, and `templates/AGENTS.md.tmpl`.
- Trimmed `SKILL.md` YAML `description` by >50% to reduce always-loaded context overhead and converted internal references to verified `./` relative links.
- Updated `references/engine_budgets_2026.md` with verified 2025–2026 CrazyGames Basic Launch 4-KPI gates and Dec 2026 submission throttle rules.
- Hardened `README_INSTALL.md` to avoid destructive symlink advice over existing `~/.agents/skills` directories.

## v2.2.0 (2026-12-27)
- Initial skill pack release with Dual-Mode router, 4-pass look-dev pipeline, Ultra 20x tool routing, CLI-Anything harnesses, and Colab TRELLIS.2-4B workflow.
