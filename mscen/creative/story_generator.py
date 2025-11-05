"""
AI Story Generator - AI故事生成器
根据场景、音乐、图像生成互动式故事，支持分支剧情和角色对话
"""

from __future__ import annotations

import random
import json
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class StoryGenre(Enum):
    """故事类型"""
    FANTASY = "fantasy"          # 奇幻
    SCI_FI = "sci_fi"            # 科幻
    MYSTERY = "mystery"          # 悬疑
    ROMANCE = "romance"          # 浪漫
    ADVENTURE = "adventure"      # 冒险
    HORROR = "horror"            # 恐怖
    COMEDY = "comedy"            # 喜剧
    DRAMA = "drama"              # 戏剧
    FAIRY_TALE = "fairy_tale"    # 童话


class CharacterRole(Enum):
    """角色类型"""
    PROTAGONIST = "protagonist"   # 主角
    ANTAGONIST = "antagonist"    # 反派
    MENTOR = "mentor"            # 导师
    SIDEKICK = "sidekick"        # 伙伴
    LOVE_INTEREST = "love_interest"  # 爱人
    COMIC_RELIEF = "comic_relief"    # 搞笑角色
    MYSTERIOUS = "mysterious"     # 神秘角色


@dataclass
class Character:
    """故事角色"""
    name: str
    role: CharacterRole
    description: str
    personality: List[str]
    motivation: str
    dialogue_style: str
    emoji: str
    relationship: Dict[str, str]  # 与其他角色的关系


@dataclass
class StoryBeat:
    """故事节拍点"""
    id: str
    type: str  # opening, rising_action, climax, falling_action, resolution
    content: str
    mood: str
    tension_level: float  # 0-1
    characters_involved: List[str]
    choices: List[Dict[str, Any]]  # 选择分支
    consequences: Dict[str, Any]  # 选择的后果


@dataclass
class StoryWorld:
    """故事世界设定"""
    name: str
    description: str
    atmosphere: str
    time_period: str
    locations: List[Dict[str, str]]
    rules: List[str]  # 世界规则
    magic_system: Optional[str]  # 魔法/科技系统


class InteractiveStoryGenerator:
    """互动故事生成器"""

    # 故事模板库
    STORY_TEMPLATES = {
        "hero_journey": {
            "name": "英雄之旅",
            "beats": [
                "平凡世界", "冒险召唤", "拒绝召唤", "遇见导师",
                "跨越门槛", "考验与盟友", "接近洞穴", "严峻考验",
                "获得回报", "归途", "复活", "携宝而归"
            ]
        },
        "mystery_solving": {
            "name": "解谜探案",
            "beats": [
                "发现谜团", "初步调查", "红鲱鱼", "深入挖掘",
                "关键线索", "错误指控", "真相大白", "正义审判"
            ]
        },
        "romance_arc": {
            "name": "浪漫邂逅",
            "beats": [
                "初次相遇", "产生兴趣", "第一次约会", "误会产生",
                "分离痛苦", "认识真相", "和解", "幸福结局"
            ]
        },
        "rise_and_fall": {
            "name": "起落人生",
            "beats": [
                "卑微起点", "机遇来临", "快速崛起", "权力巅峰",
                "傲慢自大", "敌人出现", "急速坠落", "最终觉醒"
            ]
        }
    }

    def __init__(self):
        self.current_story = None
        self.story_history = []
        self.character_pool = []
        self.world_setting = None
        self.player_choices = []
        self.story_branches = {}

    def generate_story_from_creation(
        self,
        image_data: Optional[Dict[str, Any]] = None,
        music_data: Optional[Dict[str, Any]] = None,
        theme: Optional[str] = None
    ) -> Dict[str, Any]:
        """根据创作内容生成故事"""

        # 分析输入确定故事类型
        genre = self._determine_genre(image_data, music_data, theme)

        # 生成世界设定
        world = self._create_world(genre, theme)

        # 创建角色
        characters = self._generate_characters(genre, world)

        # 生成故事大纲
        outline = self._create_story_outline(genre, characters, world)

        # 生成开篇
        opening = self._generate_opening(outline, characters, world)

        # 创建互动元素
        interactive_elements = self._add_interactive_elements(outline)

        story = {
            "title": self._generate_title(genre, theme),
            "genre": genre.value,
            "world": world,
            "characters": characters,
            "outline": outline,
            "current_chapter": opening,
            "interactive": interactive_elements,
            "mood_progression": self._create_mood_arc(outline),
            "soundtrack_cues": self._generate_soundtrack_cues(outline, music_data),
            "visual_cues": self._generate_visual_cues(outline, image_data)
        }

        self.current_story = story
        return story

    def continue_story(
        self,
        player_choice: Optional[str] = None,
        user_input: Optional[str] = None
    ) -> Dict[str, Any]:
        """继续故事发展"""
        if not self.current_story:
            return {"error": "No active story"}

        # 记录玩家选择
        if player_choice:
            self.player_choices.append(player_choice)

        # 生成下一段故事
        next_segment = self._generate_next_segment(
            self.current_story,
            player_choice,
            user_input
        )

        # 更新角色状态
        self._update_character_states(next_segment)

        # 检查故事分支
        if self._should_branch(next_segment):
            branches = self._create_story_branches(next_segment)
            next_segment["branches"] = branches

        # 添加动态事件
        if random.random() < 0.3:  # 30%概率触发随机事件
            random_event = self._generate_random_event()
            next_segment["random_event"] = random_event

        return next_segment

    def _determine_genre(
        self,
        image_data: Optional[Dict[str, Any]],
        music_data: Optional[Dict[str, Any]],
        theme: Optional[str]
    ) -> StoryGenre:
        """根据输入确定故事类型"""

        # 基于主题关键词
        if theme:
            theme_lower = theme.lower()
            if any(word in theme_lower for word in ["魔法", "龙", "精灵", "wizard", "magic"]):
                return StoryGenre.FANTASY
            elif any(word in theme_lower for word in ["未来", "科技", "太空", "robot", "cyber"]):
                return StoryGenre.SCI_FI
            elif any(word in theme_lower for word in ["爱", "浪漫", "love", "romantic"]):
                return StoryGenre.ROMANCE
            elif any(word in theme_lower for word in ["恐怖", "黑暗", "scary", "horror"]):
                return StoryGenre.HORROR
            elif any(word in theme_lower for word in ["搞笑", "欢乐", "funny", "comedy"]):
                return StoryGenre.COMEDY

        # 基于音乐特征
        if music_data:
            tempo = music_data.get("tempo", 120)
            mood = music_data.get("mood", "neutral")

            if tempo < 80 and mood in ["dark", "mysterious"]:
                return StoryGenre.MYSTERY
            elif tempo > 140 and mood in ["energetic", "exciting"]:
                return StoryGenre.ADVENTURE
            elif mood in ["romantic", "tender"]:
                return StoryGenre.ROMANCE

        # 默认返回冒险类型
        return StoryGenre.ADVENTURE

    def _create_world(self, genre: StoryGenre, theme: Optional[str]) -> StoryWorld:
        """创建故事世界"""
        world_templates = {
            StoryGenre.FANTASY: {
                "name": "艾瑟利亚大陆",
                "description": "一个充满魔法与奇迹的世界，古老的预言正在应验",
                "atmosphere": "神秘而壮丽",
                "time_period": "中世纪奇幻时代",
                "locations": [
                    {"name": "水晶之塔", "description": "魔法师议会所在地"},
                    {"name": "迷雾森林", "description": "精灵族的家园"},
                    {"name": "龙骨山脉", "description": "传说中巨龙沉睡之地"}
                ],
                "rules": [
                    "魔法需要等价交换",
                    "预言不可违抗但可以重新解释",
                    "真名拥有力量"
                ],
                "magic_system": "元素魔法系统：火、水、土、风、光、暗"
            },
            StoryGenre.SCI_FI: {
                "name": "新伊甸星系",
                "description": "人类殖民宇宙的前哨站，科技与人性的试验场",
                "atmosphere": "冰冷而充满可能",
                "time_period": "公元2385年",
                "locations": [
                    {"name": "轨道城", "description": "漂浮在行星轨道上的巨型都市"},
                    {"name": "量子实验室", "description": "进行时空实验的秘密设施"},
                    {"name": "外星遗迹", "description": "古老文明留下的神秘建筑"}
                ],
                "rules": [
                    "AI拥有受限的自主权",
                    "时间旅行会产生平行宇宙",
                    "意识可以数字化传输"
                ],
                "magic_system": "量子科技：操控概率和维度"
            },
            StoryGenre.MYSTERY: {
                "name": "雾都贝克街",
                "description": "维多利亚时代的伦敦，迷雾中隐藏着无数秘密",
                "atmosphere": "阴郁而神秘",
                "time_period": "1890年代",
                "locations": [
                    {"name": "贝克街221B", "description": "侦探的住所和办公室"},
                    {"name": "泰晤士码头", "description": "罪案多发地带"},
                    {"name": "贵族俱乐部", "description": "上流社会的秘密集会地"}
                ],
                "rules": [
                    "每个人都有秘密",
                    "最不可能的往往是真相",
                    "细节决定一切"
                ],
                "magic_system": None
            }
        }

        template = world_templates.get(genre, world_templates[StoryGenre.FANTASY])

        # 根据主题自定义
        if theme and "海" in theme:
            template["locations"].append({"name": "深海王国", "description": "海底的神秘文明"})

        return StoryWorld(**template)

    def _generate_characters(self, genre: StoryGenre, world: StoryWorld) -> List[Character]:
        """生成故事角色"""
        characters = []

        # 主角
        protagonist_templates = {
            StoryGenre.FANTASY: {
                "name": "艾琳",
                "role": CharacterRole.PROTAGONIST,
                "description": "一个发现自己拥有神秘力量的普通女孩",
                "personality": ["勇敢", "善良", "好奇"],
                "motivation": "寻找自己的真实身份",
                "dialogue_style": "真诚而充满疑问",
                "emoji": "🧙‍♀️"
            },
            StoryGenre.SCI_FI: {
                "name": "凯德",
                "role": CharacterRole.PROTAGONIST,
                "description": "星际探索者，寻找人类的新家园",
                "personality": ["理性", "坚定", "孤独"],
                "motivation": "拯救濒临毁灭的地球",
                "dialogue_style": "简洁而富有哲理",
                "emoji": "👨‍🚀"
            },
            StoryGenre.MYSTERY: {
                "name": "夏洛克",
                "role": CharacterRole.PROTAGONIST,
                "description": "天才侦探，用逻辑解开一切谜团",
                "personality": ["聪明", "冷静", "傲慢"],
                "motivation": "追求真相和正义",
                "dialogue_style": "精准而略带嘲讽",
                "emoji": "🕵️"
            }
        }

        # 创建主角
        protagonist_template = protagonist_templates.get(
            genre,
            protagonist_templates[StoryGenre.FANTASY]
        )
        protagonist = Character(
            **protagonist_template,
            relationship={}
        )
        characters.append(protagonist)

        # 导师角色
        mentor = Character(
            name=self._generate_name("mentor"),
            role=CharacterRole.MENTOR,
            description="充满智慧的引导者",
            personality=["睿智", "神秘", "慈祥"],
            motivation="培养下一代英雄",
            dialogue_style="充满隐喻和哲理",
            emoji="🧙‍♂️",
            relationship={protagonist.name: "导师"}
        )
        characters.append(mentor)
        protagonist.relationship[mentor.name] = "学生"

        # 反派角色
        antagonist = Character(
            name=self._generate_name("villain"),
            role=CharacterRole.ANTAGONIST,
            description="强大而复杂的对手",
            personality=["野心勃勃", "冷酷", "魅力"],
            motivation="获得终极力量",
            dialogue_style="优雅而充满威胁",
            emoji="👿",
            relationship={protagonist.name: "宿敌"}
        )
        characters.append(antagonist)
        protagonist.relationship[antagonist.name] = "对手"

        # 伙伴角色
        sidekick = Character(
            name=self._generate_name("friend"),
            role=CharacterRole.SIDEKICK,
            description="忠诚的朋友和战友",
            personality=["幽默", "忠诚", "乐观"],
            motivation="支持主角完成使命",
            dialogue_style="轻松幽默",
            emoji="🤗",
            relationship={protagonist.name: "最好的朋友"}
        )
        characters.append(sidekick)
        protagonist.relationship[sidekick.name] = "挚友"

        return characters

    def _generate_name(self, role_type: str) -> str:
        """生成角色名字"""
        names = {
            "mentor": ["甘道夫", "梅林", "尤达", "邓布利多", "莫菲斯"],
            "villain": ["萨鲁曼", "达斯维达", "索伦", "瑟诺斯", "伏地魔"],
            "friend": ["山姆", "罗恩", "华生", "乔巴", "皮卡丘"]
        }
        return random.choice(names.get(role_type, ["无名"]))

    def _create_story_outline(
        self,
        genre: StoryGenre,
        characters: List[Character],
        world: StoryWorld
    ) -> List[StoryBeat]:
        """创建故事大纲"""
        # 选择故事模板
        if genre in [StoryGenre.FANTASY, StoryGenre.SCI_FI, StoryGenre.ADVENTURE]:
            template = self.STORY_TEMPLATES["hero_journey"]
        elif genre == StoryGenre.MYSTERY:
            template = self.STORY_TEMPLATES["mystery_solving"]
        elif genre == StoryGenre.ROMANCE:
            template = self.STORY_TEMPLATES["romance_arc"]
        else:
            template = self.STORY_TEMPLATES["rise_and_fall"]

        outline = []
        protagonist = next(c for c in characters if c.role == CharacterRole.PROTAGONIST)
        antagonist = next(c for c in characters if c.role == CharacterRole.ANTAGONIST)

        for i, beat_name in enumerate(template["beats"][:6]):  # 生成前6个节拍
            beat = StoryBeat(
                id=f"beat_{i}",
                type=self._classify_beat_type(i, len(template["beats"])),
                content=self._generate_beat_content(beat_name, characters, world),
                mood=self._determine_beat_mood(beat_name),
                tension_level=i / len(template["beats"]),
                characters_involved=[protagonist.name, antagonist.name],
                choices=[],
                consequences={}
            )
            outline.append(beat)

        return outline

    def _classify_beat_type(self, index: int, total: int) -> str:
        """分类节拍类型"""
        proportion = index / total
        if proportion < 0.2:
            return "opening"
        elif proportion < 0.4:
            return "rising_action"
        elif proportion < 0.6:
            return "climax"
        elif proportion < 0.8:
            return "falling_action"
        else:
            return "resolution"

    def _generate_beat_content(
        self,
        beat_name: str,
        characters: List[Character],
        world: StoryWorld
    ) -> str:
        """生成节拍内容"""
        protagonist = next(c for c in characters if c.role == CharacterRole.PROTAGONIST)

        beat_templates = {
            "平凡世界": f"{protagonist.name}在{world.locations[0]['name']}过着平静的生活，直到一个神秘的预兆出现...",
            "冒险召唤": f"一位神秘的信使带来了紧急消息：{world.name}正面临前所未有的危机！",
            "拒绝召唤": f"{protagonist.name}犹豫了，这个任务太危险了，而且{protagonist.emoji}还没有准备好...",
            "遇见导师": f"在最迷茫的时刻，智者出现了，带来了古老的智慧和神秘的力量...",
            "跨越门槛": f"终于，{protagonist.name}下定决心，踏上了通往未知的道路...",
            "考验与盟友": f"在{world.locations[1]['name']}，{protagonist.name}遇到了意想不到的盟友和可怕的敌人..."
        }

        return beat_templates.get(beat_name, f"{protagonist.name}继续着冒险...")

    def _determine_beat_mood(self, beat_name: str) -> str:
        """确定节拍情绪"""
        mood_map = {
            "平凡世界": "peaceful",
            "冒险召唤": "mysterious",
            "拒绝召唤": "anxious",
            "遇见导师": "hopeful",
            "跨越门槛": "determined",
            "考验与盟友": "tense",
            "接近洞穴": "ominous",
            "严峻考验": "intense",
            "获得回报": "triumphant",
            "归途": "reflective",
            "复活": "desperate",
            "携宝而归": "celebratory"
        }
        return mood_map.get(beat_name, "neutral")

    def _generate_opening(
        self,
        outline: List[StoryBeat],
        characters: List[Character],
        world: StoryWorld
    ) -> Dict[str, Any]:
        """生成开篇"""
        protagonist = next(c for c in characters if c.role == CharacterRole.PROTAGONIST)

        opening = {
            "chapter": 1,
            "title": "序章：命运的召唤",
            "content": f"""
{world.atmosphere}的{world.name}，{world.time_period}。

{protagonist.name}站在{world.locations[0]['name']}的边缘，凝视着远方。
{protagonist.description}

"又是平静的一天。"
{protagonist.name}轻声说道，{protagonist.emoji}的表情中带着一丝不易察觉的渴望。

但命运的齿轮已经开始转动...
            """.strip(),
            "choices": [
                {
                    "id": "explore",
                    "text": "去探索神秘的声音",
                    "consequence": "discover_secret"
                },
                {
                    "id": "ignore",
                    "text": "忽略预感，继续日常生活",
                    "consequence": "delayed_adventure"
                },
                {
                    "id": "investigate",
                    "text": "调查奇怪的现象",
                    "consequence": "early_revelation"
                }
            ],
            "mood": "mysterious",
            "music_cue": "soft_beginning",
            "visual": "wide_landscape"
        }

        return opening

    def _add_interactive_elements(self, outline: List[StoryBeat]) -> Dict[str, Any]:
        """添加互动元素"""
        return {
            "choice_points": self._generate_choice_points(outline),
            "mini_games": self._create_mini_games(outline),
            "collectibles": self._generate_collectibles(),
            "relationship_system": self._create_relationship_system(),
            "moral_choices": self._generate_moral_choices()
        }

    def _generate_choice_points(self, outline: List[StoryBeat]) -> List[Dict[str, Any]]:
        """生成选择点"""
        choice_points = []

        for beat in outline:
            if beat.tension_level > 0.3:  # 在紧张时刻添加选择
                choices = [
                    {
                        "beat_id": beat.id,
                        "choices": [
                            {
                                "action": "fight",
                                "text": "勇敢战斗",
                                "outcome": "gain_strength",
                                "risk": "high"
                            },
                            {
                                "action": "negotiate",
                                "text": "尝试谈判",
                                "outcome": "gain_ally",
                                "risk": "medium"
                            },
                            {
                                "action": "flee",
                                "text": "战术撤退",
                                "outcome": "escape_danger",
                                "risk": "low"
                            }
                        ]
                    }
                ]
                choice_points.extend(choices)

        return choice_points

    def _create_mini_games(self, outline: List[StoryBeat]) -> List[Dict[str, Any]]:
        """创建小游戏"""
        return [
            {
                "type": "puzzle",
                "name": "古老符文解密",
                "description": "解开神秘的符文组合",
                "difficulty": "medium",
                "reward": "unlock_secret_path"
            },
            {
                "type": "rhythm",
                "name": "魔法仪式",
                "description": "按照节奏完成施法动作",
                "difficulty": "hard",
                "reward": "powerful_spell"
            },
            {
                "type": "choice_tree",
                "name": "智慧考验",
                "description": "回答导师的哲学问题",
                "difficulty": "easy",
                "reward": "wisdom_boost"
            }
        ]

    def _generate_collectibles(self) -> List[Dict[str, Any]]:
        """生成收集品"""
        return [
            {"name": "古老日记页", "type": "lore", "description": "揭示世界历史的片段"},
            {"name": "魔法水晶", "type": "power", "description": "增强角色能力"},
            {"name": "友谊信物", "type": "relationship", "description": "加深与角色的羁绊"},
            {"name": "隐藏彩蛋", "type": "easter_egg", "description": "解锁特殊内容"}
        ]

    def _create_relationship_system(self) -> Dict[str, Any]:
        """创建关系系统"""
        return {
            "affinity_levels": ["陌生", "认识", "友好", "亲密", "挚爱"],
            "influence_factors": [
                "dialogue_choices",
                "gift_giving",
                "quest_completion",
                "time_spent"
            ],
            "relationship_effects": [
                "unlock_dialogues",
                "special_quests",
                "ending_variations",
                "combat_bonuses"
            ]
        }

    def _generate_moral_choices(self) -> List[Dict[str, Any]]:
        """生成道德选择"""
        return [
            {
                "situation": "发现被困的敌人",
                "choices": [
                    {"action": "rescue", "alignment": "good", "consequence": "gain_unlikely_ally"},
                    {"action": "ignore", "alignment": "neutral", "consequence": "maintain_status"},
                    {"action": "eliminate", "alignment": "evil", "consequence": "remove_threat"}
                ]
            },
            {
                "situation": "获得强大的力量",
                "choices": [
                    {"action": "share", "alignment": "good", "consequence": "strengthen_team"},
                    {"action": "keep", "alignment": "neutral", "consequence": "personal_power"},
                    {"action": "monopolize", "alignment": "evil", "consequence": "absolute_power"}
                ]
            }
        ]

    def _generate_next_segment(
        self,
        story: Dict[str, Any],
        player_choice: Optional[str],
        user_input: Optional[str]
    ) -> Dict[str, Any]:
        """生成下一段故事"""
        current_chapter = story["current_chapter"]

        # 根据玩家选择确定故事发展
        if player_choice:
            for choice in current_chapter.get("choices", []):
                if choice["id"] == player_choice:
                    consequence = choice["consequence"]
                    break
            else:
                consequence = "default"
        else:
            consequence = "default"

        # 生成新内容
        next_content = self._write_next_scene(story, consequence, user_input)

        # 生成新选择
        new_choices = self._generate_new_choices(story, consequence)

        # 更新章节
        next_chapter = {
            "chapter": current_chapter["chapter"] + 1,
            "title": self._generate_chapter_title(story, consequence),
            "content": next_content,
            "choices": new_choices,
            "mood": self._determine_mood(story, consequence),
            "music_cue": self._suggest_music(story, consequence),
            "visual": self._suggest_visual(story, consequence)
        }

        return next_chapter

    def _create_mood_arc(self, outline: List[StoryBeat]) -> List[Dict[str, Any]]:
        """创建情绪弧线"""
        mood_arc = []

        for beat in outline:
            mood_point = {
                "beat_id": beat.id,
                "mood": beat.mood,
                "intensity": beat.tension_level,
                "color_palette": self._mood_to_colors(beat.mood),
                "music_tempo": self._mood_to_tempo(beat.mood),
                "lighting_style": self._mood_to_lighting(beat.mood)
            }
            mood_arc.append(mood_point)

        return mood_arc

    def _mood_to_colors(self, mood: str) -> List[str]:
        """将情绪映射到颜色"""
        color_map = {
            "peaceful": ["#87CEEB", "#98FB98", "#F0E68C"],
            "mysterious": ["#4B0082", "#483D8B", "#6A5ACD"],
            "anxious": ["#DC143C", "#FF6347", "#FF4500"],
            "hopeful": ["#FFD700", "#FFA500", "#FF8C00"],
            "tense": ["#8B0000", "#B22222", "#DC143C"],
            "triumphant": ["#FFD700", "#FF6347", "#FF1493"]
        }
        return color_map.get(mood, ["#808080", "#A9A9A9", "#C0C0C0"])

    def _mood_to_tempo(self, mood: str) -> int:
        """将情绪映射到音乐节奏"""
        tempo_map = {
            "peaceful": 60,
            "mysterious": 80,
            "anxious": 120,
            "hopeful": 100,
            "tense": 140,
            "triumphant": 130
        }
        return tempo_map.get(mood, 90)

    def _mood_to_lighting(self, mood: str) -> str:
        """将情绪映射到灯光风格"""
        lighting_map = {
            "peaceful": "soft_warm",
            "mysterious": "dim_blue",
            "anxious": "flashing_red",
            "hopeful": "bright_golden",
            "tense": "stark_contrast",
            "triumphant": "radiant_rainbow"
        }
        return lighting_map.get(mood, "neutral")

    def _generate_soundtrack_cues(
        self,
        outline: List[StoryBeat],
        music_data: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """生成配乐提示"""
        cues = []

        for beat in outline:
            cue = {
                "beat_id": beat.id,
                "music_style": self._beat_to_music_style(beat),
                "instruments": self._beat_to_instruments(beat),
                "tempo": self._mood_to_tempo(beat.mood),
                "key": self._mood_to_key(beat.mood),
                "dynamics": self._tension_to_dynamics(beat.tension_level)
            }
            cues.append(cue)

        return cues

    def _beat_to_music_style(self, beat: StoryBeat) -> str:
        """将节拍映射到音乐风格"""
        if beat.type == "opening":
            return "ambient"
        elif beat.type == "rising_action":
            return "building_orchestral"
        elif beat.type == "climax":
            return "epic_battle"
        elif beat.type == "falling_action":
            return "emotional_strings"
        else:
            return "peaceful_resolution"

    def _beat_to_instruments(self, beat: StoryBeat) -> List[str]:
        """将节拍映射到乐器"""
        if beat.tension_level < 0.3:
            return ["piano", "strings", "flute"]
        elif beat.tension_level < 0.6:
            return ["orchestra", "brass", "timpani"]
        else:
            return ["full_orchestra", "choir", "percussion"]

    def _mood_to_key(self, mood: str) -> str:
        """将情绪映射到音调"""
        key_map = {
            "peaceful": "C major",
            "mysterious": "D minor",
            "anxious": "B minor",
            "hopeful": "G major",
            "tense": "E minor",
            "triumphant": "D major"
        }
        return key_map.get(mood, "A minor")

    def _tension_to_dynamics(self, tension: float) -> str:
        """将紧张度映射到音乐力度"""
        if tension < 0.3:
            return "pp (pianissimo)"
        elif tension < 0.5:
            return "mp (mezzo-piano)"
        elif tension < 0.7:
            return "mf (mezzo-forte)"
        elif tension < 0.9:
            return "f (forte)"
        else:
            return "ff (fortissimo)"

    def _generate_visual_cues(
        self,
        outline: List[StoryBeat],
        image_data: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """生成视觉提示"""
        cues = []

        for beat in outline:
            cue = {
                "beat_id": beat.id,
                "camera_angle": self._beat_to_camera(beat),
                "lighting": self._mood_to_lighting(beat.mood),
                "color_grading": self._mood_to_colors(beat.mood),
                "effects": self._tension_to_effects(beat.tension_level),
                "composition": self._beat_to_composition(beat)
            }
            cues.append(cue)

        return cues

    def _beat_to_camera(self, beat: StoryBeat) -> str:
        """将节拍映射到摄像机角度"""
        if beat.type == "opening":
            return "wide_establishing"
        elif beat.type == "climax":
            return "dynamic_action"
        elif beat.type == "resolution":
            return "slow_pullback"
        else:
            return "medium_shot"

    def _tension_to_effects(self, tension: float) -> List[str]:
        """将紧张度映射到视觉效果"""
        effects = []
        if tension > 0.3:
            effects.append("motion_blur")
        if tension > 0.5:
            effects.append("particle_effects")
        if tension > 0.7:
            effects.append("screen_shake")
        if tension > 0.9:
            effects.append("time_dilation")
        return effects

    def _beat_to_composition(self, beat: StoryBeat) -> str:
        """将节拍映射到构图"""
        composition_map = {
            "opening": "rule_of_thirds",
            "rising_action": "diagonal_lines",
            "climax": "center_focus",
            "falling_action": "symmetrical",
            "resolution": "golden_ratio"
        }
        return composition_map.get(beat.type, "balanced")

    def export_story(self, format: str = "json") -> Any:
        """导出故事"""
        if not self.current_story:
            return None

        if format == "json":
            return json.dumps(self.current_story, ensure_ascii=False, indent=2)
        elif format == "markdown":
            return self._export_as_markdown()
        elif format == "interactive_html":
            return self._export_as_interactive_html()
        else:
            return self.current_story

    def _export_as_markdown(self) -> str:
        """导出为Markdown格式"""
        if not self.current_story:
            return ""

        md = f"# {self.current_story['title']}\n\n"
        md += f"**类型**: {self.current_story['genre']}\n\n"

        md += "## 角色\n\n"
        for char in self.current_story['characters']:
            md += f"### {char.emoji} {char.name}\n"
            md += f"- **角色**: {char.role.value}\n"
            md += f"- **描述**: {char.description}\n"
            md += f"- **个性**: {', '.join(char.personality)}\n\n"

        md += "## 故事章节\n\n"
        md += self.current_story['current_chapter']['content']

        return md

    def _export_as_interactive_html(self) -> str:
        """导出为交互式HTML"""
        # 这里可以生成包含JavaScript的交互式HTML
        # 实际实现时可以使用模板引擎
        return "<html><!-- Interactive story HTML --></html>"