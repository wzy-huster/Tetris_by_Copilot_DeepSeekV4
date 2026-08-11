# -*- coding: utf-8 -*-
"""
历史最佳成绩的持久化存储（JSON 文件）。
成绩文件始终存放在程序（exe / 脚本）所在目录，避免因工作目录不同
导致分数写到别处、看起来“不刷新/丢失”。
"""
import json
import os
import sys

from constants import HISCORE_FILE


def _default_data_dir():
    """成绩文件存放目录：
    - 打包为 exe 时：exe 所在目录
    - 源码运行时：脚本（本文件）所在目录
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


class HighScoreManager:
    def __init__(self, filepath=None):
        if filepath is None:
            filepath = os.path.join(_default_data_dir(), HISCORE_FILE)
        self.filepath = filepath
        self.data = self._load()

    def _load(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return {}
        return {}

    def _save(self):
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def get_high_score(self, difficulty):
        """获取某难度下的历史最佳成绩"""
        return self.data.get(difficulty, 0)

    def submit_score(self, difficulty, score):
        """
        提交成绩。若刷新纪录则保存并返回 True。
        """
        best = self.data.get(difficulty, 0)
        if score > best:
            self.data[difficulty] = score
            self._save()
            return True
        return False
