"""
Вспомогательный модуль.
Содержит класс описания изображений и математические функции для тороидального поля.
"""

import math


class ImageInfo:
    """Хранит метаданные спрайта: центр, размер, радиус столкновения и параметры анимации."""

    def __init__(self, center, size, radius=0, lifespan=None, animated=False):
        self.center = center
        self.size = size
        self.radius = radius
        self.lifespan = lifespan if lifespan is not None else float('inf')
        self.animated = animated

    def get_center(self):
        return self.center

    def get_size(self):
        return self.size

    def get_radius(self):
        return self.radius

    def get_lifespan(self):
        return self.lifespan

    def get_animated(self):
        return self.animated


def angle_to_vector(ang):
    """Преобразует угол (в радианах) в единичный вектор направления [cos, sin]."""
    return [math.cos(ang), math.sin(ang)]


def dist(p, q):
    """Вычисляет евклидово расстояние между двумя точками p и q."""
    return math.sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)
