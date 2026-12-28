#!/usr/bin/env python3
"""Stdio MCP bridge connecting Google Antigravity to Microsoft TRELLIS.2-4B on Google Colab.

Guards:
- Rejects decimation_target < 55,000 (avoids TRELLIS.2 Issue #84 UV-unwrap crashes).
- Maps resolution (512, 1024, 1536) cleanly to valid TRELLIS.2 pipeline_type values.
- Defaults skip_bg_removal=True and verifies alpha transparency locally before uploading
  so opaque images never silently trigger non-commercial RMBG-2.0.
- Honors TRELLIS_DEFAULT_PRESET env var and explicit output_dir per call.
"""
import mimetypes
import os
from pathlib import Path

import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("trellis2-colab")

API_URL = os.environ.get("TRELLIS_API_URL", "").rstrip("/")
API_KEY = os.environ.get("TRELLIS_API_KEY", "")
DEFAULT_OUT_DIR = Path(
    os.environ.get("TRELLIS_OUTPUT_DIR", str(Path.home() / "UltraGameStudio" / "trellis_exports"))
).expanduser()

SAFE_PRESETS = {
    "hero_character_part": {"resolution": 1024, "decimation_target": 150000, "texture_size": 4096},
    "env_prop": {"resolution": 512, "decimation_target": 75000, "texture_size": 2048},
    "low_detail_clutter": {"resolution": 512, "decimation_target": 55000, "texture_size": 1024},
}

_env_preset = os.environ.get("TRELLIS_DEFAULT_PRESET", "env_prop")
DEFAULT_PRESET = _env_preset if _env_preset in SAFE_PRESETS else "env_prop"
INSPECT_SCRIPT = (Path(__file__).resolve().parent / "blender_inspect_glb.py").resolve()


def _require_config() -> None:
    if not API_URL or "REPLACE-WITH" in API_URL:
        raise ValueError(
            "Set TRELLIS_API_URL in ~/.gemini/config/mcp_config.json to your active Colab trycloudflare.com URL."
        )
    if not API_KEY or "REPLACE-WITH" in API_KEY:
        raise ValueError(
            "Set TRELLIS_API_KEY in ~/.gemini/config/mcp_config.json to match your Colab Secret."
        )


def _check_local_alpha(src: Path) -> None:
    """Fail fast before upload if skip_bg_removal=True on an opaque image (when Pillow is available)."""
    try:
        from PIL import Image
    except ImportError:
        return
    with Image.open(src) as img:
        if img.mode != "RGBA" or img.getchannel("A").getextrema()[0] >= 250:
            raise ValueError(
                f"Image '{src.name}' has no meaningful transparency while skip_bg_removal=True. "
                "Export a pre-cut transparent PNG from Nano Banana 3 first (or pass skip_bg_removal=False "
                "only for non-commercial testing, as TRELLIS.2 preprocess uses RMBG-2.0)."
            )


def _raise_friendly_http_error(exc: httpx.HTTPStatusError) -> None:
    code = exc.response.status_code
    if code in (502, 503, 530):
        raise RuntimeError(
            f"Colab Cloudflare tunnel returned HTTP {code} (expired or still booting). "
            "Re-run Cell 5 in trellis2_ultra_colab.ipynb, update TRELLIS_API_URL, and reconnect MCP."
        ) from exc
    detail = exc.response.text[:400].strip()
    raise RuntimeError(f"TRELLIS.2 server returned HTTP {code}: {detail}") from exc


@mcp.tool()
async def check_trellis_health() -> dict:
    """Verify the Colab TRELLIS.2-4B GPU server is awake, check free VRAM, and read active defaults."""
    _require_config()
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(f"{API_URL}/health")
            resp.raise_for_status()
            return resp.json()
    except httpx.HTTPStatusError as exc:
        _raise_friendly_http_error(exc)
    except httpx.ConnectError as exc:
        raise RuntimeError(
            f"Cannot connect to TRELLIS_API_URL ({API_URL}). Verify Cell 5 is running in Colab."
        ) from exc


@mcp.tool()
async def generate_glb_from_image(
    image_path: str,
    asset_name: str,
    output_dir: str | None = None,
    preset: str | None = None,
    asset_category: str = "props",
    resolution: int | None = None,
    decimation_target: int | None = None,
    texture_size: int | None = None,
    seed: int = 42,
    skip_bg_removal: bool = True,
) -> dict:
    """Convert a transparent PNG into a PBR-textured .glb mesh via Colab TRELLIS.2-4B.

    Args:
        image_path: Local path to pre-cut transparent PNG (from Nano Banana 3).
        asset_name: Output filename stem (alphanumeric, -, _).
        output_dir: Explicit destination folder in your active game repo (recommended).
        preset: 'hero_character_part' (150k tris, 4K), 'env_prop' (75k tris, 2K), or 'low_detail_clutter' (55k tris, 1K). Defaults to TRELLIS_DEFAULT_PRESET.
        asset_category: 'props' or 'characters_split' (used for Google Drive backup routing).
        resolution: Optional override (512, 1024, or 1536 -> automatically mapped to cascade).
        decimation_target: Optional override (must be >= 55000).
        texture_size: Optional override (1024, 2048, or 4096).
        seed: Deterministic generation seed (>= 0).
        skip_bg_removal: Keep True for transparent PNGs to bypass non-commercial RMBG-2.0.
    """
    _require_config()
    src = Path(image_path).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(f"Input image not found: {src}")

    chosen_preset = preset or DEFAULT_PRESET
    if chosen_preset not in SAFE_PRESETS:
        raise ValueError(f"Unknown preset '{chosen_preset}'. Choose from: {list(SAFE_PRESETS.keys())}")
    if asset_category not in ("props", "characters_split"):
        raise ValueError("asset_category must be 'props' or 'characters_split'")
    if seed < 0:
        raise ValueError("seed must be >= 0")

    if skip_bg_removal:
        _check_local_alpha(src)

    cfg = SAFE_PRESETS[chosen_preset].copy()
    if resolution is not None:
        if resolution not in (512, 1024, 1536):
            raise ValueError("resolution must be 512, 1024, or 1536")
        cfg["resolution"] = resolution
    if decimation_target is not None:
        if decimation_target < 55000:
            raise ValueError(
                "decimation_target must be >= 55000 inside TRELLIS.2 to avoid Issue #84 UV crashes. "
                "Decimate further via headless Blender 5.1+ after export."
            )
        cfg["decimation_target"] = decimation_target
    if texture_size is not None:
        if texture_size not in (1024, 2048, 4096):
            raise ValueError("texture_size must be 1024, 2048, or 4096")
        cfg["texture_size"] = texture_size

    out_root = Path(output_dir).expanduser().resolve() if output_dir else DEFAULT_OUT_DIR.resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    safe_name = "".join(c for c in asset_name if c.isalnum() or c in ("-", "_")).strip("-_")
    if not safe_name:
        safe_name = "".join(c for c in src.stem if c.isalnum() or c in ("-", "_")).strip("-_") or "asset"
    dest = out_root / f"{safe_name}.glb"
    mime_type = mimetypes.guess_type(src.name)[0] or "application/octet-stream"

    try:
        async with httpx.AsyncClient(timeout=300.0) as client:
            with open(src, "rb") as f:
                resp = await client.post(
                    f"{API_URL}/generate",
                    headers={"Authorization": f"Bearer {API_KEY}"},
                    files={"image": (src.name, f, mime_type)},
                    data={
                        "asset_name": safe_name,
                        "asset_category": asset_category,
                        "resolution": str(cfg["resolution"]),
                        "decimation_target": str(cfg["decimation_target"]),
                        "texture_size": str(cfg["texture_size"]),
                        "seed": str(seed),
                        "skip_bg_removal": "true" if skip_bg_removal else "false",
                        "remesh": "true",
                        "backup_to_drive": "true",
                    },
                )
            resp.raise_for_status()
            dest.write_bytes(resp.content)
    except httpx.HTTPStatusError as exc:
        _raise_friendly_http_error(exc)
    except httpx.ConnectError as exc:
        raise RuntimeError(
            f"Cannot connect to TRELLIS_API_URL ({API_URL}). Verify Cell 5 is running in Colab."
        ) from exc

    return {
        "status": "saved",
        "glb_path": str(dest),
        "bytes": dest.stat().st_size,
        "generation_seconds": resp.headers.get("X-Generation-Seconds"),
        "pipeline_type": resp.headers.get("X-Pipeline-Type"),
        "used_bg_removal": resp.headers.get("X-Used-Bg-Removal"),
        "preset": chosen_preset,
        "resolution": cfg["resolution"],
        "decimation_target": cfg["decimation_target"],
        "texture_size": cfg["texture_size"],
        "next_step": (
            f"blender --background --factory-startup --python {INSPECT_SCRIPT} -- {dest} --strict"
        ),
    }


if __name__ == "__main__":
    mcp.run()
