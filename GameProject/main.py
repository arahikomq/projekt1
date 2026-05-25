import pygame
import random
import sys
import math
import time

pygame.init()



WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))

player_img = pygame.image.load("img/Person.png").convert_alpha()
player_img = pygame.transform.scale(player_img, (40, 40))

enemy_img = pygame.image.load("img/enemy.png").convert_alpha()
enemy_img = pygame.transform.scale(enemy_img, (40, 40))

coin_img = pygame.image.load("img/coin.png").convert_alpha()
coin_img = pygame.transform.scale(coin_img, (30, 15))
coin_img = pygame.transform.rotate(coin_img, -90)

facing_right = True

WHITE = (255, 255, 255)
BLUE = (50, 150, 255)
RED = (200, 50, 50)
YELLOW = (255, 215, 0)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)

max_hp = 3
weapon_level = 0
total_coins = 0

HP_COST = 5
WEAPON_COST = 8

last_shot = 0
shoot_cooldown = 0.4

def reset_game():
    player = pygame.Rect(400, 300, 40, 40)
    enemies = [pygame.Rect(random.randint(0, 760), random.randint(0, 560), 40, 40) for _ in range(4)]
    coins = [pygame.Rect(random.randint(0, 780), random.randint(0, 580), 20, 20) for _ in range(5)]
    bullets = []
    return player, enemies, coins, bullets

player, enemies, coins, bullets = reset_game()
hp = max_hp
score = 0
speed = 5
direction = (1, 0)

game_over = False

btn_hp = pygame.Rect(280, 200, 240, 50)
btn_weapon = pygame.Rect(280, 270, 240, 50)
btn_restart = pygame.Rect(280, 340, 240, 50)

def get_nearest_enemy(player, enemies):
    return min(enemies, key=lambda e: math.hypot(e.x - player.x, e.y - player.y))

while True:
    screen.fill(WHITE)
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if game_over and event.type == pygame.MOUSEBUTTONDOWN:
            if btn_hp.collidepoint(mouse_pos) and total_coins >= HP_COST:
                total_coins -= HP_COST
                max_hp += 1

            if btn_weapon.collidepoint(mouse_pos) and total_coins >= WEAPON_COST:
                total_coins -= WEAPON_COST
                weapon_level += 1
                shoot_cooldown -= weapon_level/50

            if btn_restart.collidepoint(mouse_pos):
                player, enemies, coins, bullets = reset_game()
                hp = max_hp
                score = 0
                game_over = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and weapon_level > 0:
                now = time.time()
                if now - last_shot >= shoot_cooldown:
                    last_shot = now

                    if weapon_level >= 2:
                        target = get_nearest_enemy(player, enemies)
                        dx = target.x - player.x
                        dy = target.y - player.y
                        dist = math.hypot(dx, dy)
                        dx, dy = dx / dist, dy / dist
                        bullets.append({"rect": pygame.Rect(player.x, player.y, 10, 10), "dir": (dx, dy)})
                    else:
                        bullets.append({"rect": pygame.Rect(player.x, player.y, 10, 10), "dir": direction})

    if not game_over:
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            player.x -= speed
            direction = (-1, 0)
            facing_right = False
        if keys[pygame.K_RIGHT]:
            player.x += speed
            direction = (1, 0)
            facing_right = True
        if keys[pygame.K_UP]:
            player.y -= speed
            direction = (0, -1)
        if keys[pygame.K_DOWN]:
            player.y += speed
            direction = (0, 1)

        player.x = max(0, min(player.x, WIDTH - player.width))
        player.y = max(0, min(player.y, HEIGHT - player.height))

        for enemy in enemies:
            if enemy.x < player.x:
                enemy.x += 2
            if enemy.x > player.x:
                enemy.x -= 2
            if enemy.y < player.y:
                enemy.y += 2
            if enemy.y > player.y:
                enemy.y -= 2

        for i in range(len(enemies)):
            for j in range(i + 1, len(enemies)):
                dx = enemies[i].x - enemies[j].x
                dy = enemies[i].y - enemies[j].y
                dist = math.hypot(dx, dy)

                if dist < 40 and dist != 0:
                    push = (40 - dist) / 2
                    dx /= dist
                    dy /= dist
                    enemies[i].x += dx * push
                    enemies[i].y += dy * push
                    enemies[j].x -= dx * push
                    enemies[j].y -= dy * push

        for enemy in enemies:
            if player.colliderect(enemy):
                hp -= 1
                enemy.x = random.randint(0, 760)
                enemy.y = random.randint(0, 560)

        for coin in coins[:]:
            if player.colliderect(coin):
                coins.remove(coin)
                coins.append(pygame.Rect(random.randint(0, 780), random.randint(0, 580), 20, 20))
                score += 1
                total_coins += 1

        for bullet in bullets[:]:
            bullet["rect"].x += bullet["dir"][0] * 10
            bullet["rect"].y += bullet["dir"][1] * 10

            if bullet["rect"].x < 0 or bullet["rect"].x > WIDTH or bullet["rect"].y < 0 or bullet["rect"].y > HEIGHT:
                bullets.remove(bullet)
                continue

            for enemy in enemies:
                if bullet["rect"].colliderect(enemy):
                    if bullet in bullets:
                        bullets.remove(bullet)

                    score += 2
                    total_coins += 2

                    enemy.x = random.randint(0, 760)
                    enemy.y = random.randint(0, 560)

        if hp <= 0:
            game_over = True

    current_player = player_img

    if not facing_right:
        current_player = pygame.transform.flip(player_img, True, False) # pracuje ale tego napewno nie widać (Nie chce zamieniać png)

    screen.blit(current_player, player)

    for enemy in enemies:

        if enemy.x < player.x:
            img = enemy_img
        else:
            img = pygame.transform.flip(enemy_img, True, False) # pracuje ale tego napewno nie widać (Nie chce zamieniać png)

        screen.blit(img, enemy)

    for coin in coins:
        screen.blit(coin_img, coin)

    for bullet in bullets:
        pygame.draw.rect(screen, BLUE, bullet["rect"])

    screen.blit(font.render(f"HP: {hp}", True, BLACK), (10, 10))
    screen.blit(font.render(f"Coins: {score}", True, BLACK), (10, 40))
    screen.blit(font.render(f"Money: {total_coins}", True, BLACK), (10, 70))

    if game_over:
        pygame.draw.rect(screen, GRAY, btn_hp)
        pygame.draw.rect(screen, GRAY, btn_weapon)
        pygame.draw.rect(screen, GRAY, btn_restart)

        screen.blit(font.render(f"HP +1 ({HP_COST})", True, BLACK), (btn_hp.x + 50, btn_hp.y + 10))
        screen.blit(font.render(f"Weapon ({WEAPON_COST})", True, BLACK), (btn_weapon.x + 40, btn_weapon.y + 10))
        screen.blit(font.render("Restart", True, BLACK), (btn_restart.x + 70, btn_restart.y + 10))

    pygame.display.update()
    clock.tick(60)