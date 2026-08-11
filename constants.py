# -*- coding: utf-8 -*-
"""
游戏全局常量定义
"""

# ---------------- 窗口 ----------------
WINDOW_WIDTH = 880
WINDOW_HEIGHT = 780
FPS = 60
WINDOW_TITLE = "TETRIS · 俄罗斯方块"

# ---------------- 棋盘 ----------------
COLS = 10
ROWS = 20
CELL_SIZE = 28
BOARD_WIDTH = COLS * CELL_SIZE      # 280
BOARD_HEIGHT = ROWS * CELL_SIZE     # 560
BOARD_X = 250
BOARD_Y = 100
BOARD_BORDER = 4

# ---------------- 面板布局 ----------------
# 左右两侧留 28px 对称边距，面板与棋盘间距统一 18px
LEFT_PANEL_X = 28
LEFT_PANEL_W = 204
RIGHT_PANEL_X = 548
RIGHT_PANEL_W = 304

PANEL_X = 20          # 通用面板起始 X（靠窗口边缘的装饰列）
PANEL_Y = 100

# ---------------- 颜色 ----------------
COLOR_BG_TOP = (24, 26, 46)
COLOR_BG_BOTTOM = (10, 12, 24)
COLOR_PANEL = (30, 33, 58)
COLOR_PANEL_BORDER = (82, 92, 148)
COLOR_TEXT = (232, 235, 255)
COLOR_TEXT_DIM = (150, 158, 200)
COLOR_ACCENT = (96, 216, 255)
COLOR_BOARD_BG = (16, 18, 34)
COLOR_GRID_LINE = (34, 38, 66)
COLOR_GHOST = (70, 80, 130)

# 方块配色（霓虹风）
TETRIS_COLORS = {
    "I": (0, 229, 255),      # 青
    "O": (255, 213, 0),      # 黄
    "T": (170, 0, 255),      # 紫
    "S": (0, 230, 118),      # 绿
    "Z": (255, 23, 68),      # 红
    "J": (41, 121, 255),     # 蓝
    "L": (255, 109, 0),      # 橙
}

# ---------------- 难度配置（下落间隔，单位：帧）----------------
DIFFICULTIES = {
    "简单": {"speed": 55, "color": (0, 220, 130)},
    "普通": {"speed": 38, "color": (255, 200, 40)},
    "困难": {"speed": 22, "color": (255, 70, 90)},
    "地狱": {"speed": 12, "color": (255, 30, 60)},
}
DEFAULT_DIFFICULTY = "普通"

# 按键连发（按住方向键/空格）：初始延时后连续触发
HOLD_INITIAL_DELAY = 500   # 毫秒：按住多久后开始连发
HOLD_REPEAT_RATE = 60      # 毫秒：连发间隔

# ---------------- 计分 ----------------
SCORE_TABLE = {1: 100, 2: 300, 3: 500, 4: 800}

# 高分红线下落系数（每消 10 行升一级）
LINES_PER_LEVEL = 10

# 历史最佳成绩保存文件
HISCORE_FILE = "highscore.json"
