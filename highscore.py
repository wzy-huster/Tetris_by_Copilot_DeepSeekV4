# -*- coding: utf-8 -*-
"""
历史最佳成绩的持久化存储（JSON 文件）。
"""
import json
import os

from constants import HISCORE_FILE


class HighScoreManager:
    def __init__(self, filepath=HISCORE_FILE):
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
