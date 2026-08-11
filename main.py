# -*- coding: utf-8 -*-
"""
俄罗斯方块 · TETRIS —— 游戏入口

运行方式：
    python main.py

控制方式：
    ← / →   左右平移
    ↓       下落一格
    ↑       逆时针旋转 90°
    空格     直接落到底部
    P        暂停 / 继续
    R        重新开始
"""
import sys

import pygame

from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS, WINDOW_TITLE,
    COLS, ROWS, CELL_SIZE, BOARD_X, BOARD_Y,
    BOARD_WIDTH, BOARD_HEIGHT,
    LEFT_PANEL_X, LEFT_PANEL_W, RIGHT_PANEL_X, RIGHT_PANEL_W,
    COLOR_BG_TOP, COLOR_BG_BOTTOM, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_ACCENT, COLOR_BOARD_BG, COLOR_GRID_LINE, COLOR_GHOST,
    DIFFICULTIES, DEFAULT_DIFFICULTY,
    HOLD_INITIAL_DELAY, HOLD_REPEAT_RATE,
)
from game import Game
from highscore import HighScoreManager
from ui import (
    Button, Dropdown, draw_panel, draw_text, get_font, vertical_gradient,
)

pygame.init()


# ---------------------------------------------------------------- 绘制辅助
def draw_cell(surface, px, py, color, size, ghost=False):
    """绘制一个方块格子（带圆角、描边与高光）"""
    if ghost:
        # 幽灵投影：半透明描边 + 微弱填充
        ghost_surf = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(ghost_surf, (*color, 40),
                         ghost_surf.get_rect(), border_radius=5)
        pygame.draw.rect(ghost_surf, (*color, 150),
                         ghost_surf.get_rect(), width=2, border_radius=5)
        surface.blit(ghost_surf, (px, py))
        return

    rect = pygame.Rect(px, py, size, size)
    pygame.draw.rect(surface, color, rect, border_radius=5)
    # 深色描边
    pygame.draw.rect(surface, tuple(max(0, c - 70) for c in color),
                     rect, width=2, border_radius=5)
    # 左上高光
    gloss = pygame.Rect(px + 3, py + 3, size - 6, size // 3)
    highlight = pygame.Surface((gloss.w, gloss.h), pygame.SRCALPHA)
    highlight.fill((255, 255, 255, 60))
    surface.blit(highlight, gloss)


def draw_board(surface, game):
    """绘制棋盘：背景、网格、已锁定方块、幽灵投影、当前方块"""
    board_rect = pygame.Rect(BOARD_X, BOARD_Y, BOARD_WIDTH, BOARD_HEIGHT)
    pygame.draw.rect(surface, COLOR_BOARD_BG, board_rect, border_radius=6)
    # 网格线
    for c in range(COLS + 1):
        x = BOARD_X + c * CELL_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (x, BOARD_Y), (x, BOARD_Y + BOARD_HEIGHT))
    for r in range(ROWS + 1):
        y = BOARD_Y + r * CELL_SIZE
        pygame.draw.line(surface, COLOR_GRID_LINE, (BOARD_X, y), (BOARD_X + BOARD_WIDTH, y))

    # 已锁定的方块
    for r in range(ROWS):
        for c in range(COLS):
            color = game.board.grid[r][c]
            if color:
                draw_cell(surface, BOARD_X + c * CELL_SIZE,
                          BOARD_Y + r * CELL_SIZE, color, CELL_SIZE)

    # 幽灵投影 + 当前方块（裁剪在棋盘内）
    surface.set_clip(board_rect)
    if game.current:
        ghost_y = game.ghost_y()
        shape = game.current.shape
        # 幽灵投影
        if ghost_y > game.current.y:
            for r, row in enumerate(shape):
                for c, cell in enumerate(row):
                    if cell:
                        draw_cell(surface,
                                  BOARD_X + (game.current.x + c) * CELL_SIZE,
                                  BOARD_Y + (ghost_y + r) * CELL_SIZE,
                                  game.current.color, CELL_SIZE, ghost=True)
        # 当前方块
        for r, row in enumerate(shape):
            for c, cell in enumerate(row):
                if cell:
                    draw_cell(surface,
                              BOARD_X + (game.current.x + c) * CELL_SIZE,
                              BOARD_Y + (game.current.y + r) * CELL_SIZE,
                              game.current.color, CELL_SIZE)
    surface.set_clip(None)

    # 棋盘描边
    pygame.draw.rect(surface, COLOR_ACCENT, board_rect, width=3, border_radius=6)


def draw_next_preview(surface, game, rect):
    """在右侧面板绘制下一个方块预览"""
    x, y, w, h = rect
    preview = game.next
    shape = preview.shape
    rows, cols = len(shape), len(shape[0])
    block = 26
    total_w = cols * block
    total_h = rows * block
    start_x = x + (w - total_w) // 2
    start_y = y + (h - total_h) // 2
    for r, row in enumerate(shape):
        for c, cell in enumerate(row):
            if cell:
                draw_cell(surface, start_x + c * block, start_y + r * block,
                          preview.color, block)


def draw_overlay(surface, title, sub_lines):
    """半透明覆盖层：暂停 / 游戏结束"""
    overlay = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
    overlay.fill((8, 10, 20, 170))
    surface.blit(overlay, (BOARD_X, BOARD_Y))
    cx = BOARD_X + BOARD_WIDTH // 2
    cy = BOARD_Y + BOARD_HEIGHT // 2
    draw_text(surface, title, (cx, cy - 50), 44, COLOR_ACCENT, bold=True, align="center")
    for i, line in enumerate(sub_lines):
        draw_text(surface, line, (cx, cy + 8 + i * 34), 20,
                  COLOR_TEXT, align="center")


def draw_flash_message(surface, text):
    """中上部的白底圆角矩形提示（新纪录弹窗）"""
    font = get_font(22, bold=True)
    pad_x, pad_y = 30, 15
    w = font.size(text)[0] + pad_x * 2
    h = font.get_height() + pad_y * 2
    x = (WINDOW_WIDTH - w) // 2
    y = 112
    rect = pygame.Rect(x, y, w, h)

    # 阴影
    shadow = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (0, 0, 0, 70), shadow.get_rect(), border_radius=18)
    surface.blit(shadow, (x, y + 4))
    # 白底圆角 + 描边
    pygame.draw.rect(surface, (255, 255, 255), rect, border_radius=18)
    pygame.draw.rect(surface, (196, 204, 240), rect, width=2, border_radius=18)
    # 深色文字（字形视觉居中）
    draw_text(surface, text, rect.center, 22, (48, 52, 84), bold=True,
              align="center", font=font)


# ---------------------------------------------------------------- 主程序
class TetrisApp:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.bg = vertical_gradient(
            (WINDOW_WIDTH, WINDOW_HEIGHT), COLOR_BG_TOP, COLOR_BG_BOTTOM)

        self.hiscore = HighScoreManager()
        self.game = Game(DEFAULT_DIFFICULTY)
        self.difficulty = DEFAULT_DIFFICULTY
        self.game.paused = False          # 启动即开始：空棋盘直接玩，无暂停提示
        self.record_submitted = False
        self.new_record = False
        # 按键连发状态：key -> {"press": 首次按下时间, "last": 上次连发时间}
        self.held_keys = {}
        # 新纪录浮动提示
        self.flash_message = ""
        self.flash_until = 0

        self._build_ui()

    # ------------------------------------------------------------ UI 构建
    def _build_ui(self):
        self.start_btn = Button(
            (RIGHT_PANEL_X + 20, 292, RIGHT_PANEL_W - 40, 52),
            "暂停", self.on_start_pause, base_color=(96, 216, 255))
        self.restart_btn = Button(
            (RIGHT_PANEL_X + 20, 360, RIGHT_PANEL_W - 40, 52),
            "重新开始", self.on_restart, base_color=(255, 170, 60))
        # 下拉菜单放在按钮下方，展开时向下弹出（4 档难度，展开区 y≈498-646）
        self.difficulty_dropdown = Dropdown(
            (RIGHT_PANEL_X + 20, 448, RIGHT_PANEL_W - 40, 44),
            "难度选择",
            list(DIFFICULTIES.keys()),
            self.difficulty,
            {k: v["color"] for k, v in DIFFICULTIES.items()},
            on_select=self.on_difficulty)

    # ------------------------------------------------------------ 回调
    def on_start_pause(self):
        if self.game.game_over:
            self.restart()
        else:
            self.game.toggle_pause()
            self.start_btn.set_text("开始" if self.game.paused else "暂停")

    def on_restart(self):
        self.restart()

    def on_difficulty(self, difficulty):
        # 先用当前局的原难度提交成绩，再切换难度，
        # 避免把当前局分数记到新难度名下
        self._submit_current()
        self.difficulty = difficulty
        self.restart()

    def restart(self):
        # 无论本局是否结束，先把当前成绩提交刷新历史最佳（问题 5）
        self._submit_current()
        self.game.reset(self.difficulty)
        self.game.paused = False
        self.record_submitted = False
        self.new_record = False
        self.start_btn.set_text("暂停")

    def _submit_current(self):
        """提交当前局分数（未提交过才提交）；刷新纪录时显示浮动提示"""
        if self.record_submitted or self.game.score <= 0:
            return
        self.record_submitted = True
        is_new = self.hiscore.submit_score(self.difficulty, self.game.score)
        if is_new:
            self.new_record = True
            self.flash_message = f"新纪录！ {self.game.score} 分"
            self.flash_until = pygame.time.get_ticks() + 2500

    # ------------------------------------------------------------ 事件
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # 先交给 UI 组件
            self.start_btn.handle_event(event)
            self.restart_btn.handle_event(event)
            self.difficulty_dropdown.handle_event(event)

            if event.type == pygame.KEYDOWN:
                self._handle_key(event.key)
            elif event.type == pygame.KEYUP:
                # 松开按键，停止连发
                self.held_keys.pop(event.key, None)

    # 支持连发的游戏操作键
    _HELD_ACTION_KEYS = frozenset({
        pygame.K_LEFT, pygame.K_RIGHT, pygame.K_DOWN,
        pygame.K_UP, pygame.K_SPACE,
    })

    def _handle_key(self, key):
        g = self.game
        # 记录按住状态，用于延时连发
        if key in self._HELD_ACTION_KEYS and key not in self.held_keys:
            now = pygame.time.get_ticks()
            self.held_keys[key] = {"press": now, "last": now}

        if key == pygame.K_p:
            self.on_start_pause()
        elif key == pygame.K_r:
            self.restart()
        elif key == pygame.K_RETURN:
            if g.game_over:
                self.restart()
            elif g.paused:
                self.on_start_pause()

        if g.paused or g.game_over:
            return

        if key == pygame.K_LEFT:
            g.move(-1, 0)
        elif key == pygame.K_RIGHT:
            g.move(1, 0)
        elif key == pygame.K_DOWN:
            g.soft_drop()
        elif key == pygame.K_UP:
            g.rotate()
        elif key == pygame.K_SPACE:
            g.hard_drop()
            self._check_submit()

    def _handle_held_keys(self):
        """按住方向键/空格：初始延时后按固定间隔连续触发，松开即停"""
        if self.game.paused or self.game.game_over:
            return
        now = pygame.time.get_ticks()
        for key in list(self.held_keys):
            held = self.held_keys[key]
            if now - held["press"] < HOLD_INITIAL_DELAY:
                continue
            if now - held["last"] < HOLD_REPEAT_RATE:
                continue
            held["last"] = now
            g = self.game
            if key == pygame.K_LEFT:
                g.move(-1, 0)
            elif key == pygame.K_RIGHT:
                g.move(1, 0)
            elif key == pygame.K_DOWN:
                g.soft_drop()
            elif key == pygame.K_UP:
                g.rotate()
            elif key == pygame.K_SPACE:
                g.hard_drop()
                self._check_submit()

    # ------------------------------------------------------------ 逻辑
    def update(self):
        self.game.update()
        self._handle_held_keys()
        self._check_submit()

    def _check_submit(self):
        """仅当本局结束（game over）时才提交成绩。

        注意：空格硬降等操作也会调用本方法，若此处无条件提交，
        会在游戏中途提前锁定 record_submitted，导致之后更高的分数
        无法刷新历史最佳（表现为历史最佳“卡”在某个低分）。
        """
        if self.game.game_over:
            self._submit_current()

    # ------------------------------------------------------------ 绘制
    def draw(self):
        self.screen.blit(self.bg, (0, 0))
        self._draw_title()
        self._draw_left_panel()
        self._draw_right_panel()
        draw_board(self.screen, self.game)

        # 覆盖层
        g = self.game
        if g.game_over:
            lines = [
                f"得分：{g.score}",
                "新纪录！" if self.new_record else f"历史最佳：{self.hiscore.get_high_score(self.difficulty)}",
                "按 回车 / 重新开始 再来一局",
            ]
            draw_overlay(self.screen, "游戏结束", lines)
        elif g.paused:
            draw_overlay(self.screen, "已暂停", ["按 P 或点击按钮继续"])

        # 新纪录弹窗（最后绘制，显示在最上层，中上部白底圆角矩形）
        if self.flash_message and pygame.time.get_ticks() < self.flash_until:
            draw_flash_message(self.screen, self.flash_message)

        pygame.display.flip()

    def _draw_title(self):
        # 标题区 y=0..96：主标题字形中心 44，副标题 84，间隔均匀
        draw_text(self.screen, "T E T R I S", (WINDOW_WIDTH // 2, 44),
                  48, COLOR_ACCENT, bold=True, align="center")
        draw_text(self.screen, "俄罗斯方块",
                  (WINDOW_WIDTH // 2, 84), 18, COLOR_TEXT_DIM, align="center")

    def _draw_left_panel(self):
        x = LEFT_PANEL_X
        w = LEFT_PANEL_W
        best = self.hiscore.get_high_score(self.difficulty)

        # 面板纵向排布：间距统一 18px，文字均落在面板内、内容垂直居中
        draw_panel(self.screen, (x, 100, w, 98), title="历史最佳")
        draw_text(self.screen, f"{best}", (x + w // 2, 156),
                  30, (255, 214, 90), bold=True, align="center")
        draw_text(self.screen, f"难度：{self.difficulty}",
                  (x + w // 2, 184), 12, COLOR_TEXT_DIM, align="center")

        draw_panel(self.screen, (x, 214, w, 88), title="得分")
        draw_text(self.screen, f"{self.game.score}", (x + w // 2, 270),
                  30, COLOR_TEXT, bold=True, align="center")

        draw_panel(self.screen, (x, 318, w, 72), title="等级")
        draw_text(self.screen, f"{self.game.level}", (x + w // 2, 370),
                  24, (255, 160, 90), bold=True, align="center")

        draw_panel(self.screen, (x, 406, w, 72), title="消行")
        draw_text(self.screen, f"{self.game.lines}", (x + w // 2, 458),
                  24, (140, 200, 255), bold=True, align="center")

        # 操作说明（仅此处保留，窗口底部不再重复）
        draw_panel(self.screen, (x, 494, w, 258), title="操作说明")
        hints = [
            ("← →", "左右平移"),
            ("↓", "下落一格"),
            ("↑", "逆时针旋转"),
            ("空格", "直接落底"),
            ("P", "暂停 / 继续"),
            ("R", "重新开始"),
        ]
        hy = 546
        for key, desc in hints:
            draw_text(self.screen, key, (x + 18, hy), 16, COLOR_ACCENT, bold=True)
            draw_text(self.screen, desc, (x + 110, hy), 16, COLOR_TEXT)
            hy += 32

    def _draw_right_panel(self):
        x = RIGHT_PANEL_X
        w = RIGHT_PANEL_W
        # 下一个方块预览
        draw_panel(self.screen, (x, 100, w, 170), title="下一个方块")
        draw_next_preview(self.screen, self.game, (x + 30, 146, w - 60, 116))

        # 绘制顺序：按钮在下，下拉菜单最后绘制，
        # 确保展开列表始终显示在最上层且不与任何控件重叠
        self.start_btn.draw(self.screen)
        self.restart_btn.draw(self.screen)
        self.difficulty_dropdown.draw(self.screen)

        # 当前难度速度提示（下拉展开区底部 646 之下）
        speed = self.game.drop_interval()
        draw_text(self.screen, f"当前下落间隔：{speed} 帧 / 格",
                  (x + 20, 668), 15, COLOR_TEXT_DIM)

    # ------------------------------------------------------------ 主循环
    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)


def main():
    app = TetrisApp()
    app.run()


if __name__ == "__main__":
    main()
