# Installing `game-forge-architect` (v2.3) on Your Desktop

This skill pack follows the open **Agent Skills** specification (`agentskills.io`)
and works across **Google Antigravity (App / IDE / CLI)**, **Gemini CLI**,
**Claude Code**, and **OpenCode** — preconfigured for your **Google AI Ultra 20x
+ Headless CLI-Anything Game-Dev Suite** (`cli-anything-blender`,
`cli-anything-godot`, `cli-anything-unrealinsights`, `cli-anything-renderdoc`)
+ **Unreal Engine 5.9 / Godot 4.8 / Three.js WebGPU** at £0 / $0 extra API cost.

## 1. Install the Skill Folder
Place the `game-forge-architect/` folder so `SKILL.md` sits directly one level
inside your skill directory:

- **Google Antigravity (Global — App / IDE / CLI):**
  - macOS / Linux: `~/.gemini/config/skills/game-forge-architect/SKILL.md`
    *(Note: if `~/.gemini/skills` is symlinked to `~/.gemini/config/skills`,
    installing into `~/.gemini/config/skills/` covers both paths without
    duplication. Do NOT overwrite an existing `~/.agents/skills/` directory
    with a symlink.)*
  - Windows: `%USERPROFILE%\.gemini\config\skills\game-forge-architect\SKILL.md`
- **Cross-Client Shared Scope (Optional):**
  `~/.agents/skills/game-forge-architect/SKILL.md` (if you want OpenCode/other
  clients reading `~/.agents/skills/` to pick it up separately — avoid placing
  duplicate copies in both global roots if your client loads both).
- **Single-Workspace Scope:**
  `<your-game-repo>/.agents/skills/game-forge-architect/SKILL.md`
  *(Antigravity blocks repo-level `.agents/` configs until Workspace Trust is granted.)*

Reload skills with `/skills reload` (or restart Antigravity) and confirm it
appears in `gemini skills list` or `/skills`.

## 2. Lock Zero-Extra-Spend Guardrails (2 Minutes)
1. In **Google Antigravity** settings, set **AI credits overage = Never**.
2. In the **Gemini app** (`Settings -> Usage limits`), keep extra AI credit
   overage **Off** so rolling caps pause cleanly instead of billing extra.

## 3. Verify & Install Optional Headless CLI-Anything Harnesses (NO Blender MCP)
This skill intentionally **does not use any Blender MCP server**. Instead,
agents drive Blender, Godot, Unreal Insights, and RenderDoc deterministically
via **CLI-Anything** (`--json`) and headless `bpy` scripts:

1. **Check what is already installed (Mode A browser vs Mode B desktop):**
   ```bash
   python3 ~/.gemini/config/skills/game-forge-architect/scripts/verify_setup.py --mode a
   python3 ~/.gemini/config/skills/game-forge-architect/scripts/verify_setup.py --mode b
   ```
2. **Install only the CLI-Anything harnesses you need (Mode B):**
   ```bash
   pip install cli-anything-hub
   cli-hub install blender        # Headless Blender scene JSON contracts
   cli-hub install godot          # Headless Godot 4.x scene/GDScript/export CLI
   pip install cli-anything-renderdoc   # Headless .rdc GPU frame audits
   cli-hub install unrealinsights # Windows UE .utrace profiler
   ```
3. **Test the bundled headless Blender `.glb` QA inspector:**
   ```bash
   blender --background --factory-startup --python ~/.gemini/config/skills/game-forge-architect/scripts/blender_inspect_glb.py -- path/to/asset.glb --out /tmp/glb_qa.json --strict
   ```
   *(Note: `scripts/slice_mocap_frames.py` works with `opencv-python` + `pillow` OR automatically falls back to `ffmpeg` on PATH.)*

## 4. Wire Local MCP Servers (Optional — Unreal 5.9 & Colab TRELLIS.2 Only)
Google Antigravity reads global MCP configs from:
- **macOS / Linux:** `~/.gemini/config/mcp_config.json`
- **Windows:** `%USERPROFILE%\.gemini\config\mcp_config.json`

1. **Install Python MCP dependencies only if using the live Colab bridge:**
   ```bash
   pip install mcp httpx pillow
   ```
2. **Generate a clean, absolute-path `mcp_config.json` snippet:**
   > **Important:** MCP clients spawn stdio servers directly without a shell, so
   > `~` is NOT expanded inside `args`. Use `--init-mcp` to emit resolved paths:
   ```bash
   python3 ~/.gemini/config/skills/game-forge-architect/scripts/verify_setup.py --init-mcp
   ```
   *(Use `--write-mcp` only if `~/.gemini/config/mcp_config.json` does not exist yet; otherwise merge the printed server entries manually.)*

3. **Unreal Engine 5.9 (Built-in Unreal MCP — Default Port `8000`):**
   - Enable **Unreal MCP** in `Edit -> Plugins` (with **All Toolsets**), restart Editor.
   - Confirm `Edit -> Editor Preferences -> Agentic Workflows -> Model Context Protocol`
     uses **Port `8000`** and **Path `/mcp`** (`http://127.0.0.1:8000/mcp`).
   - Send Unreal MCP writes sequentially (game-thread serialized).

4. **Colab TRELLIS.2-4B (Zero-Cost 3D Meshes on Ultra 20x CCUs):**
   - Upload `notebooks/trellis2_ultra_colab.ipynb` to Google Colab (A100 or L4, High-RAM).
   - Add Colab Secrets: `HF_TOKEN` (after accepting gated DINOv3 ViT-L terms) and `TRELLIS_API_KEY` (>= 24 random chars).
   - **Option 1 (Zero Tunnels — Recommended):** Run Cells **1 → 5** (`START_CLOUDFLARE_TUNNEL = False`) → **Cell 6** (`RUN_DRIVE_BATCH = True`).
   - **Option 2 (Live Antigravity MCP):** Run Cells **1 → 5** (`START_CLOUDFLARE_TUNNEL = True`), paste the `https://*.trycloudflare.com` URL into `TRELLIS_API_URL`, and reconnect MCP.
   - **ALWAYS run Cell 7 (`STOP_AND_DISCONNECT = True`)** right after exporting `.glb` meshes.
