"""
Генератор локальных графических ресурсов для игры «Астероиды».
Создает папку assets и сохраняет спрайты с точными размерами оригинала.
"""

import os
import math
import random
import pygame


def generate_assets(assets_dir="assets"):
    """Генерирует все необходимые PNG-изображения, если они еще не созданы."""
    os.makedirs(assets_dir, exist_ok=True)
    pygame.init()

    # 1. Фон космоса (800x600)
    nebula_path = os.path.join(assets_dir, "nebula.png")
    if not os.path.exists(nebula_path):
        surf = pygame.Surface((800, 600))
        surf.fill((8, 10, 26))
        random.seed(42)
        for _ in range(180):
            x, y = random.randint(0, 800), random.randint(0, 600)
            r = random.choice([1, 1, 2])
            color = random.choice([(255, 255, 255), (180, 210, 255), (255, 240, 200)])
            pygame.draw.circle(surf, color, (x, y), r)
        # Туманность
        glow = pygame.Surface((800, 600), pygame.SRCALPHA)
        pygame.draw.circle(glow, (30, 60, 140, 35), (250, 200), 220)
        pygame.draw.circle(glow, (90, 30, 120, 30), (580, 400), 250)
        surf.blit(glow, (0, 0))
        pygame.image.save(surf, nebula_path)

    # 2. Движущийся слой космической пыли и мелких камней (640x480)
    debris_path = os.path.join(assets_dir, "debris.png")
    if not os.path.exists(debris_path):
        surf = pygame.Surface((640, 480), pygame.SRCALPHA)
        random.seed(99)
        for _ in range(45):
            x, y = random.randint(10, 630), random.randint(10, 470)
            r = random.randint(2, 5)
            pygame.draw.circle(surf, (100, 130, 180, 110), (x, y), r)
        pygame.image.save(surf, debris_path)

    # 3. Корабль: два кадра 90x90 в одном файле (180x90)
    ship_path = os.path.join(assets_dir, "double_ship.png")
    if not os.path.exists(ship_path):
        surf = pygame.Surface((180, 90), pygame.SRCALPHA)
        for i in range(2):
            ox = i * 90
            # Пламя двигателя на втором кадре
            if i == 1:
                flame = [(ox + 22, 36), (ox + 4, 45), (ox + 22, 54)]
                pygame.draw.polygon(surf, (255, 140, 0), flame)
                inner_flame = [(ox + 22, 40), (ox + 11, 45), (ox + 22, 50)]
                pygame.draw.polygon(surf, (255, 240, 80), inner_flame)
            # Корпус корабля (смотрит вправо, угол 0)
            hull = [(ox + 78, 45), (ox + 20, 20), (ox + 32, 45), (ox + 20, 70)]
            pygame.draw.polygon(surf, (210, 225, 245), hull)
            pygame.draw.polygon(surf, (80, 150, 255), hull, 3)
            # Кабина
            pygame.draw.ellipse(surf, (40, 200, 255), (ox + 42, 38, 18, 14))
        pygame.image.save(surf, ship_path)

    # 4. Астероид (90x90)
    asteroid_path = os.path.join(assets_dir, "asteroid.png")
    if not os.path.exists(asteroid_path):
        surf = pygame.Surface((90, 90), pygame.SRCALPHA)
        random.seed(7)
        points = []
        for deg in range(0, 360, 24):
            rad = math.radians(deg)
            dist_r = random.randint(33, 41)
            points.append((45 + dist_r * math.cos(rad), 45 + dist_r * math.sin(rad)))
        pygame.draw.polygon(surf, (115, 125, 145), points)
        pygame.draw.polygon(surf, (170, 185, 210), points, 3)
        # Кратеры
        pygame.draw.circle(surf, (85, 95, 115), (34, 36), 8)
        pygame.draw.circle(surf, (85, 95, 115), (56, 52), 10)
        pygame.draw.circle(surf, (85, 95, 115), (48, 28), 5)
        pygame.image.save(surf, asteroid_path)

    # 5. Ракета (10x10)
    missile_path = os.path.join(assets_dir, "missile.png")
    if not os.path.exists(missile_path):
        surf = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(surf, (255, 80, 50), (5, 5), 5)
        pygame.draw.circle(surf, (255, 240, 150), (5, 5), 2)
        pygame.image.save(surf, missile_path)

    # 6. Тайловая анимация взрыва: 24 кадра по 128x128 (3072x128)
    explosion_path = os.path.join(assets_dir, "explosion.png")
    if not os.path.exists(explosion_path):
        surf = pygame.Surface((128 * 24, 128), pygame.SRCALPHA)
        for frame in range(24):
            cx = frame * 128 + 64
            cy = 64
            progress = frame / 23.0
            radius = int(12 + progress * 48)
            alpha = int(255 * (1 - progress * 0.85))
            pygame.draw.circle(surf, (255, 100, 20, alpha), (cx, cy), radius)
            if frame < 18:
                inner_r = max(2, int(radius * 0.6))
                pygame.draw.circle(surf, (255, 230, 90, alpha), (cx, cy), inner_r)
        pygame.image.save(surf, explosion_path)

    # 7. Стартовая заставка (400x300)
    splash_path = os.path.join(assets_dir, "splash.png")
    if not os.path.exists(splash_path):
        surf = pygame.Surface((400, 300), pygame.SRCALPHA)
        pygame.draw.rect(surf, (15, 25, 55, 220), (0, 0, 400, 300), border_radius=20)
        pygame.draw.rect(surf, (0, 210, 255), (0, 0, 400, 300), 4, border_radius=20)
        font_big = pygame.font.SysFont("arial", 46, bold=True)
        font_small = pygame.font.SysFont("arial", 22)
        title = font_big.render("ASTEROIDS", True, (255, 255, 255))
        subtitle = font_small.render("Click here to start", True, (0, 230, 150))
        surf.blit(title, (200 - title.get_width() // 2, 95))
        surf.blit(subtitle, (200 - subtitle.get_width() // 2, 175))
        pygame.image.save(surf, splash_path)
