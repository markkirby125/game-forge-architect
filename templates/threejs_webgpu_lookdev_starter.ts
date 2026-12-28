// Verified Three.js r183+ WebGPU 4-Pass Look-Dev Starter (v2.3)
// Uses THREE.WebGPURenderer + THREE.RenderPipeline + TSL MRT Selective Bloom + AgX + Designer-First lil-gui
// NEVER mix legacy EffectComposer into a WebGPURenderer pipeline.

import * as THREE from 'three/webgpu';
import { pass, mrt, output, emissive, renderOutput } from 'three/tsl';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { fxaa } from 'three/addons/tsl/display/FXAANode.js';
import GUI from 'lil-gui';

export interface LookDevHandles {
  renderer: THREE.WebGPURenderer;
  renderPipeline: THREE.RenderPipeline;
  sunLight: THREE.DirectionalLight;
  hemiLight: THREE.HemisphereLight;
  fog: THREE.FogExp2;
  gui: GUI;
  render: () => void;
  resize: (width: number, height: number) => void;
  setLowGraphics: (enabled: boolean) => void;
  dispose: () => void;
}

export async function initLookDevPipeline(
  container: HTMLElement,
  scene: THREE.Scene,
  camera: THREE.PerspectiveCamera,
  shadowExtent = 25
): Promise<LookDevHandles> {
  const initW = Math.max(1, container.clientWidth);
  const initH = Math.max(1, container.clientHeight);

  // === PASS 0: PIPELINE & COLOR MANAGEMENT LOCK (BEFORE ANY LIGHTING) ===
  const renderer = new THREE.WebGPURenderer({ antialias: false }); // AA handled by FXAA node post-renderOutput
  let lowGraphics = false;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(initW, initH);
  renderer.toneMapping = THREE.AgXToneMapping; // Or THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  await renderer.init();
  container.appendChild(renderer.domElement);

  // === PASS 2: GROUNDED LIGHTING (1 DOMINANT KEY LIGHT + SKY FILL) ===
  const sunLight = new THREE.DirectionalLight(0xffcfa0, 3.2);
  sunLight.castShadow = true;
  sunLight.shadow.mapSize.set(2048, 2048);
  sunLight.shadow.bias = -0.0005;
  sunLight.shadow.normalBias = 0.02;
  sunLight.shadow.camera.left = -shadowExtent;
  sunLight.shadow.camera.right = shadowExtent;
  sunLight.shadow.camera.top = shadowExtent;
  sunLight.shadow.camera.bottom = -shadowExtent;
  sunLight.shadow.camera.near = 1;
  sunLight.shadow.camera.far = Math.max(80, shadowExtent * 3.5);
  sunLight.shadow.camera.updateProjectionMatrix();
  scene.add(sunLight);

  const hemiLight = new THREE.HemisphereLight(0x8fb8e6, 0x3b2d23, 0.55);
  scene.add(hemiLight);

  // === PASS 3: ATMOSPHERE, MRT SELECTIVE BLOOM & POST-FX ORDERING ===
  const fog = new THREE.FogExp2(0xd9a87e, 0.012);
  scene.fog = fog;
  scene.background = new THREE.Color(0xd9a87e);

  const renderPipeline = new THREE.RenderPipeline(renderer);
  const scenePass = pass(scene, camera);

  // MRT emits color + emissive in a single scene pass -> sunlit white walls never bloom
  scenePass.setMRT(mrt({ output, emissive }));
  const colorTex = scenePass.getTextureNode('output');
  const emissiveTex = scenePass.getTextureNode('emissive');

  const bloomNode = bloom(emissiveTex, 0.85, 0.4, 0.0); // strength, radius, threshold (emissive buffer only)

  // HDR bloom runs BEFORE renderOutput(); LDR FXAA runs AFTER renderOutput()
  renderPipeline.outputColorTransform = false;
  renderPipeline.outputNode = fxaa(renderOutput(colorTex.add(bloomNode)));

  // === DESIGNER-FIRST LIVE TUNING DRAWER (COLLAPSED BY DEFAULT; TOGGLE WITH `) ===
  const params = {
    sunElevation: 22,
    sunAzimuth: 35,
    sunIntensity: 3.2,
    exposure: 1.0,
    fogDensity: 0.012,
    bloomStrength: 0.85,
    bloomRadius: 0.4,
    toneMapper: 'AgX' as 'AgX' | 'ACESFilmic',
    lowGraphics: false,
  };

  const updateSun = () => {
    const phi = THREE.MathUtils.degToRad(90 - params.sunElevation);
    const theta = THREE.MathUtils.degToRad(params.sunAzimuth);
    sunLight.position.setFromSphericalCoords(30, phi, theta);
    sunLight.intensity = params.sunIntensity;
  };
  updateSun();

  const setLowGraphics = (enabled: boolean) => {
    lowGraphics = enabled;
    params.lowGraphics = enabled;
    renderer.setPixelRatio(enabled ? 1 : Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = !enabled;
    sunLight.castShadow = !enabled;
  };

  const gui = new GUI({ title: 'Look-Dev Tuner (` to toggle)', width: 260 });
  gui.close();
  gui.add(params, 'sunElevation', 2, 80, 1).onChange(updateSun);
  gui.add(params, 'sunAzimuth', -180, 180, 1).onChange(updateSun);
  gui.add(params, 'sunIntensity', 0, 8, 0.1).onChange(updateSun);
  gui.add(params, 'exposure', 0.3, 2.2, 0.05).onChange((v: number) => {
    renderer.toneMappingExposure = v;
  });
  gui.add(params, 'fogDensity', 0, 0.06, 0.001).onChange((v: number) => {
    fog.density = v;
  });
  gui.add(params, 'bloomStrength', 0, 2.5, 0.05).onChange((v: number) => {
    bloomNode.strength.value = v;
  });
  gui.add(params, 'bloomRadius', 0, 1.0, 0.05).onChange((v: number) => {
    bloomNode.radius.value = v;
  });
  gui.add(params, 'toneMapper', ['AgX', 'ACESFilmic']).onChange((v: string) => {
    renderer.toneMapping = v === 'AgX' ? THREE.AgXToneMapping : THREE.ACESFilmicToneMapping;
    renderPipeline.needsUpdate = true;
  });
  gui.add(params, 'lowGraphics').name('Low GFX (4GB)').onChange(setLowGraphics);

  const onKeyDown = (e: KeyboardEvent) => {
    if (e.key === '`') {
      if (gui._closed) gui.open();
      else gui.close();
    }
  };
  window.addEventListener('keydown', onKeyDown);

  const resize = (width: number, height: number) => {
    const w = Math.max(1, width);
    const h = Math.max(1, height);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(lowGraphics ? 1 : Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(w, h);
  };

  const render = () => {
    renderPipeline.render();
  };

  const dispose = () => {
    window.removeEventListener('keydown', onKeyDown);
    gui.destroy();
    renderer.dispose();
    renderer.domElement.remove();
  };

  return { renderer, renderPipeline, sunLight, hemiLight, fog, gui, render, resize, setLowGraphics, dispose };
}
