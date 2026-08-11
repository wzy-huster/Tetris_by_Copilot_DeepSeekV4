# 🎮 俄罗斯方块（Tetris）

一个界面美观、功能完整的俄罗斯方块小游戏，使用 **Python + Pygame** 编写。

![技术栈](https://img.shields.io/badge/Python-3.11+-blue) ![依赖](https://img.shields.io/badge/pygame-2.5%2B-green)

---

## 🚀 快速开始（游戏入口）

### 1. 安装依赖

```bash
# 方式一：使用项目自带虚拟环境（推荐）
.venv\Scripts\python.exe -m pip install -r requirements.txt

# 方式二：使用系统 Python
pip install -r requirements.txt
```

> 若下载超时，可指定国内镜像：`pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/`

### 2. 启动游戏

```bash
# 方式一：使用 venv 运行（推荐）
.venv\Scripts\python.exe main.py

# 方式二：激活 venv 后直接运行
.venv\Scripts\activate
python main.py

# 方式三：使用系统 Python
python main.py
```

> **入口文件就是 `main.py`**，在项目根目录下运行上面的命令即可开始游戏。

---

## 🕹️ 操作说明

| 按键        | 功能               |
| ----------- | ------------------ |
| `←` / `→`   | 方块左右平移       |
| `↓`         | 方块下落一格       |
| `↑`         | 方块**逆时针**旋转 90° |
| `空格`      | 方块直接落到底部   |
| `P`         | 暂停 / 继续        |
| `R`         | 重新开始           |

> 也可以使用界面上的按钮完成暂停/继续与重新开始操作。

---

## ✨ 功能特性

- 🎨 **美观界面**：深色霓虹主题、渐变背景、圆角按钮与信息面板
- ⏯️ **开始 / 暂停按钮**：随时暂停或继续游戏
- 📉 **难度选择下拉菜单**：简单 / 普通 / 困难，难度越高下落速度越快
- 🔄 **重新开始按钮**：一键开新局
- 🏆 **记分牌**：实时显示得分、等级、消行数、连击奖励
- 🥇 **历史最佳成绩**：按难度分别记录，并自动保存到 `highscore.json`，刷新纪录会提示
- 👻 **灰色投影（Ghost Piece）**：当前方块落点投影，辅助对齐
- 👀 **下一个方块预览**：右侧窗口提前显示下一个方块
- 🧱 **完整方块系统**：I / O / T / S / Z / J / L 七种方块，支持墙踢（Wall Kick）旋转
- 💯 **计分机制**：单行 100、双行 300、三行 500、四行 800，随等级倍增，另有连击加成

---

## 📁 项目结构

```
CopilotTest/
├── main.py            # 🎯 游戏入口（运行此文件）
├── constants.py       # 全局常量（尺寸、颜色、难度、计分表）
├── game.py            # 游戏主逻辑（方块状态、移动/旋转/下落、幽灵投影）
├── board.py           # 棋盘（存储、碰撞检测、消行）
├── tetrominoes.py     # 7 种方块定义与旋转算法
├── highscore.py       # 历史最佳成绩持久化（JSON）
├── ui.py              # UI 组件（按钮、下拉菜单、面板绘制）
├── requirements.txt   # 依赖清单
└── highscore.json     # （运行后自动生成）历史最佳成绩存档
```

---

## 🧩 玩法与规则

- 方块会按当前难度自动下落，等级越高下落越快（每消 10 行升一级）。
- 使用方向键控制方块，空格直接落底，落底后自动锁定并生成下一个方块。
- 填满一整行即消除，消除行数越多、等级越高，得分越高。
- 堆到棋盘顶部（新方块无处安放）则游戏结束。

祝游戏愉快！🎉
