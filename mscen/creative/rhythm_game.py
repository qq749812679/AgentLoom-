"""
Rhythm Game Engine - 音乐节奏游戏引擎
将音乐创作变成互动游戏体验
"""

from __future__ import annotations

import math
import random
import time
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np


class NoteType(Enum):
    """音符类型"""
    TAP = "tap"              # 单击
    HOLD = "hold"            # 长按
    SLIDE = "slide"          # 滑动
    FLICK = "flick"          # 轻弹
    ROTATE = "rotate"        # 旋转
    DOUBLE = "double"        # 双击
    SPECIAL = "special"      # 特殊音符


class JudgmentLevel(Enum):
    """判定等级"""
    PERFECT = "perfect"      # 完美 ±30ms
    GREAT = "great"          # 极好 ±50ms
    GOOD = "good"            # 良好 ±80ms
    BAD = "bad"              # 较差 ±120ms
    MISS = "miss"            # 错过


@dataclass
class Note:
    """游戏音符"""
    id: str
    type: NoteType
    time: float              # 出现时间（毫秒）
    lane: int                # 轨道位置
    duration: float          # 持续时间（长按音符）
    color: Tuple[int, int, int]
    points: int
    special_effect: Optional[str] = None


@dataclass
class ComboEffect:
    """连击效果"""
    threshold: int           # 触发阈值
    name: str
    visual_effect: str
    audio_effect: str
    score_multiplier: float
    special_ability: Optional[str] = None


@dataclass
class GameLevel:
    """游戏关卡"""
    id: str
    name: str
    song_name: str
    artist: str
    difficulty: int          # 1-10
    bpm: float
    duration: float          # 秒
    notes: List[Note]
    background: str
    unlock_condition: Dict[str, Any]


class RhythmGameEngine:
    """节奏游戏引擎"""

    # 预设游戏模式
    GAME_MODES = {
        "classic": {
            "name": "经典模式",
            "description": "跟随节奏点击音符",
            "lanes": 4,
            "note_types": [NoteType.TAP, NoteType.HOLD],
            "judgment_window": {"perfect": 30, "great": 50, "good": 80, "bad": 120}
        },
        "pro": {
            "name": "专业模式",
            "description": "全音符类型挑战",
            "lanes": 6,
            "note_types": [NoteType.TAP, NoteType.HOLD, NoteType.SLIDE, NoteType.FLICK],
            "judgment_window": {"perfect": 20, "great": 40, "good": 60, "bad": 100}
        },
        "freestyle": {
            "name": "自由模式",
            "description": "创造你自己的节奏",
            "lanes": 8,
            "note_types": [NoteType.TAP, NoteType.SPECIAL],
            "judgment_window": {"perfect": 40, "great": 60, "good": 100, "bad": 150}
        },
        "battle": {
            "name": "对战模式",
            "description": "与其他玩家实时对战",
            "lanes": 4,
            "note_types": [NoteType.TAP, NoteType.HOLD, NoteType.DOUBLE],
            "judgment_window": {"perfect": 25, "great": 45, "good": 70, "bad": 110}
        },
        "zen": {
            "name": "禅模式",
            "description": "无压力的节奏体验",
            "lanes": 3,
            "note_types": [NoteType.TAP],
            "judgment_window": {"perfect": 50, "great": 80, "good": 120, "bad": 200}
        }
    }

    # 连击效果定义
    COMBO_EFFECTS = [
        ComboEffect(10, "火花", "spark_burst", "combo_10.wav", 1.1, None),
        ComboEffect(25, "燃烧", "fire_trail", "combo_25.wav", 1.25, "fever_time"),
        ComboEffect(50, "爆炸", "explosion", "combo_50.wav", 1.5, "score_boost"),
        ComboEffect(100, "极光", "aurora_wave", "combo_100.wav", 2.0, "invincible"),
        ComboEffect(200, "宇宙", "cosmic_storm", "combo_200.wav", 3.0, "perfect_play"),
        ComboEffect(500, "传说", "legendary_aura", "combo_500.wav", 5.0, "ultimate_mode")
    ]

    def __init__(self):
        self.current_game = None
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.perfect_count = 0
        self.great_count = 0
        self.good_count = 0
        self.bad_count = 0
        self.miss_count = 0
        self.health = 100
        self.fever_gauge = 0
        self.special_skills = []
        self.game_time = 0
        self.is_playing = False

    def analyze_music_for_game(
        self,
        audio_file: str,
        difficulty: int = 5
    ) -> GameLevel:
        """分析音乐生成游戏关卡"""

        # 音频分析（模拟）
        audio_features = self._analyze_audio(audio_file)

        # 生成音符序列
        notes = self._generate_note_sequence(audio_features, difficulty)

        # 创建关卡
        level = GameLevel(
            id=f"level_{int(time.time())}",
            name=self._generate_level_name(audio_features),
            song_name=audio_features.get("title", "未知歌曲"),
            artist=audio_features.get("artist", "未知艺术家"),
            difficulty=difficulty,
            bpm=audio_features.get("bpm", 120),
            duration=audio_features.get("duration", 180),
            notes=notes,
            background=self._select_background(audio_features),
            unlock_condition={"min_level": max(1, difficulty - 2)}
        )

        return level

    def _analyze_audio(self, audio_file: str) -> Dict[str, Any]:
        """分析音频文件（模拟实现）"""
        # 实际实现中会使用 librosa 等库进行真实分析
        return {
            "bpm": random.randint(80, 180),
            "duration": random.randint(120, 300),
            "beats": self._detect_beats(),
            "onset_times": self._detect_onsets(),
            "energy_curve": self._analyze_energy(),
            "frequency_bands": self._analyze_frequency(),
            "sections": self._detect_sections(),
            "title": "生成的歌曲",
            "artist": "AI作曲家"
        }

    def _detect_beats(self) -> List[float]:
        """检测节拍时间点"""
        beats = []
        bpm = 120
        beat_interval = 60000 / bpm  # 毫秒

        for i in range(int(180 * bpm / 60)):  # 3分钟的节拍
            beats.append(i * beat_interval)

        return beats

    def _detect_onsets(self) -> List[float]:
        """检测音符起始点"""
        onsets = []
        # 模拟音符检测
        for i in range(500):
            onset_time = random.uniform(0, 180000)  # 3分钟内随机
            onsets.append(onset_time)

        return sorted(onsets)

    def _analyze_energy(self) -> List[float]:
        """分析能量曲线"""
        # 生成模拟能量曲线
        points = 100
        energy = []

        for i in range(points):
            # 创建起伏的能量曲线
            base = 0.5 + 0.3 * math.sin(i * 0.1)
            variation = random.uniform(-0.1, 0.1)
            energy.append(max(0, min(1, base + variation)))

        return energy

    def _analyze_frequency(self) -> Dict[str, List[float]]:
        """分析频率带"""
        return {
            "bass": [random.uniform(0.3, 0.8) for _ in range(100)],
            "mid": [random.uniform(0.4, 0.7) for _ in range(100)],
            "treble": [random.uniform(0.5, 0.9) for _ in range(100)]
        }

    def _detect_sections(self) -> List[Dict[str, Any]]:
        """检测歌曲段落"""
        return [
            {"type": "intro", "start": 0, "end": 15000},
            {"type": "verse", "start": 15000, "end": 45000},
            {"type": "chorus", "start": 45000, "end": 75000},
            {"type": "verse", "start": 75000, "end": 105000},
            {"type": "chorus", "start": 105000, "end": 135000},
            {"type": "bridge", "start": 135000, "end": 150000},
            {"type": "chorus", "start": 150000, "end": 170000},
            {"type": "outro", "start": 170000, "end": 180000}
        ]

    def _generate_note_sequence(
        self,
        audio_features: Dict[str, Any],
        difficulty: int
    ) -> List[Note]:
        """根据音频特征生成音符序列"""
        notes = []
        beats = audio_features.get("beats", [])
        energy_curve = audio_features.get("energy_curve", [])
        sections = audio_features.get("sections", [])

        # 根据难度调整音符密度
        note_density = 0.3 + (difficulty / 10) * 0.6

        for i, beat_time in enumerate(beats):
            if random.random() < note_density:
                # 根据段落类型调整音符
                section = self._get_current_section(beat_time, sections)
                note_type = self._select_note_type(section, difficulty)

                # 根据能量选择轨道
                energy_index = min(int(i * len(energy_curve) / len(beats)), len(energy_curve) - 1)
                energy = energy_curve[energy_index]
                lane = self._energy_to_lane(energy, difficulty)

                # 创建音符
                note = Note(
                    id=f"note_{i}",
                    type=note_type,
                    time=beat_time,
                    lane=lane,
                    duration=self._get_note_duration(note_type, audio_features["bpm"]),
                    color=self._get_note_color(note_type, section),
                    points=self._calculate_note_points(note_type, difficulty),
                    special_effect=self._get_special_effect(section, energy)
                )
                notes.append(note)

        return notes

    def _get_current_section(
        self,
        time: float,
        sections: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """获取当前时间所在的段落"""
        for section in sections:
            if section["start"] <= time < section["end"]:
                return section
        return sections[0] if sections else {"type": "unknown"}

    def _select_note_type(self, section: Dict[str, Any], difficulty: int) -> NoteType:
        """根据段落和难度选择音符类型"""
        section_type = section.get("type", "verse")

        if difficulty <= 3:
            # 简单难度：只有单击
            return NoteType.TAP
        elif difficulty <= 5:
            # 中等难度：单击和长按
            if section_type == "chorus":
                return random.choice([NoteType.TAP, NoteType.HOLD])
            return NoteType.TAP
        elif difficulty <= 7:
            # 困难：添加滑动
            if section_type == "chorus":
                return random.choice([NoteType.TAP, NoteType.HOLD, NoteType.SLIDE])
            elif section_type == "bridge":
                return random.choice([NoteType.SLIDE, NoteType.FLICK])
            return random.choice([NoteType.TAP, NoteType.HOLD])
        else:
            # 专家：所有类型
            if section_type == "chorus":
                return random.choice([NoteType.TAP, NoteType.HOLD, NoteType.SLIDE, NoteType.DOUBLE])
            elif section_type == "bridge":
                return random.choice([NoteType.FLICK, NoteType.ROTATE, NoteType.SPECIAL])
            return random.choice(list(NoteType))

    def _energy_to_lane(self, energy: float, difficulty: int) -> int:
        """根据能量值确定轨道"""
        max_lanes = min(4 + difficulty // 2, 8)
        lane = int(energy * max_lanes)
        return max(0, min(lane, max_lanes - 1))

    def _get_note_duration(self, note_type: NoteType, bpm: float) -> float:
        """获取音符持续时间"""
        beat_duration = 60000 / bpm  # 一拍的毫秒数

        if note_type == NoteType.HOLD:
            return random.uniform(beat_duration, beat_duration * 4)
        elif note_type == NoteType.SLIDE:
            return random.uniform(beat_duration * 2, beat_duration * 4)
        else:
            return 0

    def _get_note_color(self, note_type: NoteType, section: Dict[str, Any]) -> Tuple[int, int, int]:
        """获取音符颜色"""
        colors = {
            NoteType.TAP: (100, 200, 255),      # 蓝色
            NoteType.HOLD: (255, 200, 100),     # 橙色
            NoteType.SLIDE: (200, 255, 100),    # 绿色
            NoteType.FLICK: (255, 100, 200),    # 粉色
            NoteType.ROTATE: (200, 100, 255),   # 紫色
            NoteType.DOUBLE: (255, 255, 100),   # 黄色
            NoteType.SPECIAL: (255, 100, 100)   # 红色
        }

        base_color = colors.get(note_type, (255, 255, 255))

        # 根据段落调整亮度
        if section.get("type") == "chorus":
            # 副歌部分更亮
            return tuple(min(255, c + 50) for c in base_color)

        return base_color

    def _calculate_note_points(self, note_type: NoteType, difficulty: int) -> int:
        """计算音符分值"""
        base_points = {
            NoteType.TAP: 100,
            NoteType.HOLD: 200,
            NoteType.SLIDE: 300,
            NoteType.FLICK: 250,
            NoteType.ROTATE: 400,
            NoteType.DOUBLE: 150,
            NoteType.SPECIAL: 500
        }

        points = base_points.get(note_type, 100)
        return int(points * (1 + difficulty * 0.1))

    def _get_special_effect(self, section: Dict[str, Any], energy: float) -> Optional[str]:
        """获取特殊效果"""
        if section.get("type") == "chorus" and energy > 0.8:
            return "golden_note"
        elif section.get("type") == "bridge":
            return "rainbow_trail"
        elif energy > 0.9:
            return "star_burst"
        return None

    def _generate_level_name(self, audio_features: Dict[str, Any]) -> str:
        """生成关卡名称"""
        bpm = audio_features.get("bpm", 120)

        if bpm < 80:
            speed = "悠闲"
        elif bpm < 120:
            speed = "轻快"
        elif bpm < 160:
            speed = "激烈"
        else:
            speed = "狂热"

        themes = ["节奏", "旋律", "和声", "律动", "节拍"]
        adjectives = ["梦幻", "电音", "古典", "摇滚", "爵士"]

        return f"{random.choice(adjectives)}的{speed}{random.choice(themes)}"

    def _select_background(self, audio_features: Dict[str, Any]) -> str:
        """选择背景主题"""
        energy_avg = np.mean(audio_features.get("energy_curve", [0.5]))

        if energy_avg < 0.3:
            return "calm_ocean"
        elif energy_avg < 0.5:
            return "forest_glade"
        elif energy_avg < 0.7:
            return "neon_city"
        elif energy_avg < 0.9:
            return "volcanic_crater"
        else:
            return "cosmic_nebula"

    def play_game(self, level: GameLevel, mode: str = "classic") -> None:
        """开始游戏"""
        self.current_game = {
            "level": level,
            "mode": self.GAME_MODES[mode],
            "start_time": time.time(),
            "notes_hit": 0,
            "notes_total": len(level.notes)
        }

        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.health = 100
        self.fever_gauge = 0
        self.is_playing = True

        # 初始化判定计数
        self.perfect_count = 0
        self.great_count = 0
        self.good_count = 0
        self.bad_count = 0
        self.miss_count = 0

    def hit_note(self, note_id: str, hit_time: float) -> Dict[str, Any]:
        """处理音符击中"""
        if not self.current_game or not self.is_playing:
            return {"success": False, "message": "游戏未开始"}

        # 查找音符
        level = self.current_game["level"]
        note = next((n for n in level.notes if n.id == note_id), None)

        if not note:
            return {"success": False, "message": "音符不存在"}

        # 计算时间差
        time_diff = abs(hit_time - note.time)

        # 判定
        judgment = self._judge_timing(time_diff, self.current_game["mode"])

        # 更新分数和连击
        score_gained = self._calculate_score(note, judgment)
        self._update_combo(judgment)

        # 更新统计
        self._update_statistics(judgment)

        # 检查特殊效果
        special_bonus = self._check_special_effects(note, judgment)

        # 更新生命值
        self._update_health(judgment)

        # 检查fever模式
        fever_activated = self._update_fever(judgment)

        return {
            "success": True,
            "judgment": judgment.value,
            "score_gained": score_gained,
            "combo": self.combo,
            "special_bonus": special_bonus,
            "fever_activated": fever_activated,
            "health": self.health,
            "animation": self._get_hit_animation(judgment, note)
        }

    def _judge_timing(self, time_diff: float, mode: Dict[str, Any]) -> JudgmentLevel:
        """判定时间准确度"""
        windows = mode["judgment_window"]

        if time_diff <= windows["perfect"]:
            return JudgmentLevel.PERFECT
        elif time_diff <= windows["great"]:
            return JudgmentLevel.GREAT
        elif time_diff <= windows["good"]:
            return JudgmentLevel.GOOD
        elif time_diff <= windows["bad"]:
            return JudgmentLevel.BAD
        else:
            return JudgmentLevel.MISS

    def _calculate_score(self, note: Note, judgment: JudgmentLevel) -> int:
        """计算得分"""
        judgment_multiplier = {
            JudgmentLevel.PERFECT: 1.0,
            JudgmentLevel.GREAT: 0.8,
            JudgmentLevel.GOOD: 0.5,
            JudgmentLevel.BAD: 0.2,
            JudgmentLevel.MISS: 0
        }

        base_score = note.points * judgment_multiplier[judgment]

        # 连击加成
        combo_multiplier = 1 + min(self.combo * 0.01, 1.0)  # 最多2倍

        # Fever加成
        fever_multiplier = 2.0 if self.fever_gauge >= 100 else 1.0

        final_score = int(base_score * combo_multiplier * fever_multiplier)
        self.score += final_score

        return final_score

    def _update_combo(self, judgment: JudgmentLevel):
        """更新连击"""
        if judgment in [JudgmentLevel.PERFECT, JudgmentLevel.GREAT, JudgmentLevel.GOOD]:
            self.combo += 1
            self.max_combo = max(self.max_combo, self.combo)
        elif judgment in [JudgmentLevel.BAD, JudgmentLevel.MISS]:
            self.combo = 0

    def _update_statistics(self, judgment: JudgmentLevel):
        """更新统计数据"""
        if judgment == JudgmentLevel.PERFECT:
            self.perfect_count += 1
        elif judgment == JudgmentLevel.GREAT:
            self.great_count += 1
        elif judgment == JudgmentLevel.GOOD:
            self.good_count += 1
        elif judgment == JudgmentLevel.BAD:
            self.bad_count += 1
        elif judgment == JudgmentLevel.MISS:
            self.miss_count += 1

    def _check_special_effects(self, note: Note, judgment: JudgmentLevel) -> Optional[Dict[str, Any]]:
        """检查特殊效果"""
        if note.special_effect and judgment == JudgmentLevel.PERFECT:
            if note.special_effect == "golden_note":
                return {"type": "score_burst", "multiplier": 3}
            elif note.special_effect == "rainbow_trail":
                return {"type": "fever_boost", "amount": 20}
            elif note.special_effect == "star_burst":
                return {"type": "health_restore", "amount": 10}

        # 检查连击奖励
        for combo_effect in self.COMBO_EFFECTS:
            if self.combo == combo_effect.threshold:
                return {
                    "type": "combo_milestone",
                    "effect": combo_effect.name,
                    "multiplier": combo_effect.score_multiplier
                }

        return None

    def _update_health(self, judgment: JudgmentLevel):
        """更新生命值"""
        health_change = {
            JudgmentLevel.PERFECT: 2,
            JudgmentLevel.GREAT: 1,
            JudgmentLevel.GOOD: 0,
            JudgmentLevel.BAD: -5,
            JudgmentLevel.MISS: -10
        }

        self.health += health_change[judgment]
        self.health = max(0, min(100, self.health))

        if self.health <= 0:
            self._game_over()

    def _update_fever(self, judgment: JudgmentLevel) -> bool:
        """更新Fever槽"""
        fever_change = {
            JudgmentLevel.PERFECT: 10,
            JudgmentLevel.GREAT: 5,
            JudgmentLevel.GOOD: 2,
            JudgmentLevel.BAD: -10,
            JudgmentLevel.MISS: -20
        }

        previous_fever = self.fever_gauge
        self.fever_gauge += fever_change[judgment]
        self.fever_gauge = max(0, min(100, self.fever_gauge))

        # 检查是否激活Fever
        return previous_fever < 100 and self.fever_gauge >= 100

    def _get_hit_animation(self, judgment: JudgmentLevel, note: Note) -> Dict[str, Any]:
        """获取击中动画"""
        animations = {
            JudgmentLevel.PERFECT: {
                "type": "perfect_burst",
                "color": (255, 215, 0),  # 金色
                "particles": 50,
                "duration": 500
            },
            JudgmentLevel.GREAT: {
                "type": "great_flash",
                "color": (100, 200, 255),  # 蓝色
                "particles": 30,
                "duration": 400
            },
            JudgmentLevel.GOOD: {
                "type": "good_pop",
                "color": (100, 255, 100),  # 绿色
                "particles": 20,
                "duration": 300
            },
            JudgmentLevel.BAD: {
                "type": "bad_shake",
                "color": (255, 100, 100),  # 红色
                "particles": 10,
                "duration": 200
            },
            JudgmentLevel.MISS: {
                "type": "miss_fade",
                "color": (128, 128, 128),  # 灰色
                "particles": 0,
                "duration": 100
            }
        }

        animation = animations[judgment].copy()

        # 添加音符特效
        if note.special_effect:
            animation["special"] = note.special_effect

        return animation

    def _game_over(self):
        """游戏结束"""
        self.is_playing = False

        # 计算最终成绩
        total_notes = self.current_game["notes_total"]
        accuracy = (
            (self.perfect_count * 1.0 +
             self.great_count * 0.8 +
             self.good_count * 0.5 +
             self.bad_count * 0.2) / total_notes * 100
        ) if total_notes > 0 else 0

        # 评级
        if accuracy >= 95:
            rank = "S"
        elif accuracy >= 90:
            rank = "A"
        elif accuracy >= 80:
            rank = "B"
        elif accuracy >= 70:
            rank = "C"
        else:
            rank = "D"

        self.final_result = {
            "score": self.score,
            "max_combo": self.max_combo,
            "accuracy": accuracy,
            "rank": rank,
            "perfect": self.perfect_count,
            "great": self.great_count,
            "good": self.good_count,
            "bad": self.bad_count,
            "miss": self.miss_count,
            "cleared": self.health > 0
        }

    def get_game_state(self) -> Dict[str, Any]:
        """获取当前游戏状态"""
        if not self.current_game:
            return {"status": "not_started"}

        return {
            "status": "playing" if self.is_playing else "ended",
            "score": self.score,
            "combo": self.combo,
            "health": self.health,
            "fever": self.fever_gauge,
            "time_elapsed": time.time() - self.current_game["start_time"],
            "notes_hit": self.perfect_count + self.great_count + self.good_count + self.bad_count,
            "notes_total": self.current_game["notes_total"],
            "current_section": self._get_current_game_section()
        }

    def _get_current_game_section(self) -> str:
        """获取当前游戏段落"""
        if not self.current_game:
            return "unknown"

        time_elapsed = (time.time() - self.current_game["start_time"]) * 1000
        level = self.current_game["level"]

        # 简单的段落划分
        progress = time_elapsed / (level.duration * 1000)

        if progress < 0.1:
            return "intro"
        elif progress < 0.8:
            return "main"
        elif progress < 0.95:
            return "climax"
        else:
            return "ending"

    def create_practice_mode(self, level: GameLevel, section: str = "all") -> Dict[str, Any]:
        """创建练习模式"""
        practice_config = {
            "level": level,
            "section": section,
            "speed_modifier": 0.75,  # 75%速度
            "auto_restart": True,
            "no_fail": True,
            "visual_aids": True
        }

        if section != "all":
            # 只练习特定段落
            practice_config["notes"] = self._filter_notes_by_section(level.notes, section)

        return practice_config

    def _filter_notes_by_section(self, notes: List[Note], section: str) -> List[Note]:
        """按段落过滤音符"""
        # 简化实现，实际应根据音乐分析
        if section == "intro":
            return [n for n in notes if n.time < 15000]
        elif section == "chorus":
            return [n for n in notes if 45000 <= n.time < 75000]
        else:
            return notes

    def export_replay(self) -> Dict[str, Any]:
        """导出回放数据"""
        if not self.final_result:
            return {}

        return {
            "timestamp": time.time(),
            "level_id": self.current_game["level"].id if self.current_game else None,
            "mode": self.current_game["mode"]["name"] if self.current_game else None,
            "result": self.final_result,
            "input_timeline": []  # 这里可以记录所有输入时间点
        }