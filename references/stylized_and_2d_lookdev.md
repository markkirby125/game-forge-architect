# Translating the 12 CG Primitives to 2D, Pixel Art & Stylized 3D

Never apply heavy 3D photorealistic effects (raytraced reflections, froxel
volumetrics, camera shutter blur) to 2D, pixel-art, card, or stylized low-poly
games. Instead, translate the exact same **4-pass perceptual hierarchy** into
medium-native equivalents that preserve clarity and 60 FPS.

## 4-Pass Translation Table

| Pass | 3D Photorealistic PBR | Stylized / Low-Poly 3D | 2D Canvas / Pixel Art / Raycaster |
|---|---|---|---|
| **Pass 0: Color & Readability Lock** | Linear Rec. 709 + AgX/ACES + HDR buffer | Linear + **AgX** (protects saturated colors) + strict value separation (dark ground, bright actors) | Curated 16–64 color palette or 1D/3D **Color Grading LUT**; lock integer pixel scaling (`imageSmoothingEnabled = false`) and silhouette contrast |
| **Pass 1: Surface Contrast (Words 1–3)** | Procedural wear, normal maps, masked roughness | Hand-painted/triplanar gradient maps, cavity edge highlights, simplified 2-band roughness (matte vs. shiny) | Subtle surface dithering/tile noise (texture), 2D normal-map sprites for dynamic torches (normal), specular glint masks on metal/water (roughness) |
| **Pass 2: Lighting & Grounding (Words 4–8)** | Key sun, soft shadows, AO, SSS, SSR/Probes | 1 directional cel/stylized key light + crisp projected shadows, vertex-baked AO in corners, warm rim-light bounce, simple water Fresnel | Single directional palette ramp (key sun), elliptical ground contact shadows (soft shadows), wall-floor/corner darkening tiles (AO), backlit leaf/banner tint (SSS), vertical-flip water/puddle sprite reflections |
| **Pass 3: Atmosphere & Juice (Words 9–11)** | Horizon fog, selective HDR bloom, optional blur | Height-gradient depth haze, emissive-only bloom, squash-and-stretch / hitstop / speed lines | Layered parallax haze bands (fog), additive glow sprites around projectiles/torches (bloom), dash afterimages & smear frames (motion blur) |

## Readability Rules for Action & Arcade Games
1. **Gameplay Signals Outrank Atmosphere:** Player hitboxes, enemy projectiles,
   telegraph zones, and interactables MUST maintain higher luminance/chroma
   contrast than background tiles or fog.
2. **Flipbook & Video-Portrait Shortcuts (For Mixed Media):**
   - Use offline-rendered **8x8 flipbook sprites** for explosions/fire instead
     of expensive runtime fluid shaders.
   - Use muted **256x256 or 384x384 AV1/WebM looping video portraits** (~200–400 KB)
     for high-detail character comms portraits at `< 1%` GPU cost.
3. **Designer-First Sliders Still Apply:** Expose palette LUT blend, bloom/glow
   intensity, shadow opacity, hitstop duration, screen-shake strength, and
   parallax haze density in a collapsible debug drawer (`lil-gui` or DOM panel).
