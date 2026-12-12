import pygame

pygame.init()
pygame.mixer.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("大乱斗 - 最终模块化版")
clock = pygame.time.Clock()

# 字体
font_large = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 60)
font_medium = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 30)
font_small = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 20)
font_damage = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 40) 
font_win = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 90) 
font_big_damage = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 70)
font_taunt = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 50) 
font_countdown = pygame.font.Font("C:/Windows/Fonts/simhei.ttf", 120) 

# 音效加载
try:
    sound_hit = pygame.mixer.Sound("sounds/hit.wav")
    sound_hurt = pygame.mixer.Sound("sounds/hurt.wav")
except:
    sound_hit = None
    sound_hurt = None

# 去除黑底函数
def remove_black_bg(surface):
    surface = surface.convert_alpha()
    width, height = surface.get_size()
    for x in range(width):
        for y in range(height):
            r, g, b, a = surface.get_at((x, y))
            if r < 25 and g < 25 and b < 25: 
                surface.set_at((x, y), (0, 0, 0, 0)) 
    return surface

# 背景加载
try:
    bg_menu = pygame.image.load("images_menu/bg_menu.png")
    bg_menu = pygame.transform.scale(bg_menu, (WIDTH, HEIGHT))
except: bg_menu = None
    
try:
    bg_fight = pygame.image.load("images_fight/bg_fight.png")
    bg_fight = pygame.transform.scale(bg_fight, (WIDTH, HEIGHT))
except: bg_fight = None