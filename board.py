# -*- coding: utf-8 -*-
"""
游戏棋盘：格子存储、碰撞检测、消行。
"""
from constants import ROWS, COLS


class Board:
    def __init__(self, cols=COLS, rows=ROWS):
        self.cols = cols
        self.rows = rows
        # grid[r][c]：0 表示空，非 0 为 RGB 颜色元组
        self.grid = [[0 for _ in range(cols)] for _ in range(rows)]

    def reset(self):
        self.grid = [[0 for _ in range(self.cols)] for _ in range(self.rows)]

    def is_empty(self, r, c):
        if r < 0 or c < 0 or r >= self.rows or c >= self.cols:
            return False
        return self.grid[r][c] == 0

    def is_valid_position(self, shape, x, y):
        """
        判断 shape 位于 (x, y) 时是否合法（不越界、不与其他方块重叠）。
        y 允许为负（方块刚生成时可能在上方）。
        """
        for r, row in enumerate(shape):
            for c, cell in enumerate(row):
                if not cell:
                    continue
                nx = x + c
                ny = y + r
                if nx < 0 or nx >= self.cols:
                    return False
                if ny >= self.rows:
                    return False
                if ny >= 0 and not self.is_empty(ny, nx):
                    return False
        return True

    def lock(self, tetromino):
        """把方块写入棋盘"""
        for r, row in enumerate(tetromino.shape):
            for c, cell in enumerate(row):
                if cell:
                    gr = tetromino.y + r
                    gc = tetromino.x + c
                    if 0 <= gr < self.rows and 0 <= gc < self.cols:
                        self.grid[gr][gc] = tetromino.color

    def clear_full_lines(self):
        """
        消除填满的行，返回消除的行数。
        """
        remaining = [row for row in self.grid if any(cell == 0 for cell in row)]
        cleared = self.rows - len(remaining)
        # 在顶部补回空行
        self.grid = [[0 for _ in range(self.cols)] for _ in range(cleared)] + remaining
        return cleared

    def is_game_over(self):
        """顶部是否已堆满（新方块无处可放）"""
        return any(cell != 0 for cell in self.grid[0])
