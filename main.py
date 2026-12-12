import pygame
import sys
import random
import math
from settings import *
from characters import heroes

music_menu_path = "sounds/menu_music.wav"
music_fight_path = "sounds/fight_music.wav"
current_music = ""

def play_music(music_file):
    global current_music
    if current_music != music_file:
        current_music = music_file
        try:
            pygame.mixer.music.load(music_file)
            pygame.mixer.music.set_volume(0.3) 
            pygame.mixer.music.play(-1) 
        except: pygame.mixer.music.stop()

game_state = "MENU"
game_mode = "NORMAL" 
menu_selection = 0 
player_choice = 0  
enemy_choice = 1   
is_using_skin = False 
skin_selection = 0 

player_hp = 200; player_max_hp = 200; player_mp = 0     
player_x, player_y = 200, 430; facing_right = True
player_hurt_timer = 0; is_jumping = False; velocity_y = 0
is_punching = False; punch_timer = 0; has_hit = False
is_taunting = False; taunt_timer = 0     

enemy_hp = 200; enemy_max_hp = 200; enemy_mp = 0
enemy_x, enemy_y = 550, 430; enemy_facing_right = False
enemy_hurt_timer = 0; enemy_is_punching = False; enemy_punch_timer = 0
enemy_has_hit = False; enemy_attack_cooldown = 0
enemy_velocity_y = 0; enemy_is_jumping = False; enemy_scale = 1.0 
extra_enemies = []

projectiles = []; lightning_timer = 0; lightning_x = 0; dash_timer = 0      
screen_shake = 0; hit_stop = 0; combo_count = 0; combo_timer = 0
damage_texts = []; particles = []; heal_packs = []; red_flash_timer = 0
player_won = False; player_jump_offset = 0; enemy_jump_offset = 0
countdown_timer = 180; is_fighting = False; wave_count = 0; stage_count = 1      

def create_particles(x, y, color, count=15):
    for _ in range(count):
        particles.append({"x": x, "y": y, "vx": random.uniform(-6, 6), "vy": random.uniform(-10, 0), "timer": random.randint(20, 40), "color": color})

def spawn_extra_enemy():
    spawn_count = min(wave_count - 1, 3) 
    extra_enemies.clear()
    for _ in range(spawn_count):
        ex_choice = random.randint(0, 2)
        ex_x = random.randint(50, 650)
        if abs(ex_x - player_x) < 150: ex_x = 700 if player_x < 400 else 50
        extra_enemies.append({"choice": ex_choice, "x": ex_x, "y": 430, "hp": 100, "max_hp": 100, "hurt_timer": 0, "is_punching": False, "punch_timer": 0, "has_hit": False, "facing_right": True, "attack_cd": random.randint(20, 60)})

def reset_game():
    global player_x, player_y, player_hp, player_mp, velocity_y, is_jumping, is_punching, enemy_is_punching, enemy_attack_cooldown, facing_right
    global screen_shake, hit_stop, enemy_hurt_timer, player_hurt_timer, combo_count, combo_timer, damage_texts, red_flash_timer
    global player_won, player_jump_offset, enemy_jump_offset, projectiles, lightning_timer, lightning_x, dash_timer
    global enemy_velocity_y, enemy_is_jumping, is_taunting, taunt_timer, countdown_timer, is_fighting, wave_count, stage_count, particles, heal_packs, extra_enemies
    global enemy_hp, enemy_max_hp, enemy_x, enemy_y, enemy_scale, enemy_choice

    player_x, player_y = 200, 430; player_hp = 200; player_mp = 0; velocity_y = 0; is_jumping = False; is_punching = False; enemy_is_punching = False
    enemy_attack_cooldown = 0; screen_shake = 0; hit_stop = 0; enemy_hurt_timer = 0; player_hurt_timer = 0; combo_count = 0; combo_timer = 0
    damage_texts.clear(); red_flash_timer = 0; player_jump_offset = 0; enemy_jump_offset = 0; projectiles.clear(); lightning_timer = 0; lightning_x = 0
    dash_timer = 0; enemy_velocity_y = 0; enemy_is_jumping = False; is_taunting = False; taunt_timer = 0; particles.clear(); heal_packs.clear(); extra_enemies.clear()
    
    enemy_scale = 1.0
    
    if game_mode == "SURVIVAL":
        wave_count = 1; enemy_x, enemy_y = 550, 430; enemy_hp = 150; enemy_max_hp = 150; countdown_timer = 0; is_fighting = True
    elif game_mode == "NORMAL":
        enemy_hp = 200; enemy_max_hp = 200; enemy_x, enemy_y = 550, 430; countdown_timer = 180; is_fighting = False
    elif game_mode == "ARCADE":
        stage_count = 1; enemy_hp = 150; enemy_max_hp = 150; enemy_x, enemy_y = 550, 430; countdown_timer = 180; is_fighting = False
    
    while True:
        enemy_choice = random.randint(0, 2)
        if enemy_choice != player_choice: break

running = True
while running:
    if game_state in ["MENU", "SKIN"]: play_music(music_menu_path)
    elif game_state in ["PLAYING", "STAGE_CLEAR", "PAUSED"]: play_music(music_fight_path)
    elif game_state == "GAMEOVER":
        pygame.mixer.music.stop(); current_music = ""

    if hit_stop > 0 and game_state == "PLAYING":
        hit_stop -= 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
    else:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            
            if event.type == pygame.KEYDOWN:
                if game_state == "MENU":
                    if event.key in (pygame.K_w, pygame.K_UP): menu_selection = (menu_selection - 1) % 4
                    elif event.key in (pygame.K_s, pygame.K_DOWN): menu_selection = (menu_selection + 1) % 4
                    elif event.key == pygame.K_RETURN:
                        if menu_selection == 0: game_mode = "NORMAL"; reset_game(); game_state = "PLAYING"
                        elif menu_selection == 1: game_mode = "ARCADE"; reset_game(); game_state = "PLAYING"
                        elif menu_selection == 2: game_mode = "SURVIVAL"; reset_game(); game_state = "PLAYING"
                        elif menu_selection == 3: skin_selection = player_choice; game_state = "SKIN"
                    elif event.key == pygame.K_ESCAPE: running = False 
                        
                elif game_state == "SKIN":
                    # 【优化】A/D选人，W换衣服，S取消
                    if event.key in (pygame.K_a, pygame.K_LEFT): skin_selection = (skin_selection - 1) % 3
                    elif event.key in (pygame.K_d, pygame.K_RIGHT): skin_selection = (skin_selection + 1) % 3
                    elif event.key in (pygame.K_w, pygame.K_UP): is_using_skin = not is_using_skin
                    elif event.key == pygame.K_RETURN: player_choice = skin_selection; game_state = "MENU"
                    elif event.key == pygame.K_ESCAPE: game_state = "MENU"

                elif game_state == "PLAYING":
                    # 【新增】按 ESC 暂停游戏
                    if event.key == pygame.K_ESCAPE:
                        game_state = "PAUSED"
                    elif is_fighting and player_hp > 0 and not is_taunting:
                        if event.key in (pygame.K_w, pygame.K_UP):
                            if not is_jumping: velocity_y = -15; is_jumping = True
                        if event.key == pygame.K_j:
                            if not is_punching: is_punching = True; punch_timer = 15; has_hit = False 
                        if event.key == pygame.K_k:
                            if player_mp >= 50:
                                player_mp -= 50
                                if player_choice == 0: projectiles.append({"x": player_x + 60, "y": player_y + 40, "dir": (1 if facing_right else -1), "owner": "player"})
                                elif player_choice == 1: dash_timer = 15; has_hit = False 
                                elif player_choice == 2: lightning_timer = 30; lightning_x = enemy_x
                        if event.key == pygame.K_t:
                            if not is_taunting: is_taunting = True; taunt_timer = 60 
                
                # 【新增】暂停界面的按键逻辑
                elif game_state == "PAUSED":
                    if event.key == pygame.K_RETURN:
                        game_state = "PLAYING" # 继续游戏
                    elif event.key == pygame.K_m:
                        game_state = "MENU"    # 返回主菜单
                                
                elif game_state == "STAGE_CLEAR":
                    if event.key == pygame.K_RETURN:
                        stage_count += 1; player_hp = min(player_max_hp, player_hp + 30)
                        if stage_count > 3: game_state = "GAMEOVER"; player_won = True
                        else:
                            enemy_x, enemy_y = 550, 430
                            if stage_count == 2: enemy_hp = 250; enemy_max_hp = 250; enemy_scale = 1.2
                            if stage_count == 3: enemy_hp = 400; enemy_max_hp = 400; enemy_scale = 1.5
                            countdown_timer = 180; is_fighting = False; game_state = "PLAYING"
                            
                elif game_state == "GAMEOVER":
                    if event.key == pygame.K_RETURN: reset_game(); game_state = "PLAYING"
                    elif event.key == pygame.K_ESCAPE: game_state = "MENU"

        if game_state == "PLAYING":
            if not is_fighting:
                countdown_timer -= 1
                if countdown_timer <= 0: is_fighting = True
            else:
                if game_mode in ["ARCADE", "SURVIVAL"]:
                    if random.random() < 0.005 and len(heal_packs) < 3: 
                        heal_packs.append({"x": random.randint(100, 600), "y": 520, "timer": 600})
                for hp_pack in heal_packs[:]:
                    hp_pack["timer"] -= 1
                    if hp_pack["timer"] <= 0: heal_packs.remove(hp_pack); continue
                    if abs(player_x - hp_pack["x"]) < 60:
                        player_hp = min(player_max_hp, player_hp + 30)
                        if sound_hit: sound_hit.play()
                        damage_texts.append({"x": player_x + 50, "y": player_y - 20, "timer": 40, "value": "+30", "is_heal": True})
                        heal_packs.remove(hp_pack)
                
                if is_taunting:
                    taunt_timer -= 1
                    if taunt_timer <= 0: is_taunting = False

                if player_hp > 0 and player_hurt_timer <= 0 and dash_timer <= 0 and not is_taunting:
                    keys = pygame.key.get_pressed()
                    if (keys[pygame.K_a] or keys[pygame.K_LEFT]) and player_x > 0: player_x -= 5; facing_right = False 
                    if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) and player_x < 800 - 120: player_x += 5; facing_right = True   

                if dash_timer > 0:
                    dash_timer -= 1
                    if facing_right: player_x += 25
                    else: player_x -= 25
                    if player_x < 0: player_x = 0
                    if player_x > 680: player_x = 680
                    dash_rect = pygame.Rect(player_x - 20, player_y, 160, 120)
                    
                    if dash_rect.colliderect(pygame.Rect(enemy_x, enemy_y, 120 * enemy_scale, 120 * enemy_scale)) and not has_hit:
                        enemy_hp -= 50; has_hit = True; enemy_hurt_timer = 20
                        if sound_hit: sound_hit.play()
                        screen_shake = 20; hit_stop = 8; create_particles(enemy_x + 60, enemy_y + 60, (255, 200, 0), 20)
                        damage_texts.append({"x": enemy_x + 30, "y": enemy_y - 20, "timer": 60, "value": 50, "is_big": True})
                        if facing_right: enemy_x += 80; enemy_x = min(680, enemy_x)
                        else: enemy_x -= 80; enemy_x = max(0, enemy_x)
                    
                    for ex in extra_enemies[:]:
                        if dash_rect.colliderect(pygame.Rect(ex["x"], ex["y"], 120, 120)) and not has_hit:
                            ex["hp"] -= 50; ex["hurt_timer"] = 20; has_hit = True
                            if sound_hit: sound_hit.play()
                            create_particles(ex["x"] + 60, ex["y"] + 60, (255, 200, 0), 20)

                if lightning_timer > 0:
                    lightning_timer -= 1
                    if lightning_timer == 20: 
                        if abs(enemy_x - lightning_x) < 100:
                            enemy_hp -= 50; enemy_hurt_timer = 20
                            if sound_hit: sound_hit.play()
                            screen_shake = 20; hit_stop = 8; create_particles(enemy_x + 60, enemy_y + 60, (255, 50, 50), 20)
                        for ex in extra_enemies[:]:
                            if abs(ex["x"] - lightning_x) < 100:
                                ex["hp"] -= 50; ex["hurt_timer"] = 20
                                if sound_hit: sound_hit.play()
                                create_particles(ex["x"] + 60, ex["y"] + 60, (255, 50, 50), 20)

                if player_hp > 0:
                    velocity_y += 0.8; player_y += velocity_y
                    if player_y >= 430: player_y = 430; velocity_y = 0; is_jumping = False

                if enemy_hp > 0 and player_hp > 0 and enemy_hurt_timer <= 0:
                    distance = abs(player_x - enemy_x)
                    speed_mult = 1.5 if game_mode == "SURVIVAL" else 1.0
                    if distance > 90: 
                        if player_x < enemy_x: enemy_x -= 2 * speed_mult; enemy_facing_right = False
                        else: enemy_x += 2 * speed_mult; enemy_facing_right = True
                    elif enemy_attack_cooldown <= 0:
                        enemy_is_punching = True; enemy_punch_timer = 15; enemy_has_hit = False; enemy_attack_cooldown = 60 
                    if enemy_attack_cooldown > 0: enemy_attack_cooldown -= 1

                if game_mode == "SURVIVAL":
                    for ex in extra_enemies[:]:
                        if ex["hp"] > 0 and player_hp > 0 and ex["hurt_timer"] <= 0:
                            dist = abs(player_x - ex["x"])
                            if dist > 90:
                                if player_x < ex["x"]: ex["x"] -= 2; ex["facing_right"] = False
                                else: ex["x"] += 2; ex["facing_right"] = True
                            elif ex["attack_cd"] <= 0:
                                ex["is_punching"] = True; ex["punch_timer"] = 15; ex["has_hit"] = False; ex["attack_cd"] = random.randint(40, 70)
                            if ex["attack_cd"] > 0: ex["attack_cd"] -= 1
                            
                        if ex["is_punching"] and player_hp > 0:
                            ex["punch_timer"] -= 1
                            if ex["facing_right"]: ex_p_rect = pygame.Rect(ex["x"] + 60, ex["y"] + 20, 70, 50)
                            else: ex_p_rect = pygame.Rect(ex["x"] - 50, ex["y"] + 20, 70, 50)
                            if ex_p_rect.colliderect(pygame.Rect(player_x, player_y, 120, 120)) and not ex["has_hit"]:
                                ex["has_hit"] = True
                                if random.random() < 0.15:
                                    damage_texts.append({"x": player_x + 50, "y": player_y - 20, "timer": 40, "value": "MISS", "is_miss": True})
                                else:
                                    player_hp -= 10
                                    if sound_hurt: sound_hurt.play() 
                                    red_flash_timer = 10; create_particles(player_x + 60, player_y + 60, (255, 50, 50), 15)
                                    damage_texts.append({"x": player_x + 50, "y": player_y - 20, "timer": 40, "value": 10})
                            if ex["punch_timer"] <= 0: ex["is_punching"] = False

                for p in projectiles[:]:
                    p["x"] += 12 * p["dir"]
                    if p["x"] < -100 or p["x"] > 900: projectiles.remove(p); continue
                    if p["owner"] == "player":
                        if pygame.Rect(p["x"], p["y"], 60, 40).colliderect(pygame.Rect(enemy_x, enemy_y, 120 * enemy_scale, 120 * enemy_scale)):
                            projectiles.remove(p); enemy_hp -= 50; enemy_hurt_timer = 20
                            if sound_hit: sound_hit.play()
                            create_particles(enemy_x + 60, enemy_y + 60, (255, 200, 0), 20)

                if is_punching and player_hp > 0:
                    punch_timer -= 1
                    if facing_right: punch_rect = pygame.Rect(player_x + 60, player_y + 20, 70, 50)
                    else: punch_rect = pygame.Rect(player_x - 50, player_y + 20, 70, 50)

                    if punch_rect.colliderect(pygame.Rect(enemy_x, enemy_y, 120 * enemy_scale, 120 * enemy_scale)) and not has_hit and enemy_hp > 0:
                        has_hit = True; player_mp = min(100, player_mp + 15)
                        is_crit = random.random() < 0.2; dmg = 20 if is_crit else 10
                        enemy_hp -= dmg; enemy_hurt_timer = 15
                        if sound_hit: sound_hit.play()
                        create_particles(enemy_x + 60, enemy_y + 60, (255,255,0) if is_crit else (255,100,100), 25 if is_crit else 15)
                        combo_count += 1; combo_timer = 60
                        damage_texts.append({"x": enemy_x + 50, "y": enemy_y - 20, "timer": 40, "value": f"暴击-{dmg}" if is_crit else dmg, "is_crit": is_crit})
                    
                    for ex in extra_enemies[:]:
                        if punch_rect.colliderect(pygame.Rect(ex["x"], ex["y"], 120, 120)) and not has_hit and ex["hp"] > 0:
                            has_hit = True; is_crit = random.random() < 0.2; dmg = 20 if is_crit else 10
                            ex["hp"] -= dmg; ex["hurt_timer"] = 15
                            if sound_hit: sound_hit.play()
                            create_particles(ex["x"] + 60, ex["y"] + 60, (255,255,0) if is_crit else (255,100,100), 25 if is_crit else 15)
                            damage_texts.append({"x": ex["x"] + 50, "y": ex["y"] - 20, "timer": 40, "value": dmg, "is_crit": is_crit})
                    if punch_timer <= 0: is_punching = False

                if enemy_is_punching and enemy_hp > 0:
                    enemy_punch_timer -= 1
                    if enemy_facing_right: e_punch_rect = pygame.Rect(enemy_x + 60, enemy_y + 20, 70, 50)
                    else: e_punch_rect = pygame.Rect(enemy_x - 50, enemy_y + 20, 70, 50)
                    if e_punch_rect.colliderect(pygame.Rect(player_x, player_y, 120, 120)) and not enemy_has_hit and player_hp > 0:
                        enemy_has_hit = True
                        if random.random() < 0.15:
                            damage_texts.append({"x": player_x + 50, "y": player_y - 20, "timer": 40, "value": "MISS", "is_miss": True})
                        else:
                            player_hp -= 10; player_hp = max(0, player_hp)
                            if sound_hurt: sound_hurt.play() 
                            screen_shake = 8; hit_stop = 3; player_hurt_timer = 15 
                            if enemy_facing_right: player_x += 30; player_x = min(680, player_x)
                            else: player_x -= 30; player_x = max(0, player_x)
                            red_flash_timer = 10; create_particles(player_x + 60, player_y + 60, (255, 50, 50), 15)
                            damage_texts.append({"x": player_x + 50, "y": player_y - 20, "timer": 40, "value": 10})
                    if enemy_punch_timer <= 0: enemy_is_punching = False

                if combo_timer > 0: combo_timer -= 1
                else: combo_count = 0

                for ex in extra_enemies[:]:
                    if ex["hp"] <= 0:
                        extra_enemies.remove(ex)
                        if random.random() < 0.5: heal_packs.append({"x": ex["x"], "y": 520, "timer": 300})

                if player_hp <= 0: game_state = "GAMEOVER"; player_won = False
                elif enemy_hp <= 0:
                    if game_mode == "NORMAL": game_state = "GAMEOVER"; player_won = True
                    elif game_mode == "SURVIVAL":
                        wave_count += 1; player_hp = min(player_max_hp, player_hp + 20)
                        enemy_hp = enemy_max_hp + (wave_count * 20); enemy_max_hp = enemy_hp
                        enemy_x = 700 if random.random() > 0.5 else 0
                        spawn_extra_enemy()
                    elif game_mode == "ARCADE":
                        if stage_count < 3: game_state = "STAGE_CLEAR"
                        else: game_state = "GAMEOVER"; player_won = True

    # ---------------- 画面绘制区 ----------------
    offset_x = random.randint(-screen_shake, screen_shake) if screen_shake > 0 else 0
    offset_y = random.randint(-screen_shake, screen_shake) if screen_shake > 0 else 0
    if screen_shake > 0: screen_shake -= 1
    if enemy_hurt_timer > 0: enemy_hurt_timer -= 1
    if player_hurt_timer > 0: player_hurt_timer -= 1
    if red_flash_timer > 0: red_flash_timer -= 1

    if game_state in ["MENU", "SKIN"]:
        if bg_menu: screen.blit(bg_menu, (0 + offset_x, 0 + offset_y))
        else: screen.fill((10, 10, 30))
    else:
        if bg_fight: screen.blit(bg_fight, (0 + offset_x, 0 + offset_y))
        else: screen.fill((10, 10, 30)) 
    
    pygame.draw.line(screen, (100, 100, 100), (0 + offset_x, 550 + offset_y), (800 + offset_x, 550 + offset_y), 3)

    for hp_pack in heal_packs:
        pygame.draw.rect(screen, (0, 255, 0), (hp_pack["x"], hp_pack["y"], 40, 30))
        pygame.draw.rect(screen, (255, 255, 255), (hp_pack["x"]+15, hp_pack["y"]+5, 10, 20))
        pygame.draw.rect(screen, (255, 255, 255), (hp_pack["x"]+5, hp_pack["y"]+10, 30, 10))

    for ex in extra_enemies:
        if ex["hp"] > 0:
            ex_hero = heroes[ex["choice"]]
            ex_img = ex_hero['punch'] if ex["is_punching"] else ex_hero['idle']
            if not ex["facing_right"]: ex_img = pygame.transform.flip(ex_img, True, False)
            screen.blit(ex_img, (ex["x"] + offset_x, ex["y"] + offset_y))
            pygame.draw.rect(screen, (255,0,0), (ex["x"]+10, ex["y"]-15, 100, 10))
            pygame.draw.rect(screen, (255,100,0), (ex["x"]+10, ex["y"]-15, 100 * (ex["hp"]/100), 10))
        else:
            dead_img = pygame.transform.rotate(heroes[ex["choice"]]['idle'], 90)
            dead_img.fill((100, 100, 100, 255), special_flags=pygame.BLEND_RGBA_MULT)
            screen.blit(dead_img, (ex["x"] + offset_x, ex["y"] + offset_y + 40))

    for p in projectiles:
        color = (255, 200, 0) if p["owner"] == "player" else (50, 150, 255)
        pygame.draw.circle(screen, color, (int(p["x"] + 30), int(p["y"] + 20)), 30)
        pygame.draw.circle(screen, (255, 255, 255), (int(p["x"] + 30), int(p["y"] + 20)), 15)

    if lightning_timer > 0:
        if lightning_timer > 20:
            pygame.draw.circle(screen, (255, 50, 50), (int(lightning_x + 60), 550), 60, 3)
        else:
            start_x = lightning_x + 60
            points = [(start_x, 0), (start_x-20, 150), (start_x+20, 300), (start_x-10, 450), (start_x, 550)]
            pygame.draw.lines(screen, (255, 255, 0), False, points, 8)

    for pt in particles[:]:
        pt["x"] += pt["vx"]; pt["y"] += pt["vy"]; pt["vy"] += 0.8; pt["timer"] -= 1
        if pt["timer"] > 0: pygame.draw.rect(screen, pt["color"], (pt["x"], pt["y"], 6, 6))
        else: particles.remove(pt)

    for text in damage_texts:
        text["y"] -= 2.5 if text.get("is_crit") else (2.0 if text.get("is_big") else 1.5)
        text["timer"] -= 1
        if text["timer"] > 0:
            alpha = min(255, text["timer"] * 6)
            if text.get("is_heal"): dmg_surface = font_big_damage.render(str(text['value']), True, (0, 255, 0))
            elif text.get("is_miss"): dmg_surface = font_damage.render(str(text['value']), True, (200, 200, 200))
            elif text.get("is_crit"): dmg_surface = font_big_damage.render(str(text['value']), True, (255, 50, 50))
            elif text.get("is_big"): dmg_surface = font_big_damage.render(f"-{text['value']}", True, (255, 215, 0))
            else: dmg_surface = font_damage.render(f"-{text['value']}", True, (255, 50, 50))
            
            dmg_surface.set_alpha(alpha)
            screen.blit(dmg_surface, (text["x"], text["y"]))
    damage_texts = [t for t in damage_texts if t["timer"] > 0]

    if game_state == "MENU":
        menu_bg = pygame.Surface((800, 600), pygame.SRCALPHA)
        menu_bg.fill((0, 0, 0, 100))
        screen.blit(menu_bg, (0, 0))
        title_text = font_large.render("英雄大乱斗", True, (255, 200, 0))
        screen.blit(title_text, (400 - title_text.get_width()//2, 100))
        options = ["经典对战", "闯关模式 (共3关)", "无尽生存", "角色装扮与选择"]
        for i, opt in enumerate(options):
            color = (255, 255, 0) if i == menu_selection else (255, 255, 255)
            text_str = f"> {opt} <" if i == menu_selection else opt
            opt_text = font_medium.render(text_str, True, color)
            screen.blit(opt_text, (400 - opt_text.get_width()//2, 220 + i * 50))
            
        current_hero_text = font_small.render(f"当前出战英雄：{heroes[player_choice]['name']}", True, (200, 200, 200))
        screen.blit(current_hero_text, (400 - current_hero_text.get_width()//2, 500))

    elif game_state == "SKIN":
        skin_bg = pygame.Surface((800, 600), pygame.SRCALPHA)
        skin_bg.fill((0, 0, 0, 150))
        screen.blit(skin_bg, (0, 0))
        select_title = font_medium.render("W键换装扮，A/D选角色，回车确认出战", True, (255, 255, 255))
        screen.blit(select_title, (400 - select_title.get_width()//2, 100))
        
        current_skins = [heroes[0]['skin'], heroes[1]['skin'], heroes[2]['skin']]
        screen.blit(current_skins[0], (160, 220))
        screen.blit(current_skins[1], (340, 220))
        screen.blit(current_skins[2], (520, 220))
        
        name1 = font_small.render(heroes[0]["name"], True, (255, 255, 255))
        name2 = font_small.render(heroes[1]["name"], True, (255, 255, 255))
        name3 = font_small.render(heroes[2]["name"], True, (255, 255, 255))
        screen.blit(name1, (200, 340))
        screen.blit(name2, (380, 340))
        screen.blit(name3, (560, 340))
        
        pygame.draw.rect(screen, (255, 255, 255), (140 + skin_selection * 180, 200, 160, 160), 3)
        
        status_str = "当前装扮：已穿上" if is_using_skin else "当前装扮：默认外观"
        status_color = (0, 255, 0) if is_using_skin else (200, 200, 200)
        status_text = font_medium.render(status_str, True, status_color)
        screen.blit(status_text, (400 - status_text.get_width()//2, 400))

        hint_text = font_small.render("回车键 = 确认出战 | Esc键 = 返回", True, (200, 200, 200))
        screen.blit(hint_text, (400 - hint_text.get_width()//2, 500))

    elif game_state in ["PLAYING", "STAGE_CLEAR", "GAMEOVER", "PAUSED"]:
        pygame.draw.rect(screen, (255, 0, 0), (50, 50, 200, 20))
        if player_hp > 0: pygame.draw.rect(screen, (0, 255, 0), (50, 50, 200 * (player_hp / player_max_hp), 20))
        p_hp_text = font_small.render(f"HP: {player_hp}", True, (255, 255, 255))
        screen.blit(p_hp_text, (50, 20)) 

        pygame.draw.rect(screen, (0, 0, 150), (50, 80, 200, 10)) 
        if player_mp > 0: pygame.draw.rect(screen, (0, 200, 255), (50, 80, 200 * (player_mp / 100), 10))
        if player_mp >= 50:
            mp_text = font_small.render("K:必杀技就绪!", True, (0, 255, 255))
            screen.blit(mp_text, (260, 75))

        enemy_hp_color = (0, 255, 0)
        if enemy_hp < enemy_max_hp * 0.3: enemy_hp_color = (255, 50, 50)
        pygame.draw.rect(screen, (255, 0, 0), (550, 50, 200, 20))
        if enemy_hp > 0: pygame.draw.rect(screen, enemy_hp_color, (550, 50, 200 * (enemy_hp / enemy_max_hp), 20))
        
        if game_mode == "SURVIVAL":
            wave_text = font_medium.render(f"第 {wave_count} 波", True, (255, 100, 0))
            screen.blit(wave_text, (400 - wave_text.get_width()//2, 20))
        elif game_mode == "ARCADE":
            stage_text = font_medium.render(f"第 {stage_count} 关", True, (255, 100, 0))
            screen.blit(stage_text, (400 - stage_text.get_width()//2, 20))

        if combo_count > 1 and combo_timer > 0:
            combo_text = font_large.render(f"{combo_count} Hit!", True, (255, 200, 0))
            screen.blit(combo_text, (400 - combo_text.get_width()//2, 150))

        enemy_hero = heroes[enemy_choice]
        player_hero = heroes[player_choice]
        is_gameover = (game_state == "GAMEOVER")
        
        actual_enemy_x = enemy_x; actual_enemy_y = enemy_y
        if is_gameover and not player_won: 
            actual_enemy_x = 340
            enemy_jump_offset -= 10
            if enemy_jump_offset < -50: enemy_jump_offset = 0
            actual_enemy_y = enemy_y + enemy_jump_offset
        actual_player_x = player_x; actual_player_y = player_y
        if is_gameover and player_won: 
            actual_player_x = 340
            player_jump_offset -= 10
            if player_jump_offset < -50: player_jump_offset = 0
            actual_player_y = player_y + player_jump_offset

        taunt_y_offset = math.sin(pygame.time.get_ticks() * 0.05) * 15 if is_taunting else 0

        if player_hp > 0:
            if player_hurt_timer > 0: current_player_img = player_hero['hurt_skin'] if is_using_skin else player_hero['hurt']
            elif is_punching: current_player_img = player_hero['punch_skin'] if is_using_skin else player_hero['punch']
            else: current_player_img = player_hero['skin'] if is_using_skin else player_hero['idle']
                
            p_tint = current_player_img.copy()
            if not facing_right: p_tint = pygame.transform.flip(p_tint, True, False)
            screen.blit(p_tint, (actual_player_x + offset_x, actual_player_y + offset_y + taunt_y_offset))
            if is_taunting:
                taunt_text = font_taunt.render("菜！", True, (255, 50, 50))
                screen.blit(taunt_text, (actual_player_x + 30, actual_player_y - 60 + offset_y))
        else:
            if is_gameover and player_won: 
                current_player_img = player_hero['skin'] if is_using_skin else player_hero['idle']
                if not facing_right: current_player_img = pygame.transform.flip(current_player_img, True, False)
                screen.blit(current_player_img, (actual_player_x + offset_x, actual_player_y + offset_y))
            else: 
                dead_img = pygame.transform.rotate(player_hero['idle'], -90)
                dead_img.fill((100, 100, 100, 255), special_flags=pygame.BLEND_RGBA_MULT) 
                screen.blit(dead_img, (actual_player_x + offset_x, actual_player_y + offset_y + 40))

        if enemy_hp > 0:
            if enemy_hurt_timer > 0: current_enemy_img = enemy_hero['hurt']
            elif enemy_is_punching: current_enemy_img = enemy_hero['punch']
            else: current_enemy_img = enemy_hero['idle']
            e_tint = current_enemy_img.copy()
            if enemy_scale != 1.0:
                new_w = int(120 * enemy_scale); new_h = int(120 * enemy_scale)
                e_tint = pygame.transform.scale(e_tint, (new_w, new_h))
            if not enemy_facing_right: e_tint = pygame.transform.flip(e_tint, True, False)
            screen.blit(e_tint, (actual_enemy_x + offset_x, actual_enemy_y + offset_y - (new_h - 120) if enemy_scale != 1.0 else actual_enemy_y + offset_y))
        else:
            if is_gameover and not player_won: 
                current_enemy_img = enemy_hero['idle']
                if not enemy_facing_right: current_enemy_img = pygame.transform.flip(current_enemy_img, True, False)
                screen.blit(current_enemy_img, (actual_enemy_x + offset_x, actual_enemy_y + offset_y))
            else: 
                dead_img = pygame.transform.rotate(enemy_hero['idle'], 90)
                dead_img.fill((100, 100, 100, 255), special_flags=pygame.BLEND_RGBA_MULT)
                screen.blit(dead_img, (actual_enemy_x + offset_x, actual_enemy_y + offset_y + 40))

        if red_flash_timer > 0:
            flash_surface = pygame.Surface((800, 600), pygame.SRCALPHA)
            pygame.draw.rect(flash_surface, (255, 0, 0, 100), (0, 0, 800, 600), 40)
            screen.blit(flash_surface, (0, 0))

        if game_state == "PLAYING" and not is_fighting:
            cd_str = "3" if countdown_timer > 120 else ("2" if countdown_timer > 60 else ("1" if countdown_timer > 0 else "FIGHT!"))
            cd_text = font_countdown.render(cd_str, True, (255, 50, 50))
            screen.blit(cd_text, (400 - cd_text.get_width()//2, 200))

        # 【新增】暂停界面绘制
        if game_state == "PAUSED":
            overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            pause_text = font_win.render("PAUSED", True, (255, 255, 255))
            screen.blit(pause_text, (400 - pause_text.get_width()//2, 180))
            msg1 = font_medium.render("按 回车键 继续游戏", True, (0, 255, 0))
            screen.blit(msg1, (400 - msg1.get_width()//2, 320))
            msg2 = font_medium.render("按 M 键 返回主菜单", True, (255, 100, 100))
            screen.blit(msg2, (400 - msg2.get_width()//2, 380))

        if game_state == "STAGE_CLEAR":
            overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            clear_text = font_win.render(f"STAGE {stage_count} CLEAR!", True, (0, 255, 255))
            screen.blit(clear_text, (400 - clear_text.get_width()//2, 180))
            msg1 = font_medium.render("打得好！按 回车键 进入下一关", True, (255, 255, 255))
            screen.blit(msg1, (400 - msg1.get_width()//2, 300))

        if game_state == "GAMEOVER":
            overlay = pygame.Surface((800, 600), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            screen.blit(overlay, (0, 0))
            if player_won:
                win_text = font_win.render("恭喜通关！", True, (255, 215, 0)) if game_mode == "ARCADE" else font_win.render("YOU WIN!", True, (255, 215, 0))
                screen.blit(win_text, (400 - win_text.get_width()//2, 180))
                msg1 = font_medium.render("玩得不错！", True, (0, 255, 0))
                screen.blit(msg1, (400 - msg1.get_width()//2, 300))
            else:
                lose_text = font_win.render("YOU LOSE...", True, (255, 0, 0))
                screen.blit(lose_text, (400 - lose_text.get_width()//2, 180))
                msg1 = font_medium.render(f"你坚持到了第 {wave_count} 波！" if game_mode == "SURVIVAL" else "玩得真菜！", True, (255, 200, 0) if game_mode=="SURVIVAL" else (150, 150, 150))
                screen.blit(msg1, (400 - msg1.get_width()//2, 300))

            r_text = font_medium.render("按 回车键 重新挑战", True, (255, 255, 255))
            screen.blit(r_text, (400 - r_text.get_width()//2, 400))
            m_text = font_medium.render("按 Esc键 返回菜单", True, (200, 200, 200))
            screen.blit(m_text, (400 - m_text.get_width()//2, 460))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()