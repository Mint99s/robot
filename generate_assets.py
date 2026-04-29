from PIL import Image, ImageDraw
import os
from constants import TILE_SIZE, ASSETS_DIR

def create_robot_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center_x = TILE_SIZE // 2
    center_y = TILE_SIZE // 2
    
    draw.ellipse([(8, 8), (TILE_SIZE-8, TILE_SIZE-8)], fill=(100, 150, 255), outline=(50, 100, 200), width=3)
    draw.ellipse([(16, 16), (32, 32)], fill=(255, 255, 255), outline=(0, 0, 0), width=2)
    draw.ellipse([(20, 20), (26, 26)], fill=(0, 0, 0))
    draw.ellipse([(48, 20), (56, 28)], fill=(255, 255, 255), outline=(0, 0, 0), width=2)
    draw.ellipse([(50, 22), (54, 26)], fill=(0, 0, 0))
    
    direction_arrow = [(center_x, 5), (center_x-8, 20), (center_x+8, 20)]
    draw.polygon(direction_arrow, fill=(255, 100, 100), outline=(200, 50, 50), width=2)
    
    img.save(os.path.join(ASSETS_DIR, "robot.png"))

def create_floor_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (TILE_SIZE, TILE_SIZE)], fill=(200, 180, 160))
    draw.rectangle([(2, 2), (TILE_SIZE-2, TILE_SIZE-2)], fill=(220, 200, 180))
    
    for i in range(0, TILE_SIZE, 16):
        draw.line([(i, 0), (i, TILE_SIZE)], fill=(180, 160, 140), width=1)
        draw.line([(0, i), (TILE_SIZE, i)], fill=(180, 160, 140), width=1)
    
    img.save(os.path.join(ASSETS_DIR, "floor.png"))

def create_wall_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (TILE_SIZE, TILE_SIZE)], fill=(80, 80, 80))
    
    for y in range(0, TILE_SIZE, 16):
        offset = 0 if y % 32 == 0 else 16
        for x in range(offset, TILE_SIZE, 32):
            draw.rectangle([(x+1, y+1), (x+30, y+14)], fill=(100, 100, 100), outline=(60, 60, 60), width=1)
    
    img.save(os.path.join(ASSETS_DIR, "wall.png"))

def create_box_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(8, 8), (TILE_SIZE-8, TILE_SIZE-8)], fill=(180, 140, 80), outline=(120, 80, 40), width=3)
    draw.rectangle([(16, 16), (TILE_SIZE-16, TILE_SIZE-16)], fill=(200, 160, 100), outline=(140, 100, 60), width=2)
    
    draw.line([(12, 12), (TILE_SIZE-12, TILE_SIZE-12)], fill=(120, 80, 40), width=2)
    draw.line([(TILE_SIZE-12, 12), (12, TILE_SIZE-12)], fill=(120, 80, 40), width=2)
    
    img.save(os.path.join(ASSETS_DIR, "box.png"))

def create_button_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (TILE_SIZE, TILE_SIZE)], fill=(200, 180, 160))
    draw.rectangle([(2, 2), (TILE_SIZE-2, TILE_SIZE-2)], fill=(220, 200, 180))
    
    center_x = TILE_SIZE // 2
    center_y = TILE_SIZE // 2
    radius = 20
    
    draw.ellipse([(center_x-radius, center_y-radius), (center_x+radius, center_y+radius)], 
                  fill=(255, 100, 100), outline=(200, 50, 50), width=3)
    
    draw.ellipse([(center_x-radius-2, center_y-radius-2), (center_x+radius+2, center_y+radius+2)], 
                  outline=(150, 0, 0), width=1)
    
    img.save(os.path.join(ASSETS_DIR, "button.png"))

def create_button_pressed_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (TILE_SIZE, TILE_SIZE)], fill=(200, 180, 160))
    draw.rectangle([(2, 2), (TILE_SIZE-2, TILE_SIZE-2)], fill=(220, 200, 180))
    
    center_x = TILE_SIZE // 2
    center_y = TILE_SIZE // 2
    radius = 16
    
    draw.ellipse([(center_x-radius, center_y-radius), (center_x+radius, center_y+radius)], 
                  fill=(100, 200, 100), outline=(50, 150, 50), width=3)
    
    draw.ellipse([(center_x-radius-6, center_y-radius-6), (center_x+radius+6, center_y+radius+6)], 
                  outline=(150, 0, 0), width=1)
    
    img.save(os.path.join(ASSETS_DIR, "button_pressed.png"))

def create_door_closed_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (TILE_SIZE, TILE_SIZE)], fill=(100, 60, 30))
    draw.rectangle([(4, 4), (TILE_SIZE-4, TILE_SIZE-4)], fill=(130, 90, 50), outline=(80, 40, 10), width=2)
    
    draw.line([(TILE_SIZE//2, 4), (TILE_SIZE//2, TILE_SIZE-4)], fill=(80, 40, 10), width=2)
    draw.rectangle([(20, 10), (44, 54)], fill=(150, 110, 70), outline=(80, 40, 10), width=1)
    
    draw.ellipse([(50, 30), (56, 38)], fill=(200, 200, 100), outline=(150, 150, 50), width=1)
    
    draw.line([(10, 25), (TILE_SIZE-10, 25)], fill=(200, 200, 0), width=2)
    draw.line([(10, 35), (TILE_SIZE-10, 35)], fill=(200, 200, 0), width=2)
    
    img.save(os.path.join(ASSETS_DIR, "door_closed.png"))

def create_door_open_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (TILE_SIZE, TILE_SIZE)], fill=(200, 180, 160))
    draw.rectangle([(2, 2), (TILE_SIZE-2, TILE_SIZE-2)], fill=(220, 200, 180))
    
    draw.rectangle([(2, 2), (12, TILE_SIZE-2)], fill=(100, 60, 30), outline=(80, 40, 10), width=2)
    draw.rectangle([(TILE_SIZE-12, 2), (TILE_SIZE-2, TILE_SIZE-2)], fill=(100, 60, 30), outline=(80, 40, 10), width=2)
    
    draw.rectangle([(2, 2), (TILE_SIZE-2, 10)], fill=(80, 40, 10), outline=(60, 20, 0), width=1)
    draw.rectangle([(2, TILE_SIZE-10), (TILE_SIZE-2, TILE_SIZE-2)], fill=(80, 40, 10), outline=(60, 20, 0), width=1)
    
    img.save(os.path.join(ASSETS_DIR, "door_open.png"))

def create_trap_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (TILE_SIZE, TILE_SIZE)], fill=(180, 160, 140))
    
    for i in range(8, TILE_SIZE-8, 8):
        draw.line([(i, 8), (i, TILE_SIZE-8)], fill=(80, 80, 80), width=2)
        draw.line([(8, i), (TILE_SIZE-8, i)], fill=(80, 80, 80), width=2)
    
    draw.rectangle([(16, 16), (TILE_SIZE-16, TILE_SIZE-16)], fill=(0, 0, 0))
    draw.rectangle([(20, 20), (TILE_SIZE-20, TILE_SIZE-20)], fill=(20, 20, 20))
    
    draw.rectangle([(24, 24), (32, 32)], fill=(40, 40, 40))
    draw.rectangle([(40, 32), (48, 40)], fill=(40, 40, 40))
    draw.rectangle([(24, 40), (32, 48)], fill=(40, 40, 40))
    
    img.save(os.path.join(ASSETS_DIR, "trap.png"))

def create_target_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (TILE_SIZE, TILE_SIZE)], fill=(200, 180, 160))
    draw.rectangle([(2, 2), (TILE_SIZE-2, TILE_SIZE-2)], fill=(220, 200, 180))
    
    center_x = TILE_SIZE // 2
    center_y = TILE_SIZE // 2
    
    for i in range(4):
        radius = 24 - i * 6
        color = (255 - i * 40, 255 - i * 40, 100) if i % 2 == 0 else (100, 100, 255)
        draw.ellipse([(center_x-radius, center_y-radius), (center_x+radius, center_y+radius)], 
                      fill=color, outline=(80, 80, 80), width=1)
    
    draw.ellipse([(center_x-6, center_y-6), (center_x+6, center_y+6)], 
                  fill=(255, 50, 50), outline=(200, 0, 0), width=2)
    
    img.save(os.path.join(ASSETS_DIR, "target.png"))

def create_box_on_target_image():
    img = Image.new('RGBA', (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    draw.rectangle([(0, 0), (TILE_SIZE, TILE_SIZE)], fill=(200, 180, 160))
    draw.rectangle([(2, 2), (TILE_SIZE-2, TILE_SIZE-2)], fill=(220, 200, 180))
    
    center_x = TILE_SIZE // 2
    center_y = TILE_SIZE // 2
    
    for i in range(4):
        radius = 24 - i * 6
        color = (255 - i * 40, 255 - i * 40, 100) if i % 2 == 0 else (100, 100, 255)
        draw.ellipse([(center_x-radius, center_y-radius), (center_x+radius, center_y+radius)], 
                      fill=color, outline=(80, 80, 80), width=1)
    
    draw.rectangle([(8, 8), (TILE_SIZE-8, TILE_SIZE-8)], fill=(180, 140, 80), outline=(120, 80, 40), width=3)
    draw.rectangle([(16, 16), (TILE_SIZE-16, TILE_SIZE-16)], fill=(200, 160, 100), outline=(140, 100, 60), width=2)
    
    draw.line([(12, 12), (TILE_SIZE-12, TILE_SIZE-12)], fill=(120, 80, 40), width=2)
    draw.line([(TILE_SIZE-12, 12), (12, TILE_SIZE-12)], fill=(120, 80, 40), width=2)
    
    img.save(os.path.join(ASSETS_DIR, "box_on_target.png"))

def generate_all_assets():
    if not os.path.exists(ASSETS_DIR):
        os.makedirs(ASSETS_DIR)
    
    print("Generating robot image...")
    create_robot_image()
    
    print("Generating floor image...")
    create_floor_image()
    
    print("Generating wall image...")
    create_wall_image()
    
    print("Generating box image...")
    create_box_image()
    
    print("Generating button images...")
    create_button_image()
    create_button_pressed_image()
    
    print("Generating door images...")
    create_door_closed_image()
    create_door_open_image()
    
    print("Generating trap image...")
    create_trap_image()
    
    print("Generating target images...")
    create_target_image()
    create_box_on_target_image()
    
    print("All assets generated successfully!")

if __name__ == "__main__":
    generate_all_assets()
