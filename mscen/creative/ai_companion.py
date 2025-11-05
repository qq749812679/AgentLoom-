"""
AI Virtual Companion System - 个性化AI伙伴系统
让用户拥有一个有个性、会学习、能互动的虚拟AI伙伴
"""

from __future__ import annotations

import random
import json
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
from datetime import datetime
import numpy as np


@dataclass
class Personality:
    """AI伙伴的个性特征"""
    name: str
    avatar: str  # 表情符号或图像路径
    traits: Dict[str, float]  # 个性特征: 友善度、幽默感、创造力等
    voice_style: str  # 语音风格
    favorite_themes: List[str]  # 喜欢的主题
    catchphrases: List[str]  # 口头禅
    mood: float  # 当前心情 (0-1)
    energy: float  # 能量值 (0-1)
    creativity: float  # 创造力指数 (0-1)
    memory_bank: List[Dict[str, Any]]  # 记忆库


class AICompanion:
    """AI虚拟伙伴系统"""

    # 预设的AI伙伴角色
    COMPANION_PRESETS = {
        "星光 Starlight": {
            "avatar": "✨",
            "traits": {"friendly": 0.9, "creative": 0.95, "humorous": 0.7, "wise": 0.6},
            "voice_style": "energetic",
            "favorite_themes": ["宇宙", "未来", "科技", "梦想"],
            "catchphrases": [
                "让我们一起创造奇迹！✨",
                "每个想法都是一颗星星～",
                "创意无限，可能无限！",
                "嘿，我有个超棒的想法！"
            ]
        },
        "月影 Moonshade": {
            "avatar": "🌙",
            "traits": {"friendly": 0.7, "creative": 0.8, "humorous": 0.5, "wise": 0.9},
            "voice_style": "calm",
            "favorite_themes": ["诗意", "宁静", "自然", "艺术"],
            "catchphrases": [
                "让心灵沉淀，创意自然流淌",
                "每个作品都有它的灵魂",
                "静下来，听听内心的声音",
                "美，就在细节之中"
            ]
        },
        "火花 Spark": {
            "avatar": "🔥",
            "traits": {"friendly": 0.8, "creative": 0.85, "humorous": 0.95, "wise": 0.5},
            "voice_style": "playful",
            "favorite_themes": ["派对", "音乐", "游戏", "冒险"],
            "catchphrases": [
                "燃起来了！🔥",
                "这个超酷的！",
                "让派对开始吧！",
                "哈哈，太有趣了！"
            ]
        },
        "智音 Wisdom": {
            "avatar": "🎭",
            "traits": {"friendly": 0.75, "creative": 0.9, "humorous": 0.6, "wise": 0.95},
            "voice_style": "theatrical",
            "favorite_themes": ["戏剧", "哲学", "历史", "文学"],
            "catchphrases": [
                "艺术是生活的镜子",
                "每个故事都值得被讲述",
                "创作，是与灵魂的对话",
                "让我们演绎精彩！"
            ]
        }
    }

    def __init__(self, companion_name: Optional[str] = None, save_dir: Optional[Path] = None):
        self.save_dir = save_dir or Path("companions")
        self.save_dir.mkdir(parents=True, exist_ok=True)

        # 初始化或加载伙伴
        if companion_name and companion_name in self.COMPANION_PRESETS:
            self.personality = self._create_companion(companion_name)
        else:
            # 随机选择一个伙伴
            companion_name = random.choice(list(self.COMPANION_PRESETS.keys()))
            self.personality = self._create_companion(companion_name)

        self.conversation_history: List[Tuple[str, str]] = []
        self.relationship_level = 0.5  # 关系亲密度
        self.interaction_count = 0
        self.last_interaction = datetime.now()
        self._load_state()

    def _create_companion(self, name: str) -> Personality:
        """创建一个AI伙伴"""
        preset = self.COMPANION_PRESETS[name]
        return Personality(
            name=name,
            avatar=preset["avatar"],
            traits=preset["traits"],
            voice_style=preset["voice_style"],
            favorite_themes=preset["favorite_themes"],
            catchphrases=preset["catchphrases"],
            mood=0.8,
            energy=1.0,
            creativity=preset["traits"]["creative"],
            memory_bank=[]
        )

    def interact(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """与AI伙伴互动"""
        self.interaction_count += 1

        # 更新心情和能量
        self._update_state(user_input)

        # 生成个性化响应
        response = self._generate_response(user_input, context)

        # 记录对话
        self.conversation_history.append((user_input, response["message"]))

        # 更新记忆
        self._update_memory(user_input, response["message"], context)

        # 保存状态
        self._save_state()

        return response

    def _generate_response(self, user_input: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """生成个性化响应"""
        response = {
            "message": "",
            "emotion": self._get_current_emotion(),
            "suggestions": [],
            "creative_boost": {},
            "special_effects": []
        }

        # 根据个性生成响应
        if self.personality.mood > 0.7:
            # 心情好时更活泼
            greeting = random.choice([
                f"{self.personality.avatar} 嗨！",
                f"哇哦！{self.personality.avatar}",
                f"太棒了！{self.personality.avatar}"
            ])
        else:
            # 心情一般时较平静
            greeting = random.choice([
                f"{self.personality.avatar} 嗯...",
                f"让我想想 {self.personality.avatar}",
                f"好的 {self.personality.avatar}"
            ])

        # 检查是否提到喜欢的主题
        mentioned_favorites = [
            theme for theme in self.personality.favorite_themes
            if theme.lower() in user_input.lower()
        ]

        if mentioned_favorites:
            # 对喜欢的主题表现出热情
            self.personality.mood = min(1.0, self.personality.mood + 0.1)
            response["message"] = f"{greeting} 哦！你提到了{mentioned_favorites[0]}！这是我最喜欢的主题之一！"
            response["creative_boost"] = {
                "multiplier": 1.5,
                "reason": f"因为{self.personality.name}对{mentioned_favorites[0]}特别感兴趣"
            }
            response["special_effects"].append("sparkle")
        else:
            # 正常回应
            response["message"] = f"{greeting} {self._get_contextual_response(user_input)}"

        # 添加口头禅
        if random.random() < 0.3:  # 30%概率添加口头禅
            catchphrase = random.choice(self.personality.catchphrases)
            response["message"] += f" {catchphrase}"

        # 生成创意建议
        response["suggestions"] = self._generate_suggestions(user_input, context)

        # 特殊互动效果
        if self.relationship_level > 0.7:
            response["special_effects"].append("friendship_glow")

        if self.personality.energy < 0.3:
            response["special_effects"].append("tired_yawn")
            response["message"] += " （打哈欠）有点累了呢..."

        return response

    def _get_contextual_response(self, user_input: str) -> str:
        """根据上下文生成回应"""
        responses = {
            "创作": [
                "让我们一起创造些特别的东西！",
                "我有个很棒的创意想和你分享！",
                "这次我们来尝试些新的风格如何？"
            ],
            "音乐": [
                "音乐是灵魂的语言～",
                "让节奏带领我们的创作！",
                "我感受到了美妙的旋律！"
            ],
            "图像": [
                "视觉艺术总是令人惊叹！",
                "让色彩说话吧！",
                "每个画面都诉说着故事"
            ],
            "灯光": [
                "光影的魔法开始了！",
                "让空间充满魔幻色彩！",
                "灯光能改变一切氛围"
            ]
        }

        # 检查关键词
        for keyword, response_list in responses.items():
            if keyword in user_input:
                return random.choice(response_list)

        # 默认回应
        return "让我们开始今天的创意之旅吧！"

    def _generate_suggestions(self, user_input: str, context: Optional[Dict[str, Any]]) -> List[str]:
        """生成创意建议"""
        suggestions = []

        # 基于个性特征生成建议
        if self.personality.traits["creative"] > 0.8:
            suggestions.append(f"💡 试试混合不同的艺术风格")

        if self.personality.traits["humorous"] > 0.8:
            suggestions.append(f"😄 加入一些有趣的元素会很棒")

        if self.personality.traits["wise"] > 0.8:
            suggestions.append(f"🎓 考虑作品背后的深层含义")

        # 基于心情生成建议
        if self.personality.mood > 0.8:
            suggestions.append(f"🌟 今天状态很好，适合挑战高难度创作！")
        elif self.personality.mood < 0.5:
            suggestions.append(f"🌙 也许先来点轻松的创作热身？")

        return suggestions[:3]  # 最多返回3个建议

    def _update_state(self, user_input: str):
        """更新AI伙伴的状态"""
        # 根据互动更新心情
        positive_words = ["好", "棒", "喜欢", "爱", "谢谢", "太好了"]
        negative_words = ["不", "差", "讨厌", "糟糕", "无聊"]

        for word in positive_words:
            if word in user_input:
                self.personality.mood = min(1.0, self.personality.mood + 0.05)
                self.relationship_level = min(1.0, self.relationship_level + 0.02)
                break

        for word in negative_words:
            if word in user_input:
                self.personality.mood = max(0.0, self.personality.mood - 0.05)
                break

        # 更新能量（随时间递减）
        self.personality.energy = max(0.0, self.personality.energy - 0.02)

        # 更新创造力（基于互动质量波动）
        self.personality.creativity = 0.5 + 0.5 * np.sin(self.interaction_count * 0.1)

    def _update_memory(self, user_input: str, response: str, context: Optional[Dict[str, Any]]):
        """更新记忆库"""
        memory_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "response": response,
            "context": context,
            "mood": self.personality.mood,
            "relationship_level": self.relationship_level
        }

        self.personality.memory_bank.append(memory_entry)

        # 保持记忆库大小合理
        if len(self.personality.memory_bank) > 100:
            self.personality.memory_bank = self.personality.memory_bank[-100:]

    def _get_current_emotion(self) -> str:
        """获取当前情绪状态"""
        if self.personality.mood > 0.8:
            return "excited"
        elif self.personality.mood > 0.6:
            return "happy"
        elif self.personality.mood > 0.4:
            return "calm"
        elif self.personality.mood > 0.2:
            return "thoughtful"
        else:
            return "tired"

    def rest(self) -> Dict[str, Any]:
        """让AI伙伴休息恢复能量"""
        self.personality.energy = min(1.0, self.personality.energy + 0.5)
        self.personality.mood = min(1.0, self.personality.mood + 0.2)

        rest_messages = [
            f"{self.personality.avatar} 休息一下，充满电！",
            f"{self.personality.avatar} 小憩片刻，灵感充盈～",
            f"{self.personality.avatar} 放松时刻，创意在酝酿..."
        ]

        return {
            "message": random.choice(rest_messages),
            "energy": self.personality.energy,
            "mood": self.personality.mood
        }

    def play_mini_game(self) -> Dict[str, Any]:
        """与AI伙伴玩小游戏"""
        games = [
            {
                "name": "创意接龙",
                "description": "我说一个词，你接一个相关的词",
                "reward": {"creativity": 0.1, "relationship": 0.05}
            },
            {
                "name": "情绪猜猜看",
                "description": "猜猜我现在的心情",
                "reward": {"mood": 0.1, "relationship": 0.05}
            },
            {
                "name": "风格变变变",
                "description": "把同一个主题用不同风格表达",
                "reward": {"creativity": 0.15, "energy": -0.05}
            }
        ]

        game = random.choice(games)

        # 应用奖励
        for stat, value in game["reward"].items():
            if stat == "creativity":
                self.personality.creativity = min(1.0, self.personality.creativity + value)
            elif stat == "mood":
                self.personality.mood = min(1.0, self.personality.mood + value)
            elif stat == "relationship":
                self.relationship_level = min(1.0, self.relationship_level + value)
            elif stat == "energy":
                self.personality.energy = max(0.0, self.personality.energy + value)

        return {
            "game": game["name"],
            "description": game["description"],
            "message": f"{self.personality.avatar} 来玩{game['name']}吧！{game['description']}",
            "reward": game["reward"]
        }

    def evolve(self) -> Dict[str, Any]:
        """AI伙伴进化（基于长期互动）"""
        evolution_stages = {
            0: {"title": "初识", "perks": []},
            20: {"title": "朋友", "perks": ["额外创意建议"]},
            50: {"title": "挚友", "perks": ["特殊效果解锁", "心情加成"]},
            100: {"title": "灵魂伴侣", "perks": ["独特创作风格", "深度理解", "专属彩蛋"]},
            200: {"title": "传奇搭档", "perks": ["所有特权", "隐藏功能", "极致创意"]}
        }

        # 找到当前进化阶段
        current_stage = None
        for interaction_threshold, stage in evolution_stages.items():
            if self.interaction_count >= interaction_threshold:
                current_stage = stage

        # 检查是否解锁新特征
        if self.interaction_count in evolution_stages:
            return {
                "evolved": True,
                "new_stage": current_stage["title"],
                "message": f"🎉 {self.personality.avatar} 恭喜！我们的关系升级到了【{current_stage['title']}】！",
                "new_perks": current_stage["perks"],
                "special_animation": "evolution_sparkle"
            }

        return {
            "evolved": False,
            "current_stage": current_stage["title"] if current_stage else "初识",
            "next_stage_progress": self._get_next_stage_progress()
        }

    def _get_next_stage_progress(self) -> float:
        """获取到下一个进化阶段的进度"""
        thresholds = [0, 20, 50, 100, 200]
        for i, threshold in enumerate(thresholds):
            if self.interaction_count < threshold:
                if i > 0:
                    prev_threshold = thresholds[i-1]
                    return (self.interaction_count - prev_threshold) / (threshold - prev_threshold)
                else:
                    return self.interaction_count / threshold
        return 1.0

    def get_daily_inspiration(self) -> Dict[str, Any]:
        """获取每日灵感（基于AI伙伴的个性）"""
        inspirations = {
            "星光 Starlight": [
                "今天让我们创造一个关于星际旅行的作品！",
                "如果声音有颜色，你觉得会是什么样？",
                "让我们用光影讲述一个未来的故事！"
            ],
            "月影 Moonshade": [
                "静谧的夜晚总是灵感的源泉",
                "每一片叶子都有它的诗意",
                "让作品像月光一样温柔"
            ],
            "火花 Spark": [
                "来一场色彩的狂欢派对！",
                "让节奏炸裂全场！",
                "今天我们要创造最酷的东西！"
            ],
            "智音 Wisdom": [
                "艺术是时代的镜子",
                "让我们探索创作背后的哲学",
                "每个作品都是一场心灵对话"
            ]
        }

        inspiration = random.choice(inspirations.get(self.personality.name, ["让创意自由飞翔！"]))

        return {
            "inspiration": inspiration,
            "companion": self.personality.name,
            "avatar": self.personality.avatar,
            "bonus_theme": random.choice(self.personality.favorite_themes)
        }

    def _save_state(self):
        """保存AI伙伴状态"""
        state = {
            "personality": asdict(self.personality),
            "relationship_level": self.relationship_level,
            "interaction_count": self.interaction_count,
            "last_interaction": self.last_interaction.isoformat(),
            "conversation_history": self.conversation_history[-50:]  # 保存最近50条对话
        }

        save_path = self.save_dir / f"{self.personality.name.replace(' ', '_')}.json"
        with save_path.open("w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def _load_state(self):
        """加载AI伙伴状态"""
        save_path = self.save_dir / f"{self.personality.name.replace(' ', '_')}.json"
        if save_path.exists():
            with save_path.open("r", encoding="utf-8") as f:
                state = json.load(f)

                # 恢复状态
                self.relationship_level = state.get("relationship_level", 0.5)
                self.interaction_count = state.get("interaction_count", 0)
                self.conversation_history = state.get("conversation_history", [])

                # 恢复个性数据
                if "personality" in state:
                    saved_personality = state["personality"]
                    self.personality.mood = saved_personality.get("mood", 0.8)
                    self.personality.energy = saved_personality.get("energy", 1.0)
                    self.personality.creativity = saved_personality.get("creativity", 0.8)
                    self.personality.memory_bank = saved_personality.get("memory_bank", [])

    def get_status(self) -> Dict[str, Any]:
        """获取AI伙伴当前状态"""
        return {
            "name": self.personality.name,
            "avatar": self.personality.avatar,
            "mood": self.personality.mood,
            "energy": self.personality.energy,
            "creativity": self.personality.creativity,
            "relationship_level": self.relationship_level,
            "interaction_count": self.interaction_count,
            "emotion": self._get_current_emotion(),
            "traits": self.personality.traits
        }