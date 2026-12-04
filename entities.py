"""
Модуль игровых сущностей.
Определяет поведение корабля, астероидов, ракет и анимации взрывов.
"""

import config
from utils import angle_to_vector, dist


class Ship:
    """Класс космического корабля, управляемого игроком."""

    def __init__(self, pos, vel, angle, image, info, thrust_sound):
        self.pos = [pos[0], pos[1]]
        self.vel = [vel[0], vel[1]]
        self.thrust = False
        self.angle = angle
        self.angle_vel = 0
        self.image = image
        self.image_center = info.get_center()
        self.image_size = info.get_size()
        self.radius = info.get_radius()
        self.thrust_sound = thrust_sound

    def get_position(self):
        return self.pos

    def get_radius(self):
        return self.radius

    def set_thrust(self, on):
        """Включает или выключает маршевый двигатель и его звуковое сопровождение."""
        self.thrust = on
        if self.thrust:
            self.thrust_sound.rewind()
            self.thrust_sound.play()
        else:
            self.thrust_sound.pause()

    def increment_angle_vel(self):
        """Начинает вращение по часовой стрелке."""
        self.angle_vel += config.SHIP_ANGLE_VEL

    def decrement_angle_vel(self):
        """Начинает вращение против часовой стрелки."""
        self.angle_vel -= config.SHIP_ANGLE_VEL

    def reset_position(self):
        """Возвращает неподвижный корабль в центр экрана при потере жизни."""
        self.pos = [config.WIDTH / 2, config.HEIGHT / 2]
        self.vel = [0, 0]
        self.angle = 0

    def shoot(self, missile_image, missile_info, missile_sound):
        """Создает и возвращает новый объект ракеты (Sprite), вылетающей из носа корабля."""
        forward = angle_to_vector(self.angle)
        missile_pos = [
            self.pos[0] + self.radius * forward[0],
            self.pos[1] + self.radius * forward[1]
        ]
        missile_vel = [
            self.vel[0] + config.MISSILE_SPEED_MULT * forward[0],
            self.vel[1] + config.MISSILE_SPEED_MULT * forward[1]
        ]
        return Sprite(missile_pos, missile_vel, self.angle, 0,
                      missile_image, missile_info, missile_sound)

    def draw(self, canvas):
        """Отрисовывает корабль (с пламенем двигателя или без него)."""
        if self.thrust:
            # Сдвигаем центр выборки текстуры на второй кадр спрайт-листа
            center = [self.image_center[0] + self.image_size[0], self.image_center[1]]
        else:
            center = self.image_center

        canvas.draw_image(self.image, center, self.image_size,
                          self.pos, self.image_size, self.angle)

    def update(self):
        """Обновляет угол, скорость и координаты корабля с учетом тороидальности поля."""
        self.angle += self.angle_vel

        # Тороидальное перемещение (выход за границу переносит на противоположную сторону)
        self.pos[0] = (self.pos[0] + self.vel[0]) % config.WIDTH
        self.pos[1] = (self.pos[1] + self.vel[1]) % config.HEIGHT

        # Ускорение при включенном двигателе
        if self.thrust:
            acc = angle_to_vector(self.angle)
            self.vel[0] += acc[0] * config.SHIP_THRUST_ACC
            self.vel[1] += acc[1] * config.SHIP_THRUST_ACC

        # Сопротивление среды (постепенное замедление)
        self.vel[0] *= (1 - config.SHIP_FRICTION)
        self.vel[1] *= (1 - config.SHIP_FRICTION)


class Sprite:
    """Универсальный класс для астероидов, ракет и тайловых анимаций взрыва."""

    def __init__(self, pos, vel, ang, ang_vel, image, info, sound=None):
        self.pos = [pos[0], pos[1]]
        self.vel = [vel[0], vel[1]]
        self.angle = ang
        self.angle_vel = ang_vel
        self.image = image
        self.image_center = info.get_center()
        self.image_size = info.get_size()
        self.radius = info.get_radius()
        self.lifespan = info.get_lifespan()
        self.animated = info.get_animated()
        self.age = 0

        if sound:
            sound.rewind()
            sound.play()

    def get_position(self):
        return self.pos

    def get_radius(self):
        return self.radius

    def collide(self, other_object):
        """Проверяет столкновение текущего объекта с другим (по сумме радиусов)."""
        distance = dist(self.pos, other_object.get_position())
        return distance < (self.radius + other_object.get_radius())

    def draw(self, canvas):
        """Отрисовывает статичный или анимированный (тайловый) спрайт."""
        if self.animated:
            # Выбираем нужный кадр из горизонтальной ленты спрайтов по возрасту объекта
            current_index = (self.age % config.EXPLOSION_DIM)
            center = [
                self.image_center[0] + current_index * self.image_size[0],
                self.image_center[1]
            ]
        else:
            center = self.image_center

        canvas.draw_image(self.image, center, self.image_size,
                          self.pos, self.image_size, self.angle)

    def update(self):
        """Обновляет координаты, вращение и время жизни. Возвращает True, если пора удалить."""
        self.angle += self.angle_vel
        self.pos[0] = (self.pos[0] + self.vel[0]) % config.WIDTH
        self.pos[1] = (self.pos[1] + self.vel[1]) % config.HEIGHT

        self.age += 1
        return self.age >= self.lifespan
