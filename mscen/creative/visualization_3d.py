"""
3D Visualization Engine - 实时3D可视化引擎
将音乐、灯光和场景以震撼的3D效果呈现
"""

from __future__ import annotations

import json
import math
import random
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
import numpy as np


@dataclass
class Particle:
    """3D粒子"""
    position: Tuple[float, float, float]
    velocity: Tuple[float, float, float]
    color: Tuple[int, int, int]
    size: float
    lifetime: float
    energy: float


@dataclass
class LightBeam:
    """3D光束"""
    origin: Tuple[float, float, float]
    direction: Tuple[float, float, float]
    color: Tuple[int, int, int]
    intensity: float
    width: float
    length: float


@dataclass
class MusicVisualizerConfig:
    """音乐可视化配置"""
    style: str  # "waves", "bars", "particles", "galaxy", "dna", "matrix"
    color_scheme: str  # "rainbow", "neon", "sunset", "ocean", "fire"
    intensity: float  # 0-1
    camera_movement: bool  # 是否启用相机运动
    particle_count: int
    effects: List[str]  # 特效列表


class Visualization3D:
    """3D可视化引擎"""

    # 预设的可视化主题
    THEMES = {
        "宇宙漫游": {
            "style": "galaxy",
            "color_scheme": "cosmic",
            "effects": ["stardust", "nebula", "blackhole"],
            "description": "在星系间穿梭，感受宇宙的浩瀚"
        },
        "赛博朋克": {
            "style": "matrix",
            "color_scheme": "neon",
            "effects": ["digital_rain", "glitch", "hologram"],
            "description": "霓虹闪烁的未来都市"
        },
        "深海奇境": {
            "style": "waves",
            "color_scheme": "ocean",
            "effects": ["bubbles", "bioluminescence", "currents"],
            "description": "潜入神秘的深海世界"
        },
        "火焰舞动": {
            "style": "particles",
            "color_scheme": "fire",
            "effects": ["flames", "sparks", "smoke"],
            "description": "热情如火的视觉盛宴"
        },
        "DNA螺旋": {
            "style": "dna",
            "color_scheme": "rainbow",
            "effects": ["helix", "molecules", "energy_flow"],
            "description": "生命密码的优美展现"
        },
        "极光之夜": {
            "style": "aurora",
            "color_scheme": "northern_lights",
            "effects": ["aurora_waves", "star_field", "light_pillars"],
            "description": "北极光的梦幻舞蹈"
        }
    }

    def __init__(self):
        self.particles: List[Particle] = []
        self.light_beams: List[LightBeam] = []
        self.current_theme = None
        self.audio_data = None
        self.beat_detected = False
        self.energy_level = 0.0
        self.time_elapsed = 0.0

    def create_music_visualization(
        self,
        audio_features: Dict[str, Any],
        theme: Optional[str] = None
    ) -> Dict[str, Any]:
        """创建音乐可视化场景"""

        # 解析音频特征
        bpm = audio_features.get("bpm", 120)
        energy = audio_features.get("energy", 0.5)
        frequency_bands = audio_features.get("frequency_bands", [])

        # 选择或使用指定主题
        if theme and theme in self.THEMES:
            self.current_theme = self.THEMES[theme]
        else:
            # 根据音乐特征自动选择主题
            self.current_theme = self._select_theme_by_music(energy, bpm)

        # 生成可视化元素
        visualization = {
            "type": "3d_music_visualization",
            "theme": self.current_theme,
            "scene": self._create_scene(self.current_theme["style"]),
            "particles": self._generate_particles(energy, frequency_bands),
            "lights": self._generate_lights(bpm, energy),
            "camera": self._setup_camera_animation(bpm),
            "effects": self._apply_effects(self.current_theme["effects"]),
            "color_palette": self._get_color_palette(self.current_theme["color_scheme"])
        }

        # 添加节奏同步元素
        if bpm > 0:
            visualization["rhythm_sync"] = {
                "beat_interval": 60.0 / bpm,
                "pulse_objects": self._create_pulse_objects(bpm),
                "beat_effects": self._create_beat_effects(energy)
            }

        return visualization

    def create_lighting_visualization(
        self,
        lighting_data: List[Dict[str, Any]],
        room_config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """创建灯光可视化场景"""

        # 构建3D房间模型
        room = self._create_room_model(room_config)

        # 放置虚拟灯光
        virtual_lights = []
        for light_config in lighting_data:
            virtual_light = self._create_virtual_light(light_config)
            virtual_lights.append(virtual_light)

        # 计算光线追踪效果
        lighting_effects = self._calculate_lighting_effects(virtual_lights, room)

        return {
            "type": "3d_lighting_visualization",
            "room": room,
            "lights": virtual_lights,
            "effects": lighting_effects,
            "shadows": self._calculate_shadows(virtual_lights, room),
            "reflections": self._calculate_reflections(virtual_lights, room),
            "atmosphere": self._create_atmosphere_effects()
        }

    def create_immersive_experience(
        self,
        scene_description: str,
        music_data: Dict[str, Any],
        lighting_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """创建沉浸式3D体验"""

        # 生成3D场景
        scene = self._generate_scene_from_description(scene_description)

        # 同步音乐和灯光
        synchronized_elements = self._synchronize_music_and_lights(
            music_data,
            lighting_data
        )

        # 添加互动元素
        interactive_objects = self._add_interactive_elements(scene)

        # 创建环境效果
        environment = self._create_environment_effects(scene_description)

        return {
            "type": "immersive_3d_experience",
            "scene": scene,
            "synchronized": synchronized_elements,
            "interactive": interactive_objects,
            "environment": environment,
            "vr_ready": True,
            "controls": self._setup_vr_controls()
        }

    def _create_scene(self, style: str) -> Dict[str, Any]:
        """根据风格创建3D场景"""
        scenes = {
            "galaxy": {
                "skybox": "space_nebula",
                "objects": [
                    {"type": "spiral_galaxy", "position": [0, 0, -100], "rotation_speed": 0.1},
                    {"type": "star_field", "count": 10000, "spread": 500},
                    {"type": "planet", "position": [50, 20, -50], "radius": 10}
                ],
                "fog": {"color": [10, 0, 30], "density": 0.001}
            },
            "matrix": {
                "skybox": "cyber_grid",
                "objects": [
                    {"type": "digital_rain", "columns": 50, "speed": 2},
                    {"type": "data_streams", "count": 20},
                    {"type": "holographic_cubes", "count": 30, "float_speed": 0.5}
                ],
                "fog": {"color": [0, 255, 0], "density": 0.002}
            },
            "waves": {
                "skybox": "underwater",
                "objects": [
                    {"type": "wave_mesh", "resolution": 100, "amplitude": 5},
                    {"type": "fish_school", "count": 100},
                    {"type": "coral_reef", "complexity": "high"}
                ],
                "fog": {"color": [0, 50, 100], "density": 0.003}
            },
            "particles": {
                "skybox": "abstract",
                "objects": [
                    {"type": "particle_system", "count": 5000, "behavior": "swarm"},
                    {"type": "energy_orbs", "count": 20},
                    {"type": "force_fields", "count": 5}
                ],
                "fog": {"color": [255, 100, 0], "density": 0.001}
            },
            "dna": {
                "skybox": "microscopic",
                "objects": [
                    {"type": "double_helix", "length": 100, "twist_rate": 0.2},
                    {"type": "molecules", "count": 200},
                    {"type": "energy_particles", "count": 1000}
                ],
                "fog": {"color": [150, 0, 255], "density": 0.0015}
            },
            "aurora": {
                "skybox": "arctic_night",
                "objects": [
                    {"type": "aurora_curtains", "width": 200, "wave_speed": 0.3},
                    {"type": "stars", "count": 5000},
                    {"type": "snow_particles", "count": 2000}
                ],
                "fog": {"color": [0, 100, 150], "density": 0.0005}
            }
        }

        return scenes.get(style, scenes["galaxy"])

    def _generate_particles(self, energy: float, frequency_bands: List[float]) -> List[Dict[str, Any]]:
        """生成粒子系统"""
        particles = []
        particle_count = int(1000 * (1 + energy))

        for i in range(particle_count):
            # 根据频段分配粒子
            band_index = i % len(frequency_bands) if frequency_bands else 0
            band_energy = frequency_bands[band_index] if frequency_bands else energy

            particle = {
                "id": f"particle_{i}",
                "position": [
                    random.uniform(-50, 50),
                    random.uniform(-30, 30),
                    random.uniform(-50, 50)
                ],
                "velocity": [
                    random.uniform(-1, 1) * band_energy,
                    random.uniform(0, 2) * band_energy,
                    random.uniform(-1, 1) * band_energy
                ],
                "color": self._frequency_to_color(band_index, len(frequency_bands)),
                "size": random.uniform(0.1, 0.5) * (1 + band_energy),
                "lifetime": random.uniform(1, 5),
                "glow": band_energy > 0.7
            }
            particles.append(particle)

        return particles

    def _generate_lights(self, bpm: float, energy: float) -> List[Dict[str, Any]]:
        """生成动态灯光"""
        lights = []

        # 主舞台灯光
        main_light = {
            "type": "spotlight",
            "position": [0, 50, 0],
            "target": [0, 0, 0],
            "color": self._energy_to_color(energy),
            "intensity": 0.5 + energy * 0.5,
            "angle": 45,
            "animation": {
                "type": "pulse",
                "speed": bpm / 60,
                "amplitude": 0.2
            }
        }
        lights.append(main_light)

        # 环境灯光
        for i in range(8):
            angle = (math.pi * 2 * i) / 8
            ambient_light = {
                "type": "point",
                "position": [
                    math.cos(angle) * 30,
                    10,
                    math.sin(angle) * 30
                ],
                "color": self._hue_shift(self._energy_to_color(energy), i * 45),
                "intensity": 0.3 + energy * 0.2,
                "animation": {
                    "type": "orbit",
                    "speed": bpm / 120,
                    "radius": 5
                }
            }
            lights.append(ambient_light)

        # 激光灯光效果
        if energy > 0.6:
            for i in range(4):
                laser = {
                    "type": "laser",
                    "position": [random.uniform(-20, 20), 0, random.uniform(-20, 20)],
                    "direction": [random.uniform(-1, 1), 1, random.uniform(-1, 1)],
                    "color": [0, 255, 0] if i % 2 == 0 else [255, 0, 255],
                    "intensity": energy,
                    "animation": {
                        "type": "sweep",
                        "speed": bpm / 30,
                        "angle_range": 60
                    }
                }
                lights.append(laser)

        return lights

    def _create_pulse_objects(self, bpm: float) -> List[Dict[str, Any]]:
        """创建节奏脉动对象"""
        pulse_objects = []

        # 创建节奏环
        for i in range(3):
            ring = {
                "type": "rhythm_ring",
                "radius": 10 + i * 10,
                "position": [0, i * 5, 0],
                "pulse_delay": i * 0.1,
                "pulse_duration": 60 / bpm * 0.5,
                "color": [255 - i * 50, 100 + i * 50, 200],
                "glow_intensity": 2.0
            }
            pulse_objects.append(ring)

        # 创建节奏柱
        for i in range(8):
            angle = (math.pi * 2 * i) / 8
            pillar = {
                "type": "rhythm_pillar",
                "position": [math.cos(angle) * 20, 0, math.sin(angle) * 20],
                "height": 0,  # 会随节奏变化
                "max_height": 30,
                "color": self._hue_shift([255, 100, 0], i * 45),
                "response_frequency": i  # 响应不同频段
            }
            pulse_objects.append(pillar)

        return pulse_objects

    def _create_beat_effects(self, energy: float) -> List[Dict[str, Any]]:
        """创建节拍特效"""
        effects = []

        if energy > 0.7:
            # 强节拍爆炸效果
            effects.append({
                "type": "beat_explosion",
                "trigger": "kick",
                "particles": 500,
                "spread": 30,
                "duration": 0.3
            })

        if energy > 0.5:
            # 波纹效果
            effects.append({
                "type": "shockwave",
                "trigger": "snare",
                "radius": 50,
                "speed": 100,
                "color": [100, 200, 255]
            })

        # 闪光效果
        effects.append({
            "type": "flash",
            "trigger": "hihat",
            "intensity": 0.3 + energy * 0.4,
            "duration": 0.05
        })

        return effects

    def _setup_camera_animation(self, bpm: float) -> Dict[str, Any]:
        """设置相机动画"""
        return {
            "initial_position": [0, 20, 50],
            "look_at": [0, 0, 0],
            "animations": [
                {
                    "type": "orbit",
                    "radius": 50,
                    "speed": bpm / 480,  # 慢速环绕
                    "height_variation": 10
                },
                {
                    "type": "zoom",
                    "min_distance": 30,
                    "max_distance": 70,
                    "speed": bpm / 240
                },
                {
                    "type": "shake",
                    "intensity": 0.1,
                    "trigger": "bass_hit"
                }
            ],
            "fov": 75,
            "depth_of_field": {
                "enabled": True,
                "focus_distance": 50,
                "blur_amount": 0.1
            }
        }

    def _apply_effects(self, effect_names: List[str]) -> List[Dict[str, Any]]:
        """应用视觉特效"""
        effects_config = []

        effect_library = {
            "stardust": {
                "type": "particle_field",
                "density": 1000,
                "twinkle": True,
                "color_variation": 0.3
            },
            "nebula": {
                "type": "volumetric_fog",
                "colors": [[255, 0, 100], [0, 100, 255]],
                "turbulence": 0.5
            },
            "digital_rain": {
                "type": "matrix_rain",
                "characters": "01",
                "speed": 2,
                "color": [0, 255, 0]
            },
            "glitch": {
                "type": "distortion",
                "intensity": 0.2,
                "frequency": 0.1
            },
            "bubbles": {
                "type": "bubble_system",
                "count": 100,
                "rise_speed": 1,
                "pop_effect": True
            },
            "flames": {
                "type": "fire_system",
                "height": 10,
                "spread": 5,
                "color_gradient": [[255, 200, 0], [255, 50, 0]]
            },
            "aurora_waves": {
                "type": "ribbon_system",
                "wave_count": 5,
                "amplitude": 20,
                "colors": [[0, 255, 100], [255, 0, 255], [0, 100, 255]]
            }
        }

        for effect_name in effect_names:
            if effect_name in effect_library:
                effects_config.append(effect_library[effect_name])

        return effects_config

    def _frequency_to_color(self, band_index: int, total_bands: int) -> Tuple[int, int, int]:
        """将频段映射到颜色"""
        if total_bands == 0:
            return (255, 255, 255)

        hue = (band_index / total_bands) * 360
        # 简单的HSV到RGB转换
        c = 1.0
        x = c * (1 - abs((hue / 60) % 2 - 1))
        m = 0

        if hue < 60:
            r, g, b = c, x, 0
        elif hue < 120:
            r, g, b = x, c, 0
        elif hue < 180:
            r, g, b = 0, c, x
        elif hue < 240:
            r, g, b = 0, x, c
        elif hue < 300:
            r, g, b = x, 0, c
        else:
            r, g, b = c, 0, x

        return (int((r + m) * 255), int((g + m) * 255), int((b + m) * 255))

    def _energy_to_color(self, energy: float) -> Tuple[int, int, int]:
        """将能量值映射到颜色"""
        if energy < 0.3:
            # 低能量：蓝色系
            return (0, 100, 255)
        elif energy < 0.6:
            # 中能量：绿色系
            return (0, 255, 100)
        elif energy < 0.8:
            # 高能量：黄色系
            return (255, 200, 0)
        else:
            # 极高能量：红色系
            return (255, 50, 0)

    def _hue_shift(self, color: Tuple[int, int, int], shift: float) -> Tuple[int, int, int]:
        """色相偏移"""
        # 简化的色相偏移实现
        r, g, b = color
        shift_rad = math.radians(shift)

        # 简单的颜色旋转
        new_r = r * math.cos(shift_rad) - g * math.sin(shift_rad)
        new_g = r * math.sin(shift_rad) + g * math.cos(shift_rad)

        new_r = max(0, min(255, abs(new_r)))
        new_g = max(0, min(255, abs(new_g)))

        return (int(new_r), int(new_g), b)

    def _get_color_palette(self, scheme_name: str) -> Dict[str, Tuple[int, int, int]]:
        """获取颜色方案"""
        palettes = {
            "rainbow": {
                "primary": (255, 0, 0),
                "secondary": (0, 255, 0),
                "tertiary": (0, 0, 255),
                "accent": (255, 255, 0),
                "background": (20, 20, 20)
            },
            "neon": {
                "primary": (255, 0, 255),
                "secondary": (0, 255, 255),
                "tertiary": (255, 255, 0),
                "accent": (255, 0, 100),
                "background": (10, 0, 30)
            },
            "ocean": {
                "primary": (0, 150, 255),
                "secondary": (0, 200, 200),
                "tertiary": (0, 100, 150),
                "accent": (100, 255, 200),
                "background": (0, 20, 40)
            },
            "fire": {
                "primary": (255, 100, 0),
                "secondary": (255, 200, 0),
                "tertiary": (200, 50, 0),
                "accent": (255, 255, 100),
                "background": (50, 20, 0)
            },
            "cosmic": {
                "primary": (150, 0, 255),
                "secondary": (255, 0, 150),
                "tertiary": (0, 100, 255),
                "accent": (255, 255, 255),
                "background": (10, 0, 30)
            }
        }

        return palettes.get(scheme_name, palettes["rainbow"])

    def _select_theme_by_music(self, energy: float, bpm: float) -> Dict[str, Any]:
        """根据音乐特征选择主题"""
        if energy > 0.8 and bpm > 140:
            return self.THEMES["火焰舞动"]
        elif energy > 0.6 and bpm > 120:
            return self.THEMES["赛博朋克"]
        elif energy < 0.4 and bpm < 80:
            return self.THEMES["深海奇境"]
        elif bpm > 100 and bpm < 130:
            return self.THEMES["DNA螺旋"]
        elif energy < 0.5:
            return self.THEMES["极光之夜"]
        else:
            return self.THEMES["宇宙漫游"]

    def export_for_web(self, visualization_data: Dict[str, Any]) -> str:
        """导出为Web可用的JSON格式"""
        return json.dumps(visualization_data, ensure_ascii=False, indent=2)

    def export_for_vr(self, visualization_data: Dict[str, Any]) -> Dict[str, Any]:
        """导出为VR格式"""
        vr_data = visualization_data.copy()
        vr_data["vr_config"] = {
            "ipd": 0.064,  # 瞳距
            "render_scale": 1.5,  # 渲染缩放
            "foveated_rendering": True,  # 注视点渲染
            "hand_tracking": True,  # 手势追踪
            "haptic_feedback": True  # 触觉反馈
        }
        return vr_data