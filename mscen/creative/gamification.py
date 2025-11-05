"""
Gamification System - 游戏化系统
将创作过程游戏化，增加成就系统、等级、徽章和排行榜
"""

from __future__ import annotations

import json
import time
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
from datetime import datetime, timedelta
from enum import Enum
import hashlib


class AchievementRarity(Enum):
    """成就稀有度"""
    COMMON = "common"      # 普通 - 青铜色
    RARE = "rare"          # 稀有 - 银色
    EPIC = "epic"          # 史诗 - 金色
    LEGENDARY = "legendary" # 传说 - 钻石色
    MYTHIC = "mythic"      # 神话 - 彩虹色


@dataclass
class Achievement:
    """成就"""
    id: str
    name: str
    description: str
    icon: str
    rarity: AchievementRarity
    points: int
    unlocked: bool = False
    unlocked_at: Optional[str] = None
    progress: float = 0.0  # 0-1
    requirement: Dict[str, Any] = None
    reward: Dict[str, Any] = None


@dataclass
class Badge:
    """徽章"""
    id: str
    name: str
    icon: str
    level: int  # 1-5级
    description: str
    criteria: Dict[str, Any]
    earned_at: Optional[str] = None


@dataclass
class Quest:
    """任务/挑战"""
    id: str
    name: str
    description: str
    type: str  # daily, weekly, special
    objectives: List[Dict[str, Any]]
    reward: Dict[str, Any]
    time_limit: Optional[int] = None  # 秒
    progress: Dict[str, float] = None
    completed: bool = False


@dataclass
class PlayerProfile:
    """玩家档案"""
    username: str
    level: int
    experience: int
    total_points: int
    creation_count: int
    play_streak: int  # 连续创作天数
    achievements: List[str]  # 成就ID列表
    badges: List[str]  # 徽章ID列表
    stats: Dict[str, Any]
    joined_date: str
    last_active: str


class GamificationSystem:
    """游戏化系统"""

    # 预定义成就
    ACHIEVEMENTS = {
        # 创作类成就
        "first_creation": Achievement(
            id="first_creation",
            name="初次创作",
            description="完成你的第一个作品",
            icon="🎨",
            rarity=AchievementRarity.COMMON,
            points=10,
            requirement={"creations": 1}
        ),
        "prolific_creator": Achievement(
            id="prolific_creator",
            name="创作达人",
            description="创作100个作品",
            icon="🎭",
            rarity=AchievementRarity.EPIC,
            points=100,
            requirement={"creations": 100}
        ),
        "master_artist": Achievement(
            id="master_artist",
            name="艺术大师",
            description="创作1000个高质量作品",
            icon="👑",
            rarity=AchievementRarity.LEGENDARY,
            points=500,
            requirement={"creations": 1000, "min_quality": 0.8}
        ),

        # 探索类成就
        "style_explorer": Achievement(
            id="style_explorer",
            name="风格探索者",
            description="尝试所有可用的艺术风格",
            icon="🌈",
            rarity=AchievementRarity.RARE,
            points=50,
            requirement={"unique_styles": 20}
        ),
        "theme_master": Achievement(
            id="theme_master",
            name="主题大师",
            description="在每个主题类别中都有作品",
            icon="📚",
            rarity=AchievementRarity.RARE,
            points=60,
            requirement={"theme_categories": 10}
        ),

        # 社交类成就
        "trendsetter": Achievement(
            id="trendsetter",
            name="潮流引领者",
            description="你的作品被分享超过100次",
            icon="🔥",
            rarity=AchievementRarity.EPIC,
            points=150,
            requirement={"shares": 100}
        ),
        "collaborator": Achievement(
            id="collaborator",
            name="合作大师",
            description="参与50个协作项目",
            icon="🤝",
            rarity=AchievementRarity.EPIC,
            points=120,
            requirement={"collaborations": 50}
        ),

        # 技术类成就
        "speed_demon": Achievement(
            id="speed_demon",
            name="极速创作",
            description="在1分钟内完成一个作品",
            icon="⚡",
            rarity=AchievementRarity.RARE,
            points=40,
            requirement={"time_limit": 60}
        ),
        "perfectionist": Achievement(
            id="perfectionist",
            name="完美主义者",
            description="连续10个作品质量评分达到满分",
            icon="💎",
            rarity=AchievementRarity.LEGENDARY,
            points=200,
            requirement={"perfect_streak": 10}
        ),

        # 特殊成就
        "night_owl": Achievement(
            id="night_owl",
            name="夜猫子",
            description="在凌晨2-5点创作",
            icon="🦉",
            rarity=AchievementRarity.COMMON,
            points=20,
            requirement={"time_range": "02:00-05:00"}
        ),
        "early_bird": Achievement(
            id="early_bird",
            name="早起鸟",
            description="在早上5-7点创作",
            icon="🐦",
            rarity=AchievementRarity.COMMON,
            points=20,
            requirement={"time_range": "05:00-07:00"}
        ),
        "anniversary": Achievement(
            id="anniversary",
            name="周年纪念",
            description="使用平台满一年",
            icon="🎂",
            rarity=AchievementRarity.EPIC,
            points=100,
            requirement={"days_active": 365}
        ),

        # 隐藏成就
        "secret_room": Achievement(
            id="secret_room",
            name="密室发现者",
            description="找到隐藏的创作空间",
            icon="🗝️",
            rarity=AchievementRarity.MYTHIC,
            points=1000,
            requirement={"secret": "found_hidden_room"}
        ),
        "easter_egg": Achievement(
            id="easter_egg",
            name="彩蛋猎人",
            description="发现所有隐藏彩蛋",
            icon="🥚",
            rarity=AchievementRarity.MYTHIC,
            points=777,
            requirement={"easter_eggs": 10}
        )
    }

    # 徽章定义
    BADGES = {
        "music_maestro": Badge(
            id="music_maestro",
            name="音乐大师",
            icon="🎵",
            level=1,
            description="精通音乐创作",
            criteria={"music_creations": 50, "avg_quality": 0.7}
        ),
        "visual_virtuoso": Badge(
            id="visual_virtuoso",
            name="视觉艺术家",
            icon="🎨",
            level=1,
            description="精通视觉艺术",
            criteria={"image_creations": 50, "unique_styles": 10}
        ),
        "lighting_legend": Badge(
            id="lighting_legend",
            name="灯光魔术师",
            icon="💡",
            level=1,
            description="精通灯光设计",
            criteria={"lighting_designs": 30, "sync_accuracy": 0.8}
        ),
        "innovation_pioneer": Badge(
            id="innovation_pioneer",
            name="创新先锋",
            icon="🚀",
            level=1,
            description="不断尝试新功能",
            criteria={"features_used": 20, "first_adopter": True}
        )
    }

    def __init__(self, save_dir: Optional[Path] = None):
        self.save_dir = save_dir or Path("gamification")
        self.save_dir.mkdir(parents=True, exist_ok=True)

        self.profiles: Dict[str, PlayerProfile] = {}
        self.leaderboards: Dict[str, List[Tuple[str, int]]] = {}
        self.active_quests: Dict[str, List[Quest]] = {}
        self.global_stats: Dict[str, Any] = {
            "total_creations": 0,
            "total_players": 0,
            "most_popular_style": "",
            "daily_active_users": 0
        }

        self._load_data()

    def create_player(self, username: str) -> PlayerProfile:
        """创建新玩家档案"""
        if username in self.profiles:
            return self.profiles[username]

        profile = PlayerProfile(
            username=username,
            level=1,
            experience=0,
            total_points=0,
            creation_count=0,
            play_streak=0,
            achievements=[],
            badges=[],
            stats={
                "total_time_played": 0,
                "favorite_style": "",
                "best_creation": "",
                "collaboration_count": 0
            },
            joined_date=datetime.now().isoformat(),
            last_active=datetime.now().isoformat()
        )

        self.profiles[username] = profile
        self.global_stats["total_players"] += 1
        self._save_data()

        # 发送欢迎奖励
        self._grant_welcome_bonus(username)

        return profile

    def record_creation(
        self,
        username: str,
        creation_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """记录创作并更新成就"""
        if username not in self.profiles:
            self.create_player(username)

        profile = self.profiles[username]
        profile.creation_count += 1
        profile.last_active = datetime.now().isoformat()

        # 更新统计
        self.global_stats["total_creations"] += 1

        # 检查成就解锁
        unlocked_achievements = self._check_achievements(username, creation_data)

        # 更新经验值
        exp_gained = self._calculate_experience(creation_data)
        profile.experience += exp_gained

        # 检查升级
        level_up = self._check_level_up(profile)

        # 更新任务进度
        quest_progress = self._update_quest_progress(username, "create", creation_data)

        # 更新排行榜
        self._update_leaderboards(username)

        self._save_data()

        return {
            "experience_gained": exp_gained,
            "level_up": level_up,
            "unlocked_achievements": unlocked_achievements,
            "quest_progress": quest_progress,
            "current_level": profile.level,
            "total_points": profile.total_points
        }

    def _check_achievements(
        self,
        username: str,
        context: Dict[str, Any]
    ) -> List[Achievement]:
        """检查是否解锁新成就"""
        profile = self.profiles[username]
        unlocked = []

        for achievement_id, achievement in self.ACHIEVEMENTS.items():
            if achievement_id in profile.achievements:
                continue  # 已经解锁

            # 检查是否满足条件
            if self._meets_achievement_requirements(profile, achievement, context):
                achievement.unlocked = True
                achievement.unlocked_at = datetime.now().isoformat()
                profile.achievements.append(achievement_id)
                profile.total_points += achievement.points
                unlocked.append(achievement)

                # 触发解锁动画和通知
                self._trigger_achievement_celebration(achievement)

        return unlocked

    def _meets_achievement_requirements(
        self,
        profile: PlayerProfile,
        achievement: Achievement,
        context: Dict[str, Any]
    ) -> bool:
        """检查是否满足成就要求"""
        req = achievement.requirement
        if not req:
            return False

        # 创作数量要求
        if "creations" in req:
            if profile.creation_count < req["creations"]:
                return False

        # 质量要求
        if "min_quality" in req:
            quality = context.get("quality_score", 0)
            if quality < req["min_quality"]:
                return False

        # 时间要求
        if "time_range" in req:
            current_hour = datetime.now().hour
            start, end = req["time_range"].split("-")
            start_hour = int(start.split(":")[0])
            end_hour = int(end.split(":")[0])

            if start_hour <= end_hour:
                if not (start_hour <= current_hour < end_hour):
                    return False
            else:  # 跨午夜
                if not (current_hour >= start_hour or current_hour < end_hour):
                    return False

        # 特殊条件
        if "secret" in req:
            if not context.get(req["secret"], False):
                return False

        return True

    def _calculate_experience(self, creation_data: Dict[str, Any]) -> int:
        """计算获得的经验值"""
        base_exp = 10

        # 质量加成
        quality = creation_data.get("quality_score", 0.5)
        quality_bonus = int(base_exp * quality)

        # 复杂度加成
        complexity = creation_data.get("complexity", 0.5)
        complexity_bonus = int(base_exp * complexity * 0.5)

        # 创新加成
        if creation_data.get("used_new_feature", False):
            innovation_bonus = 5
        else:
            innovation_bonus = 0

        # 连击加成
        streak = creation_data.get("creation_streak", 0)
        streak_bonus = min(streak * 2, 20)

        total_exp = base_exp + quality_bonus + complexity_bonus + innovation_bonus + streak_bonus

        return total_exp

    def _check_level_up(self, profile: PlayerProfile) -> Optional[Dict[str, Any]]:
        """检查是否升级"""
        # 经验值需求公式：level * 100
        required_exp = profile.level * 100

        if profile.experience >= required_exp:
            profile.level += 1
            profile.experience -= required_exp

            # 升级奖励
            rewards = self._get_level_rewards(profile.level)

            return {
                "new_level": profile.level,
                "rewards": rewards,
                "next_level_exp": profile.level * 100
            }

        return None

    def _get_level_rewards(self, level: int) -> Dict[str, Any]:
        """获取升级奖励"""
        rewards = {
            "bonus_points": level * 10,
            "unlock_features": []
        }

        # 特定等级解锁
        level_unlocks = {
            5: "advanced_styles",
            10: "collaboration_mode",
            15: "custom_themes",
            20: "vr_mode",
            25: "ai_assistant_upgrade",
            30: "master_tools",
            50: "legendary_status"
        }

        if level in level_unlocks:
            rewards["unlock_features"].append(level_unlocks[level])
            rewards["special_badge"] = f"level_{level}_badge"

        return rewards

    def create_quest(self, quest_type: str = "daily") -> Quest:
        """创建新任务"""
        quest_templates = {
            "daily": [
                {
                    "name": "每日创作",
                    "description": "今天创作3个作品",
                    "objectives": [
                        {"type": "create", "count": 3}
                    ],
                    "reward": {"exp": 50, "points": 20}
                },
                {
                    "name": "风格探索",
                    "description": "尝试2种不同的风格",
                    "objectives": [
                        {"type": "use_styles", "count": 2}
                    ],
                    "reward": {"exp": 40, "points": 15}
                },
                {
                    "name": "完美主义",
                    "description": "创作一个高质量作品（质量>0.8）",
                    "objectives": [
                        {"type": "quality", "min_score": 0.8}
                    ],
                    "reward": {"exp": 60, "points": 25}
                }
            ],
            "weekly": [
                {
                    "name": "创作马拉松",
                    "description": "本周创作20个作品",
                    "objectives": [
                        {"type": "create", "count": 20}
                    ],
                    "reward": {"exp": 300, "points": 100, "badge": "weekly_champion"}
                },
                {
                    "name": "协作周",
                    "description": "参与5个协作项目",
                    "objectives": [
                        {"type": "collaborate", "count": 5}
                    ],
                    "reward": {"exp": 250, "points": 80}
                }
            ],
            "special": [
                {
                    "name": "节日特辑",
                    "description": "创作节日主题作品",
                    "objectives": [
                        {"type": "theme", "theme": "holiday"}
                    ],
                    "reward": {"exp": 100, "points": 50, "special_effect": "holiday_sparkle"}
                }
            ]
        }

        import random
        template = random.choice(quest_templates.get(quest_type, quest_templates["daily"]))

        quest = Quest(
            id=hashlib.md5(f"{template['name']}_{time.time()}".encode()).hexdigest()[:8],
            name=template["name"],
            description=template["description"],
            type=quest_type,
            objectives=template["objectives"],
            reward=template["reward"],
            time_limit=86400 if quest_type == "daily" else 604800 if quest_type == "weekly" else None,
            progress={obj["type"]: 0 for obj in template["objectives"]},
            completed=False
        )

        return quest

    def _update_quest_progress(
        self,
        username: str,
        action_type: str,
        action_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """更新任务进度"""
        if username not in self.active_quests:
            self.active_quests[username] = []

        progress_updates = []

        for quest in self.active_quests[username]:
            if quest.completed:
                continue

            for objective in quest.objectives:
                if objective["type"] == action_type:
                    # 更新进度
                    quest.progress[objective["type"]] += 1

                    # 检查是否完成
                    if quest.progress[objective["type"]] >= objective.get("count", 1):
                        quest.completed = True
                        self._grant_quest_rewards(username, quest)
                        progress_updates.append({
                            "quest": quest.name,
                            "completed": True,
                            "rewards": quest.reward
                        })
                    else:
                        progress_updates.append({
                            "quest": quest.name,
                            "progress": quest.progress[objective["type"]],
                            "target": objective.get("count", 1)
                        })

        return progress_updates

    def _grant_quest_rewards(self, username: str, quest: Quest):
        """发放任务奖励"""
        profile = self.profiles[username]

        if "exp" in quest.reward:
            profile.experience += quest.reward["exp"]

        if "points" in quest.reward:
            profile.total_points += quest.reward["points"]

        if "badge" in quest.reward:
            if quest.reward["badge"] not in profile.badges:
                profile.badges.append(quest.reward["badge"])

    def get_leaderboard(
        self,
        category: str = "total_points",
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """获取排行榜"""
        if category not in self.leaderboards:
            self._generate_leaderboard(category)

        leaderboard_data = []
        for i, (username, score) in enumerate(self.leaderboards[category][:limit]):
            profile = self.profiles[username]
            leaderboard_data.append({
                "rank": i + 1,
                "username": username,
                "score": score,
                "level": profile.level,
                "avatar": self._get_player_avatar(profile),
                "title": self._get_player_title(profile)
            })

        return leaderboard_data

    def _generate_leaderboard(self, category: str):
        """生成排行榜"""
        scores = []

        for username, profile in self.profiles.items():
            if category == "total_points":
                score = profile.total_points
            elif category == "level":
                score = profile.level
            elif category == "creations":
                score = profile.creation_count
            elif category == "streak":
                score = profile.play_streak
            else:
                score = 0

            scores.append((username, score))

        # 按分数降序排序
        scores.sort(key=lambda x: x[1], reverse=True)
        self.leaderboards[category] = scores

    def _update_leaderboards(self, username: str):
        """更新所有排行榜"""
        categories = ["total_points", "level", "creations", "streak"]
        for category in categories:
            self._generate_leaderboard(category)

    def _get_player_avatar(self, profile: PlayerProfile) -> str:
        """获取玩家头像/图标"""
        # 根据等级返回不同图标
        if profile.level >= 50:
            return "👑"  # 王冠
        elif profile.level >= 30:
            return "🏆"  # 奖杯
        elif profile.level >= 20:
            return "⭐"  # 星星
        elif profile.level >= 10:
            return "🎯"  # 目标
        else:
            return "🎨"  # 画板

    def _get_player_title(self, profile: PlayerProfile) -> str:
        """获取玩家称号"""
        titles = {
            1: "新手创作者",
            5: "进阶艺术家",
            10: "创意达人",
            15: "风格大师",
            20: "艺术专家",
            25: "创作导师",
            30: "传奇艺术家",
            40: "创意宗师",
            50: "永恒传说"
        }

        for level, title in sorted(titles.items(), reverse=True):
            if profile.level >= level:
                return title

        return "初学者"

    def _trigger_achievement_celebration(self, achievement: Achievement):
        """触发成就解锁庆祝动画"""
        # 这里可以触发前端的庆祝动画
        celebration = {
            "type": "achievement_unlocked",
            "achievement": {
                "name": achievement.name,
                "icon": achievement.icon,
                "rarity": achievement.rarity.value,
                "points": achievement.points
            },
            "animation": self._get_celebration_animation(achievement.rarity),
            "sound": "achievement_sound.mp3",
            "duration": 3000  # 毫秒
        }
        # 发送到前端
        return celebration

    def _get_celebration_animation(self, rarity: AchievementRarity) -> str:
        """根据稀有度获取庆祝动画"""
        animations = {
            AchievementRarity.COMMON: "bronze_sparkle",
            AchievementRarity.RARE: "silver_shine",
            AchievementRarity.EPIC: "golden_burst",
            AchievementRarity.LEGENDARY: "diamond_explosion",
            AchievementRarity.MYTHIC: "rainbow_cascade"
        }
        return animations.get(rarity, "default_celebration")

    def _grant_welcome_bonus(self, username: str):
        """发放欢迎奖励"""
        profile = self.profiles[username]
        profile.total_points += 50
        profile.experience += 20

        # 创建新手任务
        welcome_quests = [
            Quest(
                id="welcome_1",
                name="欢迎来到创意世界",
                description="完成你的第一个创作",
                type="tutorial",
                objectives=[{"type": "create", "count": 1}],
                reward={"exp": 30, "points": 10},
                progress={"create": 0},
                completed=False
            )
        ]

        if username not in self.active_quests:
            self.active_quests[username] = []
        self.active_quests[username].extend(welcome_quests)

    def get_player_stats(self, username: str) -> Dict[str, Any]:
        """获取玩家完整统计"""
        if username not in self.profiles:
            return {}

        profile = self.profiles[username]

        # 计算排名
        rank_data = {}
        for category in ["total_points", "level", "creations"]:
            if category not in self.leaderboards:
                self._generate_leaderboard(category)

            for i, (name, _) in enumerate(self.leaderboards[category]):
                if name == username:
                    rank_data[category] = i + 1
                    break

        return {
            "profile": asdict(profile),
            "achievements": [
                self.ACHIEVEMENTS[aid] for aid in profile.achievements
            ],
            "badges": [
                self.BADGES[bid] for bid in profile.badges
                if bid in self.BADGES
            ],
            "ranks": rank_data,
            "active_quests": self.active_quests.get(username, []),
            "next_level_exp": profile.level * 100 - profile.experience,
            "achievement_completion": f"{len(profile.achievements)}/{len(self.ACHIEVEMENTS)}",
            "title": self._get_player_title(profile),
            "avatar": self._get_player_avatar(profile)
        }

    def _save_data(self):
        """保存所有数据"""
        data = {
            "profiles": {k: asdict(v) for k, v in self.profiles.items()},
            "leaderboards": self.leaderboards,
            "active_quests": {
                k: [asdict(q) for q in v]
                for k, v in self.active_quests.items()
            },
            "global_stats": self.global_stats
        }

        save_path = self.save_dir / "gamification_data.json"
        with save_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _load_data(self):
        """加载保存的数据"""
        save_path = self.save_dir / "gamification_data.json"
        if not save_path.exists():
            return

        try:
            with save_path.open("r", encoding="utf-8") as f:
                data = json.load(f)

            # 恢复玩家档案
            for username, profile_data in data.get("profiles", {}).items():
                self.profiles[username] = PlayerProfile(**profile_data)

            # 恢复排行榜
            self.leaderboards = data.get("leaderboards", {})

            # 恢复全局统计
            self.global_stats = data.get("global_stats", self.global_stats)

        except Exception as e:
            print(f"Failed to load gamification data: {e}")