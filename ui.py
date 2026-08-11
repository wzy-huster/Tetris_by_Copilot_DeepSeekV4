# -*- coding: utf-8 -*-
"""
UI 组件：按钮、下拉菜单、面板绘制辅助。
"""
import os

import pygame

from constants import (
    COLOR_PANEL, COLOR_PANEL_BORDER, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_ACCENT, COLOR_BG_BOTTOM, COLOR_BG_TOP,
)


def draw_panel(surface, rect, title=None, radius=14):
    """绘制圆角半透明面板（带边框）"""
    x, y, w, h = rect
    panel = pygame.Surface((w, h), pygame.SRCALPHA)
    panel.fill((0, 0, 0, 0))
    pygame.draw.rect(panel, (*COLOR_PANEL, 235), panel.get_rect(), border_radius=radius)
    pygame.draw.rect(panel, COLOR_PANEL_BORDER, panel.get_rect(), width=2, border_radius=radius)
    surface.blit(panel, (x, y))

    if title:
        draw_text(surface, title, (x + 14, y + 10), 20, COLOR_TEXT, bold=True)


def draw_text(surface, text, pos, size, color, bold=False, align="topleft", font=None):
    """
    统一的文字绘制。

    align 支持所有常用锚点：topleft / topright / bottomleft / bottomright /
    center / midleft / midright / midtop / midbottom。

    对 center / midleft / midright 做了“字形视觉中心”校正：
    中文字体通常没有 descender，直接按行框（get_height）居中会让文字视觉上偏上，
    因此按 ascent/descent 把字形中心对准锚点，使文字真正对准控件中心。
    """
    if font is None:
        font = get_font(size, bold)
    img = font.render(text, True, color)
    rect = img.get_rect()
    # 字形视觉中心相对 surface 顶部的偏移（ascent 顶部、descent 底部）
    glyph_offset = (font.get_ascent() - abs(font.get_descent())) / 2.0

    if align == "center":
        rect.midleft = (pos[0] - rect.w / 2.0, pos[1] - glyph_offset)
    elif align == "midleft":
        rect.midleft = (pos[0], pos[1] - glyph_offset)
    elif align == "midright":
        rect.midright = (pos[0], pos[1] - glyph_offset)
    elif align == "topright":
        rect.topright = pos
    elif align == "midtop":
        rect.midtop = pos
    elif align == "midbottom":
        rect.midbottom = pos
    elif align == "bottomleft":
        rect.bottomleft = pos
    elif align == "bottomright":
        rect.bottomright = pos
    else:
        rect.topleft = pos
    surface.blit(img, rect)
    return rect


# 字体缓存：避免每次渲染都重新加载字体文件
_FONT_CACHE = {}

# 中文字体文件候选（Windows 常见路径，按优先级排列）。
# 注意：pygame 2.6.1 在 Windows 上初始化系统字体表时会崩溃，
# 导致 SysFont / match_font 失效并回退到不支持中文的默认字体（乱码），
# 因此这里直接按文件路径加载中文字体以彻底绕开该问题。
_FONT_CANDIDATES_NORMAL = [
    "C:/Windows/Fonts/msyh.ttc",     # 微软雅黑
    "C:/Windows/Fonts/msyh.ttf",
    "C:/Windows/Fonts/simhei.ttf",   # 黑体
    "C:/Windows/Fonts/simsun.ttc",   # 宋体
    "C:/Windows/Fonts/Deng.ttf",     # 等线
]
_FONT_CANDIDATES_BOLD = [
    "C:/Windows/Fonts/msyhbd.ttc",   # 微软雅黑粗体
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "C:/Windows/Fonts/Dengb.ttf",
]


def _find_font_file(bold):
    """查找可用的中文字体文件路径；找不到返回 None"""
    candidates = _FONT_CANDIDATES_BOLD if bold else _FONT_CANDIDATES_NORMAL
    for path in candidates:
        if os.path.exists(path):
            return path
    # 回退：扫描 Fonts 目录下的常见中文字体
    try:
        font_dir = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")
        for fname in os.listdir(font_dir):
            low = fname.lower()
            if low.startswith(("msyh", "simhei", "simsun", "deng")):
                return os.path.join(font_dir, fname)
    except OSError:
        pass
    # 非 Windows 平台：尝试系统字体名称匹配
    if os.name != "nt":
        try:
            for name in ("Microsoft YaHei", "SimHei", "SimSun",
                         "WenQuanYi", "Noto Sans CJK SC"):
                path = pygame.font.match_font(name, bold=bold)
                if path:
                    return path
        except Exception:
            pass
    return None


def get_font(size, bold=False):
    """获取支持中文的字体（带缓存）"""
    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    path = _find_font_file(bold)
    font = pygame.font.Font(path, size) if path else pygame.font.Font(None, size)
    _FONT_CACHE[key] = font
    return font


def vertical_gradient(size, top_color, bottom_color):
    """生成垂直渐变 Surface"""
    w, h = size
    gradient = pygame.Surface(size)
    for y in range(h):
        ratio = y / max(1, h - 1)
        color = (
            int(top_color[0] + (bottom_color[0] - top_color[0]) * ratio),
            int(top_color[1] + (bottom_color[1] - top_color[1]) * ratio),
            int(top_color[2] + (bottom_color[2] - top_color[2]) * ratio),
        )
        pygame.draw.line(gradient, color, (0, y), (w, y))
    return gradient


class Button:
    """圆角按钮，支持悬停与按下状态"""

    def __init__(self, rect, text, on_click=None, base_color=COLOR_ACCENT,
                 text_color=(12, 14, 30), font_size=20, radius=10):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.on_click = on_click
        self.base_color = base_color
        self.text_color = text_color
        self.font_size = font_size
        self.radius = radius
        self.hovered = False
        self.pressed = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            was_pressed = self.pressed
            self.pressed = False
            if was_pressed and self.rect.collidepoint(event.pos) and self.on_click:
                self.on_click()

    def draw(self, surface):
        if self.pressed:
            color = self._shift(self.base_color, -35)
        elif self.hovered:
            color = self._shift(self.base_color, 25)
        else:
            color = self.base_color

        shadow = self.rect.move(0, 3)
        pygame.draw.rect(surface, (0, 0, 0, 90), shadow, border_radius=self.radius)
        pygame.draw.rect(surface, color, self.rect, border_radius=self.radius)
        # 顶部高光
        gloss = pygame.Rect(self.rect.x + 3, self.rect.y + 2,
                            self.rect.w - 6, self.rect.h // 2)
        highlight = pygame.Surface((gloss.w, gloss.h), pygame.SRCALPHA)
        highlight.fill((255, 255, 255, 28))
        surface.blit(highlight, gloss)
        draw_text(surface, self.text, self.rect.center, self.font_size,
                  self.text_color, bold=True, align="center")

    def set_text(self, text):
        self.text = text

    @staticmethod
    def _shift(color, delta):
        return tuple(max(0, min(255, c + delta)) for c in color)


class Dropdown:
    """难度选择下拉菜单"""

    def __init__(self, rect, label, options, default, colors, on_select=None):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.options = options
        self.colors = colors                 # {option: (r,g,b)}
        self.selected = default
        self.on_select = on_select
        self.open = False
        self.option_height = 34
        self.hovered_index = -1

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.open = not self.open
            elif self.open:
                # 点击某个选项
                for i, opt in enumerate(self.options):
                    opt_rect = pygame.Rect(
                        self.rect.x, self.rect.bottom + 6 + i * self.option_height,
                        self.rect.w, self.option_height)
                    if opt_rect.collidepoint(event.pos):
                        self.selected = opt
                        self.open = False
                        if self.on_select:
                            self.on_select(opt)
                        break
                else:
                    self.open = False
        elif event.type == pygame.MOUSEMOTION and self.open:
            for i, opt in enumerate(self.options):
                opt_rect = pygame.Rect(
                    self.rect.x, self.rect.bottom + 6 + i * self.option_height,
                    self.rect.w, self.option_height)
                if opt_rect.collidepoint(event.pos):
                    self.hovered_index = i
                    break
            else:
                self.hovered_index = -1

    def draw(self, surface):
        # 标签
        draw_text(surface, self.label, (self.rect.x, self.rect.y - 24),
                  16, COLOR_TEXT_DIM, bold=False)
        # 主框
        color = self.colors.get(self.selected, COLOR_ACCENT)
        pygame.draw.rect(surface, (18, 21, 40), self.rect, border_radius=10)
        pygame.draw.rect(surface, color, self.rect, width=2, border_radius=10)
        draw_text(surface, self.selected, (self.rect.x + 14, self.rect.centery),
                  20, COLOR_TEXT, bold=True, align="midleft")
        # 箭头
        cx = self.rect.right - 18
        cy = self.rect.centery
        if self.open:
            pygame.draw.polygon(surface, color, [(cx, cy + 3), (cx - 7, cy - 4), (cx + 7, cy - 4)])
        else:
            pygame.draw.polygon(surface, color, [(cx, cy - 3), (cx - 7, cy + 4), (cx + 7, cy + 4)])

        # 下拉列表
        if self.open:
            total_h = self.option_height * len(self.options) + 12
            list_rect = pygame.Rect(self.rect.x, self.rect.bottom + 6,
                                    self.rect.w, total_h)
            pygame.draw.rect(surface, (24, 28, 52), list_rect, border_radius=10)
            pygame.draw.rect(surface, COLOR_PANEL_BORDER, list_rect, width=2, border_radius=10)
            for i, opt in enumerate(self.options):
                opt_rect = pygame.Rect(
                    self.rect.x + 6, self.rect.bottom + 6 + i * self.option_height + 6,
                    self.rect.w - 12, self.option_height)
                if i == self.hovered_index:
                    pygame.draw.rect(surface, (44, 50, 90), opt_rect, border_radius=8)
                opt_color = self.colors.get(opt, COLOR_TEXT)
                draw_text(surface, opt, (opt_rect.x + 10, opt_rect.centery),
                          18, opt_color, bold=True, align="midleft")
                if opt == self.selected:
                    pygame.draw.circle(surface, COLOR_ACCENT,
                                       (opt_rect.right - 12, opt_rect.centery), 4)
