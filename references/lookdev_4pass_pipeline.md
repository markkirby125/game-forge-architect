# 4-Pass Real-Time Look-Dev Pipeline (Fixed CG Stack)

Vague prompts like *"make it realistic"* fail because coding agents have no
concrete shader, material, lighting, or post-process targets. Replacing vague
adjectives with exact computer-graphics primitives works dramatically better —
**provided they are applied in the correct real-time rendering order** rather
than an offline video-reveal order.

## Critical Pipeline Corrections
1. **Color Management Goes FIRST (Pass 0), Never Last:** Flipping from raw sRGB
   to AgX or ACES Filmic after lighting shifts midtones, saturation, and
   highlight roll-off, invalidating every light and emissive value you tuned.
2. **HDR Buffer & Texture Color-Space Tags Are Mandatory:** Selective bloom
   (`threshold > 1.0`) silently does nothing on an 8-bit LDR framebuffer because
   luminance clamps at `1.0`. Likewise, normal, roughness, metalness, and AO
   maps MUST be tagged Linear (`NoColorSpace` / `sRGB OFF`); only albedo and
   emissive maps use `sRGB ON`.
3. **Spatially Masked Roughness Beats Global Values:** Realism comes from
   contrast *within* and *across* surfaces (e.g., matte dust at `0.85` next to
   masked glossy puddles at `0.08`), not uniform shininess.
4. **Geometry Prerequisites:** Tangent-space normal maps and baked AO silently
   fail on AI graybox meshes missing clean UVs, vertex tangents, or beveled
   edges. Fix mesh hygiene in Pass 0 without altering gameplay colliders.

## The 4-Pass Execution Order

### Pass 0: Pipeline, Color & Mesh Lock (Before Any Lighting)
- Lock working space to **Linear Rec. 709** (even in Blender 5.x — do NOT switch
  game asset working files to `ACEScg` or bake display transforms into albedo).
- Enable **AgX** (preferred for stylized/saturated palettes and modern Blender
  5 / Godot 4.8 / Three.js) or **ACES Filmic** display transform.
- Allocate an **HDR render target** (`HalfFloatType` on WebGL2, native
  `THREE.RenderPipeline` + TSL on WebGPU; never mix `EffectComposer` with
  `WebGPURenderer`).
- Enforce texture color-space tags (`sRGB` for albedo/emissive; linear for
  normal/ORM).
- Verify hero meshes have valid UVs, tangents, and subtle edge bevels (using
  headless Blender `scripts/blender_inspect_glb.py`).
- **Gate 0:** A `0.18` mid-grey calibration sphere renders consistently between
  Blender and the runtime engine under neutral light (optionally verify float
  RT format in `cli-anything-renderdoc`).

### Pass 1: Surface & PBR Material Contrast (Primitives 1–3)
1. **Procedural Textures / Weathering:** Add subtle world-space or UV grime,
   dust, edge wear, rust, or cracked surface variation (or packed RGB **ORM**
   textures: R=AO, G=Roughness, B=Metalness to cut texture lookups by 2/3).
2. **Normal Maps:** Apply tangent-space micro-relief (dents, panel lines, brick
   grain, road ripples) baked cleanly in headless Blender.
3. **Roughness Contrast:** Eliminate uniform "plastic" sheen by separating matte
   materials (`0.75–0.95`) from polished metal or spatially masked wet puddles
   (`0.05–0.22`).
- **Gate 1:** Silhouettes and material classes read cleanly even under neutral
  flat lighting.

### Pass 2: Grounded Lighting & Material Response (Primitives 4–8)
4. **Single Dominant Key Light:** Replace flat ambient light with one clear
   directional key light (intentional elevation angle + color temperature, e.g.,
   low warm golden-hour sun or crisp moonlit rim) plus sky/hemisphere IBL fill.
5. **Soft Contact Shadows:** Enable PCF/PCSS or cascaded soft shadows with tuned
   normal/depth bias so every tire, foot, and prop sits firmly on the ground
   with zero floating and zero shadow acne.
6. **Ambient Occlusion:** Ground every crevice and wall-floor seam using baked
   AO maps (in the ORM R-channel) plus lightweight screen-space AO (GTAO/SSAO)
   where GPU budget permits.
7. **Subsurface Scattering / Translucency:** Add cheap wrap-lighting or thin
   translucency on backlit banners, leaves, snow edges, fabric, or skin.
8. **Reflections:** Match reflection technique to target tier:
   - *Web / Mobile:* PMREM environment cubemaps + ReflectionProbes (fake wet
     puddles with masked low roughness + high `envMapIntensity`).
   - *Desktop Forward+ / UE5 / WebGPU:* ReflectionProbes + bounded SSR on water
     and wet roads.
- **Gate 2:** Zero floating props; zero shadow shimmer or SSR edge popping in a
  1-second moving camera burst.

### Pass 3: Atmosphere, Camera Finishing & Live Sliders (Primitives 9–12)
9. **Horizon-Matched Fog:** Add exponential height/distance fog tuned to the sky
   horizon color for aerial perspective. When using bounded **Volumetric Fog**
   (Godot 4.8 Forward+ or UE 5.9), ALWAYS pair it with traditional non-volumetric
   distance fog so distant terrain does not pop past the finite froxel range.
10. **Selective HDR Bloom:** Restrict bloom strictly to emissives (lamps,
    thrusters, magic cores, neon) via WebGPU MRT (`setMRT(mrt({ output, emissive }))`)
    or HDR luminance threshold `> 1.0`. Never let sunlit white walls glow.
11. **Motion Blur (Optional & Toggleable):** Default **OFF** or subtle per-object
    only (spinning wheels, melee smears, boost radial lines). Full-screen camera
    shutter blur hurts gameplay readability and induces motion sickness.
12. **Designer-First Live Sliders:** Expose sun elevation/azimuth, exposure, fog
    density/start/end, bloom threshold/strength, AO intensity, roughness boost,
    and motion-blur toggle in the engine Inspector or collapsible `lil-gui` panel.
- **Gate 3:** Sustained `>= 60 FPS` on target hardware; zero clipped whites;
  zero post-processing order mistakes (HDR passes before `renderOutput()`, LDR
  AA/grain/vignette after `renderOutput()`). Optionally audit draw-call & pass
  cost via `cli-anything-renderdoc -c frame.rdc --json actions summary`.

## Drop-In 4-Pass Look-Dev Prompt Template
```markdown
Upgrade the visual look-dev of this [ENGINE: Three.js WebGPU / Three.js WebGL2 / Godot 4.8 / Unity / Unreal 5.9] scene in 4 ordered passes. Keep gameplay colliders and camera paths unchanged, but ensure hero meshes have valid UVs, tangents, and beveled edges where needed. Target >= 60 FPS on [TARGET: Browser/Mobile OR Desktop].

Style Targets:
- Art Direction: [Photorealistic PBR / Stylized PBR]
- Mood & Key Light: [e.g., Low-angle warm golden hour / moody wet neon night]
- Material Contrast: [e.g., matte weathered paint (roughness 0.85) vs. masked glossy puddles (roughness 0.08)]
- Emissive Bloom Targets: [e.g., lamps, beacons, thrusters ONLY]

Execute in strict order and pause for inspection after each pass:
0. PIPELINE LOCK: Set Linear Rec. 709 working space, enable [AgX OR ACES Filmic] tone mapping and HDR rendering BEFORE lighting. Enforce sRGB on albedo/emissive maps and linear/NoColorSpace on normal/ORM maps. (If Three.js WebGPURenderer, use THREE.RenderPipeline + TSL; never mix EffectComposer.)
1. SURFACE PASS: Add procedural wear/noise variation or packed ORM textures, normal-map micro-relief, and spatially masked roughness contrast (matte vs. glossy).
2. LIGHTING & GROUNDING PASS: Establish 1 primary directional key light + sky/IBL fill, bias-tuned soft contact shadows, crevice AO, thin translucency on [foliage/banners/cloth], and [cubemap/probe OR SSR] reflections on [puddles/water/metal].
3. ATMOSPHERE & CAMERA PASS: Add horizon-matched fog (pair finite volumetric fog with distant non-volumetric fog in large exteriors), selective HDR bloom (WebGPU MRT emissive pass or HDR threshold > 1.0), and an optional subtle motion-blur toggle (default OFF).

REQUIRED GUARDRAILS:
- Expose live tuning sliders (Inspector or collapsible lil-gui drawer) for sun elevation, exposure, fog density/range, bloom threshold/strength, AO intensity, and motion blur.
- Report GPU/VRAM impact and verify zero shadow acne, z-fighting, or clipped highlights across a 1-second moving multi-frame burst check.
```
