"""
Главный исполняемый модуль игры «Астероиды» (RiceRocks).
Отвечает за инициализацию окна, загрузку ресурсов, игровой цикл и обработку событий.
"""

import random
try:
    import simplegui
except ImportError:
    import SimpleGUICS2Pygame.simpleguics2pygame as simplegui

import config
from asset_generator import generate_assets
from utils import ImageInfo, dist
from entities import Ship, Sprite

# Генерация локальных спрайтов перед запуском игры
generate_assets(config.ASSETS_DIR)


class DummySound:
    """Безопасная заглушка для звука, гарантирующая работу без внешних аудиофайлов."""
    def play(self):
        pass

    def pause(self):
        pass

    def rewind(self):
        pass

    def set_volume(self, vol):
        pass


# Глобальные переменные состояния игры
score = config.INITIAL_SCORE
lives = config.INITIAL_LIVES
time = 0
started = False

# Загрузка графики и метаданных спрайтов
nebula_info = ImageInfo([400, 300], [800, 600])
nebula_image = simplegui.load_image(config.IMG_NEBULA)

debris_info = ImageInfo([320, 240], [640, 480])
debris_image = simplegui.load_image(config.IMG_DEBRIS)

splash_info = ImageInfo([200, 150], [400, 300])
splash_image = simplegui.load_image(config.IMG_SPLASH)

ship_info = ImageInfo([45, 45], [90, 90], 35)
ship_image = simplegui.load_image(config.IMG_SHIP)

missile_info = ImageInfo([5, 5], [10, 10], 3, config.MISSILE_LIFESPAN)
missile_image = simplegui.load_image(config.IMG_MISSILE)

asteroid_info = ImageInfo([45, 45], [90, 90], 40)
asteroid_image = simplegui.load_image(config.IMG_ASTEROID)

explosion_info = ImageInfo([64, 64], [128, 128], 17, config.EXPLOSION_DIM, True)
explosion_image = simplegui.load_image(config.IMG_EXPLOSION)

# Инициализация звуковых объектов
soundtrack = DummySound()
missile_sound = DummySound()
ship_thrust_sound = DummySound()
explosion_sound = DummySound()

# Инициализация игровых коллекций и корабля
my_ship = Ship([config.WIDTH / 2, config.HEIGHT / 2], [0, 0], 0,
               ship_image, ship_info, ship_thrust_sound)
rock_group = set()
missile_group = set()
explosion_group = set()


def process_sprite_group(sprite_set, canvas):
    """Обновляет и отрисовывает группу спрайтов, удаляя объекты с истекшим временем жизни."""
    for sprite in set(sprite_set):
        sprite.draw(canvas)
        if sprite.update():
            sprite_set.remove(sprite)


def group_collide(group, other_object):
    """Проверяет столкновение одиночного объекта с группой спрайтов. Создает взрыв."""
    collided = False
    for sprite in set(group):
        if sprite.collide(other_object):
            group.remove(sprite)
            explosion = Sprite(sprite.get_position(), [0, 0], 0, 0,
                               explosion_image, explosion_info, explosion_sound)
            explosion_group.add(explosion)
            collided = True
    return collided


def group_group_collide(rocks, missiles):
    """Проверяет столкновения между всеми ракетами и астероидами. Возвращает число попаданий."""
    hits = 0
    for missile in set(missiles):
        if group_collide(rocks, missile):
            missiles.remove(missile)
            hits += 1
    return hits


def keydown(key):
    """Обработчик нажатия клавиш управления кораблем."""
    if not started:
        return
    if key == simplegui.KEY_MAP['left']:
        my_ship.decrement_angle_vel()
    elif key == simplegui.KEY_MAP['right']:
        my_ship.increment_angle_vel()
    elif key == simplegui.KEY_MAP['up']:
        my_ship.set_thrust(True)
    elif key == simplegui.KEY_MAP['space']:
        missile = my_ship.shoot(missile_image, missile_info, missile_sound)
        missile_group.add(missile)


def keyup(key):
    """Обработчик отпускания клавиш управления кораблем."""
    if not started:
        return
    if key == simplegui.KEY_MAP['left']:
        my_ship.increment_angle_vel()
    elif key == simplegui.KEY_MAP['right']:
        my_ship.decrement_angle_vel()
    elif key == simplegui.KEY_MAP['up']:
        my_ship.set_thrust(False)


def click(pos):
    """Запускает игру только при клике внутри прямоугольника стартовой заставки."""
    global started, lives, score
    center = [config.WIDTH / 2, config.HEIGHT / 2]
    size = splash_info.get_size()
    in_width = (center[0] - size[0] / 2) < pos[0] < (center[0] + size[0] / 2)
    in_height = (center[1] - size[1] / 2) < pos[1] < (center[1] + size[1] / 2)

    if (not started) and in_width and in_height:
        started = True
        lives = config.INITIAL_LIVES
        score = config.INITIAL_SCORE
        my_ship.reset_position()
        soundtrack.rewind()
        soundtrack.play()


def rock_spawner():
    """Таймер генерации новых астероидов в случайных точках экрана."""
    if not started or len(rock_group) >= config.MAX_ASTEROIDS:
        return

    rock_pos = [random.randrange(0, config.WIDTH), random.randrange(0, config.HEIGHT)]
    if dist(rock_pos, my_ship.get_position()) < config.SAFE_SPAWN_DIST:
        return

    rock_vel = [
        random.random() * (config.ASTEROID_MAX_VEL * 2) - config.ASTEROID_MAX_VEL,
        random.random() * (config.ASTEROID_MAX_VEL * 2) - config.ASTEROID_MAX_VEL
    ]
    rock_avel = random.random() * (config.ASTEROID_MAX_ANGLE_VEL * 2) - config.ASTEROID_MAX_ANGLE_VEL

    rock = Sprite(rock_pos, rock_vel, 0, rock_avel, asteroid_image, asteroid_info)
    rock_group.add(rock)


def draw(canvas):
    """Основной цикл отрисовки кадра и обновления игровой логики."""
    global time, started, lives, score

    # 1. Отрисовка неподвижного фона
    canvas.draw_image(nebula_image, nebula_info.get_center(), nebula_info.get_size(),
                      [config.WIDTH / 2, config.HEIGHT / 2], [config.WIDTH, config.HEIGHT])

    # 2. Отрисовка движущегося влево полупрозрачного фона (тайловая прокрутка)
    time += 1
    wtime = (time * config.DEBRIS_SPEED) % config.WIDTH
    center = debris_info.get_center()
    size = debris_info.get_size()

    canvas.draw_image(debris_image, center, size,
                      (wtime - config.WIDTH / 2, config.HEIGHT / 2),
                      (config.WIDTH, config.HEIGHT))
    canvas.draw_image(debris_image, center, size,
                      (wtime + config.WIDTH / 2, config.HEIGHT / 2),
                      (config.WIDTH, config.HEIGHT))

    # 3. Игровой процесс (если игра активна)
    if started:
        my_ship.draw(canvas)
        my_ship.update()

        process_sprite_group(rock_group, canvas)
        process_sprite_group(missile_group, canvas)
        process_sprite_group(explosion_group, canvas)

        # Проверка попаданий ракет в астероиды
        score += group_group_collide(rock_group, missile_group)

        # Проверка столкновения корабля с астероидами
        if group_collide(rock_group, my_ship):
            lives -= 1
            my_ship.reset_position()

        # Проверка окончания игры (Game Over)
        if lives <= 0:
            started = False
            rock_group.clear()
            missile_group.clear()
            explosion_group.clear()
            my_ship.set_thrust(False)
            soundtrack.pause()

    # 4. Отрисовка стартовой заставки (до старта или после Game Over)
    if not started:
        canvas.draw_image(splash_image, splash_info.get_center(), splash_info.get_size(),
                          [config.WIDTH / 2, config.HEIGHT / 2], splash_info.get_size())

    # 5. Отрисовка интерфейса (жизни и очки всегда на экране)
    canvas.draw_text("Lives: " + str(lives), [60, 50], 30, "Lime")
    canvas.draw_text("Score: " + str(score), [630, 50], 30, "Lime")


# Создание окна и регистрация обработчиков событий
frame = simplegui.create_frame("Asteroids", config.WIDTH, config.HEIGHT)
frame.set_keydown_handler(keydown)
frame.set_keyup_handler(keyup)
frame.set_mouseclick_handler(click)
frame.set_draw_handler(draw)

timer = simplegui.create_timer(config.ASTEROID_SPAWN_INTERVAL, rock_spawner)

# Запуск таймера и главного цикла приложения
timer.start()
frame.start()
