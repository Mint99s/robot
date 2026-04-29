# -*- coding: utf-8 -*-
import pygame
import sys
import os
from typing import List, Tuple, Optional

from constants import (
    TILE_SIZE, GRID_WIDTH, GRID_HEIGHT,
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY,
    BLUE, GREEN, RED, YELLOW, PURPLE, ORANGE, CYAN,
    DIRECTION_UP, DIRECTION_RIGHT, DIRECTION_DOWN, DIRECTION_LEFT,
    INSTRUCTION_MOVE, INSTRUCTION_TURN_LEFT, INSTRUCTION_TURN_RIGHT,
    INSTRUCTION_PICKUP, INSTRUCTION_PUT_DOWN, INSTRUCTION_PUSH, INSTRUCTION_WAIT,
    INSTRUCTION_NAMES, INSTRUCTION_COLORS,
    TILE_FLOOR, TILE_WALL, TILE_BUTTON, TILE_DOOR, TILE_TRAP, TILE_TARGET,
    GAME_STATE_EDIT, GAME_STATE_RUNNING, GAME_STATE_PAUSED, GAME_STATE_WIN, GAME_STATE_LOSE
)
from game_objects import ImageManager, GameState
from levels import get_level, get_all_levels

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

pygame.init()
pygame.font.init()

FONT_LARGE = pygame.font.SysFont("SimHei", 28, bold=True)
FONT_MEDIUM = pygame.font.SysFont("SimHei", 20)
FONT_SMALL = pygame.font.SysFont("SimHei", 16)

class ButtonUI:
    def __init__(self, x: int, y: int, width: int, height: int, text: str, 
                 color: Tuple[int, int, int] = GRAY, 
                 hover_color: Tuple[int, int, int] = LIGHT_GRAY,
                 border_color: Tuple[int, int, int] = BLACK):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.border_color = border_color
        self.hovered = False
    
    def draw(self, screen: pygame.Surface):
        color = self.hover_color if self.hovered else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, self.border_color, self.rect, 2)
        
        text_surface = FONT_SMALL.render(self.text, True, BLACK)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def is_clicked(self, pos: Tuple[int, int]) -> bool:
        return self.rect.collidepoint(pos)
    
    def check_hover(self, pos: Tuple[int, int]):
        self.hovered = self.rect.collidepoint(pos)

class InstructionButton:
    def __init__(self, x: int, y: int, width: int, height: int, instruction: str):
        self.rect = pygame.Rect(x, y, width, height)
        self.instruction = instruction
        self.text = INSTRUCTION_NAMES[instruction]
        self.color = INSTRUCTION_COLORS[instruction]
        self.hovered = False
    
    def draw(self, screen: pygame.Surface):
        color = tuple(min(c + 40, 255) for c in self.color) if self.hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        pygame.draw.rect(screen, DARK_GRAY, self.rect, 2, border_radius=5)
        
        text_surface = FONT_SMALL.render(self.text, True, WHITE if max(self.color) < 150 else BLACK)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)
    
    def is_clicked(self, pos: Tuple[int, int]) -> bool:
        return self.rect.collidepoint(pos)
    
    def check_hover(self, pos: Tuple[int, int]):
        self.hovered = self.rect.collidepoint(pos)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("机器人编程闯关游戏")
        self.clock = pygame.time.Clock()
        
        ImageManager.load_images()
        
        self.all_levels = get_all_levels()
        self.current_level_index = 0
        self.load_level(0)
        
        self.instruction_buttons = self.create_instruction_buttons()
        self.control_buttons = self.create_control_buttons()
        
        self.instruction_scroll = 0
        self.max_instruction_scroll = 0
        
        self.running = True
        self.execution_timer = 0
        self.execution_interval = 500
        
        self.level_select = False
        self.level_buttons = self.create_level_buttons()
    
    def load_level(self, level_index: int):
        if 0 <= level_index < len(self.all_levels):
            self.current_level_index = level_index
            level = self.all_levels[level_index]
            self.game_state = GameState(level)
            self.level_select = False
    
    def create_instruction_buttons(self) -> List[InstructionButton]:
        instructions = [
            INSTRUCTION_MOVE,
            INSTRUCTION_TURN_LEFT,
            INSTRUCTION_TURN_RIGHT,
            INSTRUCTION_PICKUP,
            INSTRUCTION_PUT_DOWN,
            INSTRUCTION_PUSH,
            INSTRUCTION_WAIT
        ]
        
        buttons = []
        x = GRID_WIDTH * TILE_SIZE + 10
        y = 105
        
        for i, instr in enumerate(instructions):
            col = i % 2
            row = i // 2
            btn_x = x + col * 140
            btn_y = y + row * 32
            buttons.append(InstructionButton(btn_x, btn_y, 130, 28, instr))
        
        return buttons
    
    def create_control_buttons(self) -> List[ButtonUI]:
        x = GRID_WIDTH * TILE_SIZE + 10
        y = 245
        
        buttons = [
            ButtonUI(x, y, 130, 32, "执行程序", GREEN, (150, 255, 150)),
            ButtonUI(x + 140, y, 130, 32, "暂停执行", YELLOW, (255, 255, 150)),
            ButtonUI(x, y + 38, 130, 32, "撤销一步", ORANGE, (255, 200, 100)),
            ButtonUI(x + 140, y + 38, 130, 32, "重置关卡", RED, (255, 150, 150)),
            ButtonUI(x, y + 76, 270, 32, "选择关卡", BLUE, (100, 200, 255)),
            ButtonUI(x, y + 114, 270, 32, "清空指令", GRAY, LIGHT_GRAY),
        ]
        
        return buttons
    
    def create_level_buttons(self) -> List[ButtonUI]:
        buttons = []
        start_x = SCREEN_WIDTH // 2 - 180
        start_y = SCREEN_HEIGHT // 2 - 50
        
        for i, level in enumerate(self.all_levels):
            btn_x = start_x + (i % 2) * 190
            btn_y = start_y + (i // 2) * 50
            buttons.append(ButtonUI(
                btn_x, btn_y, 180, 40,
                f"第 {level.level_id} 关: {level.name}",
                BLUE, (100, 200, 255)
            ))
        
        return buttons
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.MOUSEMOTION:
                pos = pygame.mouse.get_pos()
                for btn in self.instruction_buttons:
                    btn.check_hover(pos)
                for btn in self.control_buttons:
                    btn.check_hover(pos)
                if self.level_select:
                    for btn in self.level_buttons:
                        btn.check_hover(pos)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                
                if self.level_select:
                    for i, btn in enumerate(self.level_buttons):
                        if btn.is_clicked(pos):
                            self.load_level(i)
                            return
                    
                    if not any(btn.is_clicked(pos) for btn in self.level_buttons):
                        self.level_select = False
                    return
                
                if self.game_state.state == GAME_STATE_EDIT:
                    for btn in self.instruction_buttons:
                        if btn.is_clicked(pos):
                            self.game_state.add_instruction(btn.instruction)
                            break
                    
                    queue_rect = self.get_instruction_queue_rect()
                    if queue_rect.collidepoint(pos):
                        relative_y = pos[1] - queue_rect.y + self.instruction_scroll
                        index = relative_y // 25
                        if 0 <= index < len(self.game_state.instructions):
                            if event.button == pygame.BUTTON_RIGHT or (
                                event.button == pygame.BUTTON_LEFT and 
                                pygame.key.get_mods() & pygame.KMOD_CTRL
                            ):
                                self.game_state.remove_instruction(index)
                
                for i, btn in enumerate(self.control_buttons):
                    if btn.is_clicked(pos):
                        self.handle_control_button(i)
                        break
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.level_select = False
                elif event.key == pygame.K_r:
                    self.game_state.reset()
                elif event.key == pygame.K_SPACE:
                    if self.game_state.state == GAME_STATE_EDIT and self.game_state.instructions:
                        self.game_state.start_execution()
                elif event.key == pygame.K_s and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                    pass
            
            elif event.type == pygame.MOUSEWHEEL:
                queue_rect = self.get_instruction_queue_rect()
                mouse_pos = pygame.mouse.get_pos()
                if queue_rect.collidepoint(mouse_pos):
                    self.instruction_scroll -= event.y * 20
                    max_scroll = max(0, len(self.game_state.instructions) * 25 - queue_rect.height)
                    self.instruction_scroll = max(0, min(self.instruction_scroll, max_scroll))
    
    def get_instruction_queue_rect(self) -> pygame.Rect:
        x = GRID_WIDTH * TILE_SIZE + 10
        y = 435
        width = 280
        height = 217
        return pygame.Rect(x, y, width, height)
    
    def handle_control_button(self, index: int):
        if index == 0:
            if self.game_state.state == GAME_STATE_EDIT and self.game_state.instructions:
                self.game_state.start_execution()
                self.execution_timer = pygame.time.get_ticks()
        
        elif index == 1:
            if self.game_state.state == GAME_STATE_RUNNING:
                self.game_state.state = GAME_STATE_PAUSED
            elif self.game_state.state == GAME_STATE_PAUSED:
                self.game_state.state = GAME_STATE_RUNNING
                self.execution_timer = pygame.time.get_ticks()
        
        elif index == 2:
            if self.game_state.history:
                if self.game_state.state in [GAME_STATE_WIN, GAME_STATE_LOSE]:
                    pass
                self.game_state.undo()
                if self.game_state.state in [GAME_STATE_WIN, GAME_STATE_LOSE]:
                    self.game_state.state = GAME_STATE_EDIT
        
        elif index == 3:
            self.game_state.reset()
        
        elif index == 4:
            self.level_select = True
        
        elif index == 5:
            if self.game_state.state == GAME_STATE_EDIT:
                self.game_state.clear_instructions()
    
    def update(self):
        current_time = pygame.time.get_ticks()
        
        if self.game_state.state == GAME_STATE_RUNNING:
            if current_time - self.execution_timer >= self.execution_interval:
                self.execution_timer = current_time
                should_continue, _ = self.game_state.execute_next()
                
                if not should_continue:
                    if self.game_state.state == GAME_STATE_WIN:
                        pass
                    elif self.game_state.state == GAME_STATE_LOSE:
                        pass
        
        queue_rect = self.get_instruction_queue_rect()
        max_scroll = max(0, len(self.game_state.instructions) * 25 - queue_rect.height)
        self.instruction_scroll = max(0, min(self.instruction_scroll, max_scroll))
    
    def draw_tile(self, x: int, y: int, tile_type: int):
        screen_x = x * TILE_SIZE
        screen_y = y * TILE_SIZE
        
        floor_img = ImageManager.get_image("floor")
        if floor_img:
            self.screen.blit(floor_img, (screen_x, screen_y))
        
        if tile_type == TILE_WALL:
            wall_img = ImageManager.get_image("wall")
            if wall_img:
                self.screen.blit(wall_img, (screen_x, screen_y))
        
        elif tile_type == TILE_BUTTON:
            button_pressed = False
            for btn in self.game_state.buttons:
                if btn.x == x and btn.y == y:
                    button_pressed = btn.pressed
                    break
            
            btn_img = ImageManager.get_image("button_pressed" if button_pressed else "button")
            if btn_img:
                self.screen.blit(btn_img, (screen_x, screen_y))
        
        elif tile_type == TILE_DOOR:
            door_open = False
            for door in self.game_state.doors:
                if door.x == x and door.y == y:
                    door_open = door.open
                    break
            
            door_img = ImageManager.get_image("door_open" if door_open else "door_closed")
            if door_img:
                self.screen.blit(door_img, (screen_x, screen_y))
        
        elif tile_type == TILE_TRAP:
            trap_img = ImageManager.get_image("trap")
            if trap_img:
                self.screen.blit(trap_img, (screen_x, screen_y))
        
        elif tile_type == TILE_TARGET:
            has_box = False
            for box in self.game_state.boxes:
                if box.x == x and box.y == y:
                    has_box = True
                    break
            
            if not has_box:
                target_img = ImageManager.get_image("target")
                if target_img:
                    self.screen.blit(target_img, (screen_x, screen_y))
    
    def draw_game_grid(self):
        for y in range(self.game_state.level.height):
            for x in range(self.game_state.level.width):
                tile_type = self.game_state.level.get_tile_type(x, y)
                self.draw_tile(x, y, tile_type)
        
        for box in self.game_state.boxes:
            screen_x = box.x * TILE_SIZE
            screen_y = box.y * TILE_SIZE
            
            if box.on_target:
                box_img = ImageManager.get_image("box_on_target")
            else:
                box_img = ImageManager.get_image("box")
            
            if box_img:
                self.screen.blit(box_img, (screen_x, screen_y))
        
        robot_x = self.game_state.robot.x * TILE_SIZE
        robot_y = self.game_state.robot.y * TILE_SIZE
        robot_img = ImageManager.get_robot_image(self.game_state.robot.direction)
        self.screen.blit(robot_img, (robot_x, robot_y))
        
        if self.game_state.robot.carrying:
            box_img = ImageManager.get_image("box")
            if box_img:
                small_box = pygame.transform.scale(box_img, (TILE_SIZE // 2, TILE_SIZE // 2))
                self.screen.blit(small_box, (robot_x + TILE_SIZE // 4, robot_y + TILE_SIZE // 4))
    
    def draw_ui(self):
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (GRID_WIDTH * TILE_SIZE, 0, 300, SCREEN_HEIGHT))
        pygame.draw.rect(self.screen, GRAY, 
                        (GRID_WIDTH * TILE_SIZE + 5, 5, 290, SCREEN_HEIGHT - 10))
        
        title = FONT_LARGE.render(f"第 {self.game_state.level.level_id} 关", True, WHITE)
        title_rect = title.get_rect(centerx=GRID_WIDTH * TILE_SIZE + 150, y=10)
        self.screen.blit(title, title_rect)
        
        level_name = FONT_MEDIUM.render(self.game_state.level.name, True, WHITE)
        level_name_rect = level_name.get_rect(centerx=GRID_WIDTH * TILE_SIZE + 150, y=45)
        self.screen.blit(level_name, level_name_rect)
        
        instr_label = FONT_MEDIUM.render("可用指令（点击添加）:", True, WHITE)
        self.screen.blit(instr_label, (GRID_WIDTH * TILE_SIZE + 10, 80))
        
        for btn in self.instruction_buttons:
            btn.draw(self.screen)
        
        for btn in self.control_buttons:
            btn.draw(self.screen)
        
        queue_label = FONT_MEDIUM.render("指令队列:", True, WHITE)
        self.screen.blit(queue_label, (GRID_WIDTH * TILE_SIZE + 10, 410))
        
        hint_text = FONT_SMALL.render("（右键/CTRL+左键删除）", True, LIGHT_GRAY)
        self.screen.blit(hint_text, (GRID_WIDTH * TILE_SIZE + 120, 413))
        
        queue_rect = self.get_instruction_queue_rect()
        pygame.draw.rect(self.screen, BLACK, queue_rect, 2)
        pygame.draw.rect(self.screen, (30, 30, 40), queue_rect.inflate(-2, -2))
        
        for i, instr in enumerate(self.game_state.instructions):
            item_y = queue_rect.y + i * 25 - self.instruction_scroll
            
            if queue_rect.top <= item_y + 25 and item_y <= queue_rect.bottom:
                is_current = (i == self.game_state.current_instruction_index)
                is_past = (i < self.game_state.current_instruction_index)
                
                if is_current:
                    bg_color = YELLOW
                elif is_past:
                    bg_color = (100, 150, 100)
                else:
                    bg_color = INSTRUCTION_COLORS[instr]
                
                item_rect = pygame.Rect(queue_rect.x + 2, item_y + 2, queue_rect.width - 4, 23)
                pygame.draw.rect(self.screen, bg_color, item_rect, border_radius=3)
                
                text = f"{i+1:2d}. {INSTRUCTION_NAMES[instr]}"
                text_color = WHITE if max(bg_color) < 150 else BLACK
                text_surface = FONT_SMALL.render(text, True, text_color)
                self.screen.blit(text_surface, (queue_rect.x + 8, item_y + 5))
        
        self.draw_status_bar()
        self.draw_game_state_overlay()
    
    def draw_status_bar(self):
        bar_rect = pygame.Rect(0, GRID_HEIGHT * TILE_SIZE, GRID_WIDTH * TILE_SIZE, 150)
        pygame.draw.rect(self.screen, DARK_GRAY, bar_rect)
        pygame.draw.rect(self.screen, GRAY, bar_rect.inflate(-5, -5))
        
        desc_lines = self.wrap_text(self.game_state.level.description, GRID_WIDTH * TILE_SIZE - 20, FONT_SMALL)
        y = GRID_HEIGHT * TILE_SIZE + 10
        
        for line in desc_lines:
            text_surface = FONT_SMALL.render(line, True, WHITE)
            self.screen.blit(text_surface, (10, y))
            y += 22
        
        stats_text = f"已执行: {self.game_state.current_instruction_index + 1 if self.game_state.current_instruction_index >= 0 else 0} / {len(self.game_state.instructions)} 条指令"
        stats_surface = FONT_MEDIUM.render(stats_text, True, CYAN)
        self.screen.blit(stats_surface, (10, GRID_HEIGHT * TILE_SIZE + 120))
    
    def wrap_text(self, text: str, max_width: int, font: pygame.font.Font) -> List[str]:
        words = text.split(" ")
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + " " + word if current_line else word
            test_surface = font.render(test_line, True, WHITE)
            
            if test_surface.get_width() <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def draw_game_state_overlay(self):
        if self.game_state.state == GAME_STATE_WIN:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 100, 0, 180))
            self.screen.blit(overlay, (0, 0))
            
            win_text = FONT_LARGE.render("恭喜通关！", True, YELLOW)
            win_rect = win_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
            self.screen.blit(win_text, win_rect)
            
            hint = FONT_MEDIUM.render("按 R 重置关卡 或 选择关卡", True, WHITE)
            hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
            self.screen.blit(hint, hint_rect)
            
            if self.current_level_index < len(self.all_levels) - 1:
                next_hint = FONT_MEDIUM.render("点击选择下一关！", True, GREEN)
                next_hint_rect = next_hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
                self.screen.blit(next_hint, next_hint_rect)
        
        elif self.game_state.state == GAME_STATE_LOSE:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((100, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            
            lose_text = FONT_LARGE.render("任务失败！", True, RED)
            lose_rect = lose_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
            self.screen.blit(lose_text, lose_rect)
            
            if self.game_state.error_message:
                error_text = FONT_MEDIUM.render(self.game_state.error_message, True, WHITE)
                error_rect = error_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
                self.screen.blit(error_text, error_rect)
            
            hint = FONT_MEDIUM.render("按 R 重置关卡，或使用撤销", True, YELLOW)
            hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
            self.screen.blit(hint, hint_rect)
        
        elif self.game_state.state == GAME_STATE_PAUSED:
            paused_text = FONT_MEDIUM.render("已暂停，点击继续执行", True, YELLOW)
            paused_rect = paused_text.get_rect(centerx=GRID_WIDTH * TILE_SIZE // 2, y=10)
            self.screen.blit(paused_text, paused_rect)
    
    def draw_level_select(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        title = FONT_LARGE.render("选择关卡", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120))
        self.screen.blit(title, title_rect)
        
        for btn in self.level_buttons:
            btn.draw(self.screen)
        
        hint = FONT_MEDIUM.render("点击选择关卡，或按 ESC 取消", True, GRAY)
        hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(hint, hint_rect)
    
    def draw(self):
        self.screen.fill(BLACK)
        
        self.draw_game_grid()
        self.draw_ui()
        
        if self.level_select:
            self.draw_level_select()
        
        pygame.display.flip()
    
    def run(self):
        while self.running:
            self.handle_events()
            
            if not self.level_select:
                self.update()
            
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

def main():
    game = Game()
    game.run()

if __name__ == "__main__":
    main()
