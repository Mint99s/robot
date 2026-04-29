from typing import List, Dict, Any
from constants import (
    TILE_FLOOR, TILE_WALL, TILE_BUTTON, TILE_DOOR, TILE_TRAP, TILE_TARGET,
    DIRECTION_RIGHT, DIRECTION_DOWN, DIRECTION_LEFT, DIRECTION_UP
)
from game_objects import Level

F = TILE_FLOOR
W = TILE_WALL
B = TILE_BUTTON
D = TILE_DOOR
Tr = TILE_TRAP
Tg = TILE_TARGET

LEVELS: List[Dict[str, Any]] = []

def init_levels():
    global LEVELS
    
    LEVELS = [
        {
            "level_id": 1,
            "name": "入门训练",
            "description": "学会基本移动和推箱子，将箱子推到目标点上！",
            "grid": [
                [W, W, W, W, W, W, W, W, W, W],
                [W, F, F, F, F, F, F, F, F, W],
                [W, F, F, F, F, F, F, F, F, W],
                [W, F, F, F, F, F, F, F, F, W],
                [W, F, F, F, F, F, F, F, F, W],
                [W, F, F, F, F, F, F, F, F, W],
                [W, F, F, F, F, F, F, F, Tg, W],
                [W, W, W, W, W, W, W, W, W, W]
            ],
            "robot_pos": (1, 3),
            "robot_dir": DIRECTION_RIGHT,
            "boxes": [(4, 3)],
            "buttons": [],
            "doors": []
        },
        {
            "level_id": 2,
            "name": "机关开门",
            "description": "将箱子推到按钮上，可以打开对应的门！",
            "grid": [
                [W, W, W, W, W, W, W, W, W, W],
                [W, F, F, F, F, W, F, F, F, W],
                [W, F, F, F, F, W, F, F, F, W],
                [W, F, F, F, F, D, F, F, F, W],
                [W, F, F, F, F, W, F, F, Tg, W],
                [W, F, F, F, F, W, F, F, F, W],
                [W, B, F, F, F, W, F, F, F, W],
                [W, W, W, W, W, W, W, W, W, W]
            ],
            "robot_pos": (1, 1),
            "robot_dir": DIRECTION_DOWN,
            "boxes": [(3, 3)],
            "buttons": [(1, 6, 0)],
            "doors": [(5, 3, 0, False)]
        },
        {
            "level_id": 3,
            "name": "危险陷阱",
            "description": "小心陷阱！需要绕过陷阱，拾取并放下箱子！",
            "grid": [
                [W, W, W, W, W, W, W, W, W, W],
                [W, F, F, F, F, F, F, F, F, W],
                [W, F, F, Tr, Tr, Tr, F, F, F, W],
                [W, F, F, F, F, F, F, F, F, W],
                [W, F, F, F, F, F, F, F, F, W],
                [W, F, F, Tr, Tr, Tr, F, F, F, W],
                [W, F, F, F, F, F, F, F, Tg, W],
                [W, W, W, W, W, W, W, W, W, W]
            ],
            "robot_pos": (1, 1),
            "robot_dir": DIRECTION_RIGHT,
            "boxes": [(7, 3)],
            "buttons": [],
            "doors": []
        },
        {
            "level_id": 4,
            "name": "终极挑战",
            "description": "综合运用所有技能，完成双重目标！",
            "grid": [
                [W, W, W, W, W, W, W, W, W, W],
                [W, F, F, F, W, W, F, F, F, W],
                [W, F, B, F, D, F, F, F, Tg, W],
                [W, F, F, F, W, W, F, F, F, W],
                [W, W, W, W, W, W, D, W, W, W],
                [W, F, F, F, F, F, F, F, F, W],
                [W, F, B, F, F, F, F, F, Tg, W],
                [W, W, W, W, W, W, W, W, W, W]
            ],
            "robot_pos": (1, 1),
            "robot_dir": DIRECTION_DOWN,
            "boxes": [(3, 1), (8, 5)],
            "buttons": [(2, 2, 0), (2, 6, 1)],
            "doors": [(4, 2, 0, False), (6, 4, 1, False)]
        }
    ]

def get_level(level_id: int) -> Level:
    init_levels()
    for level_data in LEVELS:
        if level_data["level_id"] == level_id:
            return Level(
                level_id=level_data["level_id"],
                name=level_data["name"],
                grid=level_data["grid"],
                robot_pos=level_data["robot_pos"],
                robot_dir=level_data["robot_dir"],
                boxes=level_data["boxes"],
                buttons=level_data["buttons"],
                doors=level_data["doors"],
                description=level_data["description"]
            )
    raise ValueError(f"Level {level_id} not found")

def get_all_levels() -> List[Level]:
    init_levels()
    return [
        Level(
            level_id=level_data["level_id"],
            name=level_data["name"],
            grid=level_data["grid"],
            robot_pos=level_data["robot_pos"],
            robot_dir=level_data["robot_dir"],
            boxes=level_data["boxes"],
            buttons=level_data["buttons"],
            doors=level_data["doors"],
            description=level_data["description"]
        )
        for level_data in LEVELS
    ]
