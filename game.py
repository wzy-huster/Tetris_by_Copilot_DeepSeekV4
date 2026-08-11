# -*- coding: utf-8 -*-
"""
游戏主逻辑：方块状态管理、移动/旋转/下落、计分、幽灵投影。
"""
import random

from constants import (
    ROWS, COLS, DEFAULT_DIFFICULTY, DIFFICULTIES,
    SCORE_TABLE, LINES_PER_LEVEL,
)
from board import Board
from tetrominoes import Tetromino


class Game:
    def __init__(self, difficulty=DEFAULT_DIFFICULTY):
        self.board = Board()
        self.difficulty = difficulty
        self.reset()

    # ---------------- 状态管理 ----------------
    def reset(self, difficulty=None):
        """开始新的一局"""
        if difficulty is not None:
            self.difficulty = difficulty
        self.board.reset()
        self.score = 0
        self.lines = 0
        self.level = 1
        self.combo = 0
        self.paused = False
        self.game_over = False
        self.over_message = ""
        self.current = Tetromino()
        self.current.reset_position(self.board.cols)
        self.next = Tetromino()
        # 下落计时（帧）
        self.drop_timer = 0
        self._new_record = False
        return self

    def set_difficulty(self, difficulty):
        self.difficulty = difficulty

    # ---------------- 速度 ----------------
    def drop_interval(self):
        """当前难度下两次自动下落之间的帧数"""
        base = DIFFICULTIES[self.difficulty]["speed"]
        # 等级越高越快：每级速度加快 6%
        return max(4, int(base * (0.94 ** (self.level - 1))))

    # ---------------- 方块操作 ----------------
    def move(self, dx, dy):
        """尝试移动当前方块；成功返回 True"""
        if self._busy():
            return False
        if self.board.is_valid_position(self.current.shape,
                                       self.current.x + dx,
                                       self.current.y + dy):
            self.current.x += dx
            self.current.y += dy
            return True
        return False

    def rotate(self):
        """逆时针旋转当前方块，带简单墙踢（Wall Kick）"""
        if self._busy():
            return
        new_shape = self.current.rotated()
        # 尝试偏移 0 / -1 / +1 / -2 / +2，用于靠墙时的旋转
        for dx in (0, -1, 1, -2, 2):
            if self.board.is_valid_position(new_shape,
                                            self.current.x + dx,
                                            self.current.y):
                self.current.shape = new_shape
                self.current.x += dx
                return

    def hard_drop(self):
        """方块直接落到底部，返回本次硬降的格数"""
        if self._busy():
            return 0
        distance = 0
        while self.board.is_valid_position(self.current.shape,
                                           self.current.x,
                                           self.current.y + 1):
            self.current.y += 1
            distance += 1
        self._lock_piece()
        return distance

    def soft_drop(self):
        """下落一格（↓），若无法下落则锁定"""
        if self._busy():
            return
        if not self.move(0, 1):
            self._lock_piece()

    # ---------------- 幽灵投影 ----------------
    def ghost_y(self):
        """计算当前方块落到底部时投影的 y 坐标"""
        y = self.current.y
        while self.board.is_valid_position(self.current.shape,
                                           self.current.x, y + 1):
            y += 1
        return y

    # ---------------- 更新与锁定 ----------------
    def update(self):
        """每帧调用：按速度自动下落"""
        if self.paused or self.game_over:
            return
        self.drop_timer += 1
        if self.drop_timer >= self.drop_interval():
            self.drop_timer = 0
            if not self.move(0, 1):
                self._lock_piece()

    def _lock_piece(self):
        """把当前方块固定到棋盘，并生成下一个方块"""
        self.board.lock(self.current)
        cleared = self.board.clear_full_lines()
        if cleared:
            self.lines += cleared
            self.score += SCORE_TABLE[cleared] * self.level
            # 连击奖励
            self.combo += 1
            if self.combo > 1:
                self.score += 50 * (self.combo - 1) * self.level
            self.level = min(20, self.lines // LINES_PER_LEVEL + 1)
        else:
            self.combo = 0

        self.current = self.next
        self.next = Tetromino()
        self.current.reset_position(self.board.cols)

        if self.board.is_game_over() or not self.board.is_valid_position(
                self.current.shape, self.current.x, self.current.y):
            self.game_over = True
            self.over_message = "游戏结束！"

    def _busy(self):
        return self.paused or self.game_over

    # ---------------- 暂停 ----------------
    def toggle_pause(self):
        if self.game_over:
            return
        self.paused = not self.paused
