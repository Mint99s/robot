import pygame
import os
from typing import List, Tuple, Optional, Dict, Any
from constants import (
    TILE_SIZE, ASSETS_DIR,
    DIRECTION_UP, DIRECTION_RIGHT, DIRECTION_DOWN, DIRECTION_LEFT,
    TILE_FLOOR, TILE_WALL, TILE_BUTTON, TILE_DOOR, TILE_TRAP, TILE_TARGET,
    INSTRUCTION_MOVE, INSTRUCTION_TURN_LEFT, INSTRUCTION_TURN_RIGHT,
    INSTRUCTION_PICKUP, INSTRUCTION_PUT_DOWN, INSTRUCTION_PUSH, INSTRUCTION_WAIT,
    GAME_STATE_EDIT, GAME_STATE_RUNNING, GAME_STATE_PAUSED, GAME_STATE_WIN, GAME_STATE_LOSE
)

class ImageManager:
    _instance = None
    _images: Dict[str, pygame.Surface] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    @classmethod
    def load_images(cls):
        image_files = [
            "robot", "floor", "wall", "box", 
            "button", "button_pressed", 
            "door_closed", "door_open",
            "trap", "target", "box_on_target"
        ]
        
        for name in image_files:
            path = os.path.join(ASSETS_DIR, f"{name}.png")
            if os.path.exists(path):
                image = pygame.image.load(path).convert_alpha()
                if image.get_size() != (TILE_SIZE, TILE_SIZE):
                    image = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))
                cls._images[name] = image
    
    @classmethod
    def get_image(cls, name: str) -> Optional[pygame.Surface]:
        return cls._images.get(name)
    
    @classmethod
    def get_robot_image(cls, direction: int) -> pygame.Surface:
        robot = cls._images.get("robot")
        if robot is None:
            return pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        
        angles = {
            DIRECTION_UP: 0,
            DIRECTION_RIGHT: 270,
            DIRECTION_DOWN: 180,
            DIRECTION_LEFT: 90
        }
        
        return pygame.transform.rotate(robot.copy(), angles[direction])


class Memento:
    def __init__(self, state: Dict[str, Any]):
        self._state = state
    
    def get_state(self) -> Dict[str, Any]:
        return self._state


class Robot:
    def __init__(self, x: int = 1, y: int = 1, direction: int = DIRECTION_RIGHT):
        self.x = x
        self.y = y
        self.direction = direction
        self.carrying = None
    
    def get_direction_delta(self) -> Tuple[int, int]:
        deltas = {
            DIRECTION_UP: (0, -1),
            DIRECTION_RIGHT: (1, 0),
            DIRECTION_DOWN: (0, 1),
            DIRECTION_LEFT: (-1, 0)
        }
        return deltas[self.direction]
    
    def turn_left(self):
        self.direction = (self.direction - 1) % 4
    
    def turn_right(self):
        self.direction = (self.direction + 1) % 4
    
    def save_state(self) -> Dict[str, Any]:
        return {
            'x': self.x,
            'y': self.y,
            'direction': self.direction,
            'carrying': self.carrying
        }
    
    def load_state(self, state: Dict[str, Any]):
        self.x = state['x']
        self.y = state['y']
        self.direction = state['direction']
        self.carrying = state.get('carrying')


class Box:
    def __init__(self, x: int = 0, y: int = 0, on_target: bool = False):
        self.x = x
        self.y = y
        self.on_target = on_target
    
    def save_state(self) -> Dict[str, Any]:
        return {
            'x': self.x,
            'y': self.y,
            'on_target': self.on_target
        }
    
    def load_state(self, state: Dict[str, Any]):
        self.x = state['x']
        self.y = state['y']
        self.on_target = state['on_target']


class Button:
    def __init__(self, x: int = 0, y: int = 0, linked_door: int = 0):
        self.x = x
        self.y = y
        self.linked_door = linked_door
        self.pressed = False
    
    def save_state(self) -> Dict[str, Any]:
        return {
            'x': self.x,
            'y': self.y,
            'linked_door': self.linked_door,
            'pressed': self.pressed
        }
    
    def load_state(self, state: Dict[str, Any]):
        self.x = state['x']
        self.y = state['y']
        self.linked_door = state['linked_door']
        self.pressed = state['pressed']


class Door:
    def __init__(self, x: int = 0, y: int = 0, door_id: int = 0, open: bool = False):
        self.x = x
        self.y = y
        self.door_id = door_id
        self.open = open
    
    def save_state(self) -> Dict[str, Any]:
        return {
            'x': self.x,
            'y': self.y,
            'door_id': self.door_id,
            'open': self.open
        }
    
    def load_state(self, state: Dict[str, Any]):
        self.x = state['x']
        self.y = state['y']
        self.door_id = state['door_id']
        self.open = state['open']


class Level:
    def __init__(self, level_id: int, name: str, grid: List[List[int]], 
                 robot_pos: Tuple[int, int] = (1, 1), robot_dir: int = DIRECTION_RIGHT,
                 boxes: List[Tuple[int, int]] = None, 
                 buttons: List[Tuple[int, int, int]] = None,
                 doors: List[Tuple[int, int, int, bool]] = None,
                 description: str = ""):
        self.level_id = level_id
        self.name = name
        self.grid = grid
        self.robot_pos = robot_pos
        self.robot_dir = robot_dir
        self.boxes = boxes or []
        self.buttons = buttons or []
        self.doors = doors or []
        self.description = description
        self.height = len(grid)
        self.width = len(grid[0]) if grid else 0
    
    def get_tile_type(self, x: int, y: int) -> int:
        if 0 <= y < self.height and 0 <= x < self.width:
            return self.grid[y][x]
        return TILE_WALL
    
    def is_walkable(self, x: int, y: int, game_state: 'GameState') -> bool:
        tile = self.get_tile_type(x, y)
        
        if tile == TILE_WALL:
            return False
        
        if tile == TILE_DOOR:
            for door in game_state.doors:
                if door.x == x and door.y == y:
                    return door.open
        
        for box in game_state.boxes:
            if box.x == x and box.y == y:
                return False
        
        return True
    
    def is_traversable(self, x: int, y: int, game_state: 'GameState') -> bool:
        tile = self.get_tile_type(x, y)
        
        if tile == TILE_WALL:
            return False
        
        if tile == TILE_DOOR:
            for door in game_state.doors:
                if door.x == x and door.y == y:
                    return door.open
        
        return True


class GameState:
    def __init__(self, level: Level):
        self.level = level
        self.robot = Robot(*level.robot_pos, level.robot_dir)
        self.boxes: List[Box] = [Box(x, y) for x, y in level.boxes]
        self.buttons: List[Button] = [Button(x, y, linked) for x, y, linked in level.buttons]
        self.doors: List[Door] = [Door(x, y, door_id, open) for x, y, door_id, open in level.doors]
        self.instructions: List[str] = []
        self.current_instruction_index = -1
        self.state = GAME_STATE_EDIT
        self.history: List[Memento] = []
        self.error_message = ""
        self.animation_progress = 0
        self.animating = False
        self.animation_target = None
        self.animation_start = None
        
        self.update_buttons()
    
    def add_instruction(self, instruction: str):
        if self.state == GAME_STATE_EDIT:
            self.instructions.append(instruction)
    
    def remove_instruction(self, index: int):
        if self.state == GAME_STATE_EDIT and 0 <= index < len(self.instructions):
            self.instructions.pop(index)
    
    def clear_instructions(self):
        if self.state == GAME_STATE_EDIT:
            self.instructions.clear()
    
    def can_move_forward(self) -> bool:
        dx, dy = self.robot.get_direction_delta()
        new_x = self.robot.x + dx
        new_y = self.robot.y + dy
        
        if not self.level.is_traversable(new_x, new_y, self):
            return False
        
        for door in self.doors:
            if door.x == new_x and door.y == new_y and not door.open:
                return False
        
        return True
    
    def can_push_box(self) -> bool:
        dx, dy = self.robot.get_direction_delta()
        box_x = self.robot.x + dx
        box_y = self.robot.y + dy
        
        box_at_pos = None
        for box in self.boxes:
            if box.x == box_x and box.y == box_y:
                box_at_pos = box
                break
        
        if box_at_pos is None:
            return False
        
        new_box_x = box_x + dx
        new_box_y = box_y + dy
        
        if not self.level.is_traversable(new_box_x, new_box_y, self):
            return False
        
        for door in self.doors:
            if door.x == new_box_x and door.y == new_box_y and not door.open:
                return False
        
        for box in self.boxes:
            if box.x == new_box_x and box.y == new_box_y:
                return False
        
        return True
    
    def execute_instruction(self, instruction: str) -> Tuple[bool, str]:
        self.history.append(Memento(self.save_state()))
        
        if instruction == INSTRUCTION_MOVE:
            if not self.can_move_forward():
                return False, "前方有障碍物，无法移动！"
            dx, dy = self.robot.get_direction_delta()
            self.robot.x += dx
            self.robot.y += dy
            
        elif instruction == INSTRUCTION_TURN_LEFT:
            self.robot.turn_left()
            
        elif instruction == INSTRUCTION_TURN_RIGHT:
            self.robot.turn_right()
            
        elif instruction == INSTRUCTION_PICKUP:
            if self.robot.carrying is not None:
                return False, "机器人已经在携带箱子！"
            dx, dy = self.robot.get_direction_delta()
            pickup_x = self.robot.x + dx
            pickup_y = self.robot.y + dy
            
            box_to_pick = None
            for box in self.boxes:
                if box.x == pickup_x and box.y == pickup_y:
                    box_to_pick = box
                    break
            
            if box_to_pick is None:
                return False, "前方没有箱子可拾取！"
            
            self.boxes.remove(box_to_pick)
            self.robot.carrying = (box_to_pick.x, box_to_pick.y)
            
        elif instruction == INSTRUCTION_PUT_DOWN:
            if self.robot.carrying is None:
                return False, "机器人没有携带箱子！"
            dx, dy = self.robot.get_direction_delta()
            put_x = self.robot.x + dx
            put_y = self.robot.y + dy
            
            if not self.level.is_traversable(put_x, put_y, self):
                return False, "放下位置有障碍物！"
            
            for door in self.doors:
                if door.x == put_x and door.y == put_y and not door.open:
                    return False, "无法在关闭的门前放下箱子！"
            
            for box in self.boxes:
                if box.x == put_x and box.y == put_y:
                    return False, "放下位置已有箱子！"
            
            self.boxes.append(Box(put_x, put_y))
            self.robot.carrying = None
            
        elif instruction == INSTRUCTION_PUSH:
            if not self.can_push_box():
                return False, "无法推动箱子！"
            dx, dy = self.robot.get_direction_delta()
            box_x = self.robot.x + dx
            box_y = self.robot.y + dy
            
            for box in self.boxes:
                if box.x == box_x and box.y == box_y:
                    box.x += dx
                    box.y += dy
                    break
            
            self.robot.x += dx
            self.robot.y += dy
            
        elif instruction == INSTRUCTION_WAIT:
            pass
            
        else:
            return False, f"未知指令：{instruction}"
        
        self.update_buttons()
        
        if self.check_trap():
            return False, "机器人掉入陷阱！"
        
        return True, ""
    
    def update_buttons(self):
        for button in self.buttons:
            button.pressed = False
            
            if self.robot.x == button.x and self.robot.y == button.y:
                button.pressed = True
                continue
            
            for box in self.boxes:
                if box.x == button.x and box.y == button.y:
                    button.pressed = True
                    break
        
        for door in self.doors:
            door.open = False
            for button in self.buttons:
                if button.linked_door == door.door_id and button.pressed:
                    door.open = True
                    break
        
        for box in self.boxes:
            box.on_target = (self.level.get_tile_type(box.x, box.y) == TILE_TARGET)
    
    def check_trap(self) -> bool:
        return self.level.get_tile_type(self.robot.x, self.robot.y) == TILE_TRAP
    
    def check_win(self) -> bool:
        for box in self.boxes:
            if not box.on_target:
                return False
        return len(self.boxes) > 0
    
    def save_state(self) -> Dict[str, Any]:
        return {
            'robot': self.robot.save_state(),
            'boxes': [box.save_state() for box in self.boxes],
            'buttons': [button.save_state() for button in self.buttons],
            'doors': [door.save_state() for door in self.doors],
            'current_instruction_index': self.current_instruction_index
        }
    
    def load_state(self, state: Dict[str, Any]):
        self.robot.load_state(state['robot'])
        
        self.boxes = []
        for box_state in state['boxes']:
            box = Box()
            box.load_state(box_state)
            self.boxes.append(box)
        
        self.buttons = []
        for btn_state in state['buttons']:
            btn = Button()
            btn.load_state(btn_state)
            self.buttons.append(btn)
        
        self.doors = []
        for door_state in state['doors']:
            door = Door()
            door.load_state(door_state)
            self.doors.append(door)
        
        self.current_instruction_index = state['current_instruction_index']
    
    def undo(self) -> bool:
        if not self.history:
            return False
        
        memento = self.history.pop()
        self.load_state(memento.get_state())
        self.update_buttons()
        return True
    
    def reset(self):
        self.robot = Robot(*self.level.robot_pos, self.level.robot_dir)
        self.boxes = [Box(x, y) for x, y in self.level.boxes]
        self.buttons = [Button(x, y, linked) for x, y, linked in self.level.buttons]
        self.doors = [Door(x, y, door_id, open) for x, y, door_id, open in self.level.doors]
        self.current_instruction_index = -1
        self.state = GAME_STATE_EDIT
        self.history = []
        self.error_message = ""
        self.update_buttons()
    
    def start_execution(self):
        if not self.instructions:
            return False
        if self.current_instruction_index == len(self.instructions) - 1 and self.current_instruction_index != -1:
            return False
        self.state = GAME_STATE_RUNNING
        return True
    
    def execute_next(self) -> Tuple[bool, str]:
        if self.current_instruction_index >= len(self.instructions) - 1:
            if self.check_win():
                self.state = GAME_STATE_WIN
                return False, ""
            else:
                self.state = GAME_STATE_EDIT
                return False, ""
        
        self.current_instruction_index += 1
        instruction = self.instructions[self.current_instruction_index]
        
        success, message = self.execute_instruction(instruction)
        
        if not success:
            self.state = GAME_STATE_LOSE
            self.error_message = message
            return False, message
        
        if self.check_win():
            self.state = GAME_STATE_WIN
            return False, ""
        
        return True, ""
