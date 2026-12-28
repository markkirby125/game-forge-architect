# Verified Godot 4.8 4-Pass Look-Dev Manager (v2.3)
# Fixes three classic Godot 4 runtime traps:
#   1. Editor preview sun/environment do NOT exist at runtime (and Compatibility has zero ambient fallback).
#   2. Forward+ volumetric fog has a finite froxel frustum and MUST pair with non-volumetric distance fog.
#   3. ProjectSettings("rendering/renderer/rendering_method") ignores .mobile/.web overrides; query
#      RenderingServer.get_current_rendering_method() at runtime so Mobile/Web fallbacks actually trigger.

@tool
extends Node3D
class_name LookDevEnvironmentRig

@export_group("Pass 0: Color & Tone Mapping")
@export_enum("AgX", "ACES") var tonemap_mode: int = 0:
	set(v):
		tonemap_mode = v
		_apply_settings()
@export_range(0.4, 2.5, 0.05) var exposure: float = 1.0:
	set(v):
		exposure = v
		_apply_settings()

@export_group("Pass 2: Dominant Key Light & Shadows")
@export_range(2.0, 85.0, 0.5) var sun_elevation_deg: float = 20.0:
	set(v):
		sun_elevation_deg = v
		_apply_settings()
@export_range(-180.0, 180.0, 1.0) var sun_azimuth_deg: float = 35.0:
	set(v):
		sun_azimuth_deg = v
		_apply_settings()
@export var sun_color: Color = Color(1.0, 0.84, 0.68):
	set(v):
		sun_color = v
		_apply_settings()
@export_range(0.0, 6.0, 0.1) var sun_energy: float = 2.2:
	set(v):
		sun_energy = v
		_apply_settings()

@export_group("Pass 3: Atmosphere & Selective Glow")
@export var horizon_fog_color: Color = Color(0.84, 0.68, 0.54):
	set(v):
		horizon_fog_color = v
		_apply_settings()
@export_range(0.0, 0.05, 0.0005) var distance_fog_density: float = 0.008:
	set(v):
		distance_fog_density = v
		_apply_settings()
@export var enable_volumetric_fog_on_forward_plus: bool = true:
	set(v):
		enable_volumetric_fog_on_forward_plus = v
		_apply_settings()
@export_range(0.0, 0.1, 0.002) var volumetric_fog_density: float = 0.018:
	set(v):
		volumetric_fog_density = v
		_apply_settings()
@export_range(0.0, 2.0, 0.05) var glow_intensity: float = 0.65:
	set(v):
		glow_intensity = v
		_apply_settings()
@export_range(0.8, 3.0, 0.05) var glow_hdr_threshold: float = 1.15:
	set(v):
		glow_hdr_threshold = v
		_apply_settings()

var _world_env: WorldEnvironment
var _sun: DirectionalLight3D

func _ready() -> void:
	_ensure_nodes()
	_apply_settings()

func _ensure_nodes() -> void:
	_world_env = get_node_or_null("WorldEnvironment") as WorldEnvironment
	if _world_env == null:
		_world_env = WorldEnvironment.new()
		_world_env.name = "WorldEnvironment"
		add_child(_world_env)

	if _world_env.environment == null:
		var env := Environment.new()
		var sky := Sky.new()
		sky.sky_material = ProceduralSkyMaterial.new()
		env.background_mode = Environment.BG_SKY
		env.sky = sky
		env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
		_world_env.environment = env

	_sun = get_node_or_null("KeySunLight") as DirectionalLight3D
	if _sun == null:
		_sun = DirectionalLight3D.new()
		_sun.name = "KeySunLight"
		_sun.shadow_enabled = true
		add_child(_sun)

func _detect_rendering_method() -> String:
	if RenderingServer.has_method("get_current_rendering_method"):
		var active: String = str(RenderingServer.get_current_rendering_method())
		if not active.is_empty():
			return active
	return str(ProjectSettings.get_setting("rendering/renderer/rendering_method", "forward_plus"))

func _apply_settings() -> void:
	if _world_env == null or _sun == null or _world_env.environment == null:
		return
	var env := _world_env.environment
	var is_forward_plus := _detect_rendering_method() == "forward_plus"

	# Pass 0: Tonemapper + Exposure
	env.tonemap_mode = Environment.TONE_MAPPER_AGX if tonemap_mode == 0 else Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = exposure

	# Pass 2: Key Light + Soft Shadows + Forward+ AO/SSR
	_sun.light_color = sun_color
	_sun.light_energy = sun_energy
	_sun.shadow_bias = 0.04
	_sun.shadow_normal_bias = 1.2
	_sun.rotation_degrees = Vector3(-sun_elevation_deg, sun_azimuth_deg, 0.0)
	env.ssao_enabled = is_forward_plus
	env.ssr_enabled = is_forward_plus

	# Pass 3: Dual Fog (Always keep distance fog active so Forward+ finite volumetric fog never hard-clips)
	env.fog_enabled = true
	env.fog_light_color = horizon_fog_color
	env.fog_density = distance_fog_density
	env.volumetric_fog_enabled = is_forward_plus and enable_volumetric_fog_on_forward_plus
	env.volumetric_fog_density = volumetric_fog_density
	env.volumetric_fog_albedo = horizon_fog_color

	# Selective HDR Glow (> 1.0 threshold targets emissives only)
	env.glow_enabled = true
	env.glow_intensity = glow_intensity
	env.glow_hdr_threshold = glow_hdr_threshold
