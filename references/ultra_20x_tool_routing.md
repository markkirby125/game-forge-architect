# Google AI Ultra 20x Zero-Extra-Cost Tool Routing (v2.2)

Default every Mode B and Mode A game project to the user's **Google AI Ultra 20x**
subscription plus free local/open-source tools and **CLI-Anything** harnesses so
incremental API spend stays strictly **£0 / $0**.

## 1-to-1 Tool Routing Matrix

| Pipeline Role | Default Ultra 20x Tool (Included) | Free Local / OSS & CLI-Anything Companion (£0) | Do NOT Require |
|---|---|---|---|
| **Core Coding, Architecture & CLI/MCP Orchestration** | **Google Antigravity** (20x limits) + **Gemini** + **Jules** (async repo PRs) | Local Git + `cli-hub` (`cli-anything-hub`) + `uv` | Claude API, OpenAI API, Katana |
| **"The Bible" & Scoped Phase Docs** | **Gemini Notebook** + **30 TB Google Drive** | `SPEC.md`, `TASKS.md`, `HANDOFF.md` | Monolithic multi-billion-token context re-reads |
| **Style Anchors, Overpaints, 4-View Sheets & PBR Tiles** | **Nano Banana 3** (1,000 image gens/edits/day) | Optional `cli-anything-gimp` / `krita` / `inkscape` for 2D/UI batching | Muse Photo 2, Sunburst 2.6, Midjourney |
| **Organic & Hero 3D Meshes (Split Parts + Props)** | **Google Colab** (2,000 CCUs/mo on L4/A100/H100) + Drive HF cache | **Microsoft TRELLIS.2-4B** (MIT) + free HF read token (DINOv3 ViT-L) + free `cloudflared` Quick Tunnel (or Drive sync) | Tripo paid credits, Meshy paid credits, ngrok, Hunyuan3D (UK license exclusion) |
| **Hard-Surface Weapons, Retopo, UV/ORM Bake & Rigging** | Antigravity running shell CLI commands | **Headless Blender 5.1+** via **`cli-anything-blender`** + `blender --background --python` (`bpy`) + **Mixamo** / Rigify | Blender MCP servers, paid 3D modeling or paid auto-riggers |
| **Bespoke Animation Reference ("AI Mocap")** | **Google Flow** (25,000 credits/mo) + **Omni** (5 gens/day in Gemini app) | `scripts/slice_mocap_frames.py` (OpenCV/Pillow) | Kling 4, Muse Video 2 |
| **Music & Sound Effects** | **Lyria 4 / Lyria 3 Pro** (music) + Omni/Veo stems | Web Audio procedural synth (Mode A) + **CC0** foley packs + optional `cli-anything-audacity` | ElevenLabs paid tiers |
| **Game Engines & Web Edge Hosting** | Antigravity driving UE / Godot / Web builds | **Godot 4.8** (`cli-anything-godot`), **Unreal Engine 5.9** (built-in Unreal MCP on port `8000`), **Three.js**, **Cloudflare Workers / R2** | Vercel, paid cloud render farms |
| **CPU/GPU Profiling, Frame QA & Playtest Triage** | **Gemini Live** (screen share) / **Gemini for macOS** / 2–5 min narrated video upload | **`cli-anything-unrealinsights`** (UE `.utrace` profiling), **`cli-anything-renderdoc`** (`.rdc` GPU capture QA), OBS (`cli-anything-obs-studio`) | ChatGPT Skydive |

## Hard Billing & License Guardrails
1. **Overage Toggles Locked OFF:** Keep Antigravity AI credit overage set to
   **Never** and Gemini app extra credit usage **Off**.
2. **Colab CCU Discipline:**
   - Keep `MOUNT_GOOGLE_DRIVE = True` so TRELLIS.2-4B (~16 GB) caches once in
     `MyDrive/UltraGameStudio/.cache/huggingface` instead of re-downloading.
   - Batch 10–20 transparent PNGs per GPU session instead of booting an A100 for
     one prop.
   - Always run **Cell 7** (`STOP_AND_DISCONNECT = True`) right after export so
     `google.colab.runtime.unassign()` stops CCU burn immediately.
3. **UK Commercial Licensing Hygiene (TRELLIS.2 vs. Alternatives):**
   - Prefer **Microsoft TRELLIS.2-4B** (MIT license) over Hunyuan3D (whose
     community license excludes the UK, EU, and South Korea).
   - Always generate transparent PNGs cleanly in **Nano Banana 3** and pass
     `skip_bg_removal=True` (`preprocess_image=False`) to TRELLIS.2-4B so the
     pipeline bypasses the non-commercial `RMBG-2.0` helper cleanly.
   - Note that `nvdiffrast` uses NVIDIA's source-available research license
     (do not redistribute the training/generation pipeline itself commercially;
     exported `.glb` game meshes are used in your game pipeline).
4. **Commercial Audio Hygiene:** Lyria tracks embed SynthID watermarks and video
   models produce soft gun foley. Pair Lyria prototypes with CC0 sound packs
   (Freesound CC0, Sonniss GDC) or procedural Web Audio before commercial release.
