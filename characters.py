import pygame
from settings import remove_black_bg

# 加载图片的辅助函数
def load_img(path, fallback):
    try:
        return remove_black_bg(pygame.transform.scale(pygame.image.load(path), (120, 120)))
    except:
        return fallback

# 默认占位图
blank = pygame.Surface((120, 120))

try:
    # --- 奶龙 ---
    i1 = load_img("heroes/heroes_dragon/idle.png", blank)
    p1 = load_img("heroes/heroes_dragon/punch.png", i1)
    h1 = load_img("heroes/heroes_dragon/hurt.png", i1)
    skin1 = load_img("heroes/heroes_dragon/idle_skin.png", i1)
    p_skin1 = load_img("heroes/heroes_dragon/punch_skin.png", p1)
    h_skin1 = load_img("heroes/heroes_dragon/hurt_skin.png", h1)

    # --- 布莱恩 ---
    i2 = load_img("heroes/heroes_brian/idle.png", blank)
    p2 = load_img("heroes/heroes_brian/punch.png", i2)
    h2 = load_img("heroes/heroes_brian/hurt.png", i2)
    skin2 = load_img("heroes/heroes_brian/idle_skin.png", i2)
    p_skin2 = load_img("heroes/heroes_brian/punch_skin.png", p2)
    h_skin2 = load_img("heroes/heroes_brian/hurt_skin.png", h2)

    # --- 饺子 ---
    i3 = load_img("heroes/heroes_stewie/idle.png", blank)
    p3 = load_img("heroes/heroes_stewie/punch.png", i3)
    h3 = load_img("heroes/heroes_stewie/hurt.png", i3)
    skin3 = load_img("heroes/heroes_stewie/idle_skin.png", i3)
    p_skin3 = load_img("heroes/heroes_stewie/punch_skin.png", p3)
    h_skin3 = load_img("heroes/heroes_stewie/hurt_skin.png", h3)
    
    print("成功加载所有英雄皮肤与动作！")
except Exception as e:
    print("加载图片出现异常，请检查文件夹名字：", e)

# 英雄数据大字典
heroes = [
    {"name": "奶龙", "idle": i1, "punch": p1, "hurt": h1, "skin": skin1, "punch_skin": p_skin1, "hurt_skin": h_skin1},
    {"name": "布莱恩", "idle": i2, "punch": p2, "hurt": h2, "skin": skin2, "punch_skin": p_skin2, "hurt_skin": h_skin2},
    {"name": "饺子", "idle": i3, "punch": p3, "hurt": h3, "skin": skin3, "punch_skin": p_skin3, "hurt_skin": h_skin3}
]