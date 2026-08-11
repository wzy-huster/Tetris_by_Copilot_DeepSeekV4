# -*- coding: utf-8 -*-
"""
俄罗斯方块（Tetromino）定义：7 种经典方块、旋转逻辑。
"""
import random

from constants import TETRIS_COLORS

# 7 种方块的基础形状（矩阵表示，1 = 有方块）
SHAPES = {
    "I": [
        [0, 0, 0, 0],
        [1, 1, 1, 1],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ],
    "O": [
        [1, 1],
        [1, 1],
    ],
    "T": [
        [0, 1, 0],
        [1, 1, 1],
        [0, 0, 0],
    ],
    "S": [
        [0, 1, 1],
        [1, 1, 0],
        [0, 0, 0],
    ],
    "Z": [
        [1, 1, 0],
        [0, 1, 1],
        [0, 0, 0],
    ],
    "J": [
        [1, 0, 0],
        [1, 1, 1],
        [0, 0, 0],
    ],
    "L": [
        [0, 0, 1],
        [1, 1, 1],
        [0, 0, 0],
    ],
}


def rotate_counter_clockwise(shape):
    """
    将形状矩阵逆时针旋转 90°。
    实现：转置后反转行顺序。
    """
    return [list(row) for row in zip(*shape)][::-1]


class Tetromino:
    """单个下落中的方块"""

    def __init__(self, kind=None):
        if kind is None:
            kind = random.choice(list(SHAPES.keys()))
        self.kind = kind
        self.shape = [row[:] for row in SHAPES[kind]]
        self.color = TETRIS_COLORS[kind]
        self.x = 0
        self.y = 0

    def reset_position(self, board_width):
        """把方块放到棋盘顶部的初始位置"""
        self.x = board_width // 2 - len(self.shape[0]) // 2
        self.y = 0

    def rotated(self):
        """返回逆时针旋转 90° 后的新形状（不改动自身）"""
        return rotate_counter_clockwise(self.shape)

    def apply_rotation(self):
        """原地应用旋转"""
        self.shape = self.rotated()

    def width(self):
        return len(self.shape[0])

    def height(self):
        return len(self.shape)
