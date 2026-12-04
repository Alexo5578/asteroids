"""
Модуль конфигурации игры «Астероиды» (RiceRocks).
Содержит глобальные параметры механики, размеры экрана и пути к локальным ресурсам.
"""

import os

# Размеры игрового поля
WIDTH = 800
HEIGHT = 600

# Начальные параметры игрока
INITIAL_LIVES = 3
INITIAL_SCORE = 0

# Физика корабля
SHIP_ANGLE_VEL = 0.08
SHIP_THRUST_ACC = 0.15
SHIP_FRICTION = 0.015

# Физика ракет
MISSILE_SPEED_MULT = 6.0
MISSILE_LIFESPAN = 75

# Генерация и физика астероидов
MAX_ASTEROIDS = 12
ASTEROID_SPAWN_INTERVAL = 1000
ASTEROID_MAX_VEL = 1.5
ASTEROID_MAX_ANGLE_VEL = 0.05
SAFE_SPAWN_DIST = 120

# Анимация и фон
DEBRIS_SPEED = 0.3
EXPLOSION_DIM = 24

# Абсолютные пути к локальным графическим ресурсам
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

IMG_NEBULA = os.path.join(ASSETS_DIR, "nebula.png")
IMG_DEBRIS = os.path.join(ASSETS_DIR, "debris.png")
IMG_SPLASH = os.path.join(ASSETS_DIR, "splash.png")
IMG_SHIP = os.path.join(ASSETS_DIR, "double_ship.png")
IMG_MISSILE = os.path.join(ASSETS_DIR, "missile.png")
IMG_ASTEROID = os.path.join(ASSETS_DIR, "asteroid.png")
IMG_EXPLOSION = os.path.join(ASSETS_DIR, "explosion.png")
