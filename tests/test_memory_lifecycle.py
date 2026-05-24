#!/usr/bin/env python3
"""
test_memory_lifecycle.py — Автономные тесты для системы автоматической памяти Zera.
Проверяет корректность парсинга событий, дистилляции, продвижения и связи с циклом самоулучшения.

Использование:
    python3 -m unittest tests/test_memory_lifecycle.py
"""

import unittest
import json
import os
import shutil
from pathlib import Path
import tempfile

# Импортируем тестируемые функции
from scripts.obsidian.obsidian_memory_lifecycle import (
    check_promotion_rules,
    distill_session,
    promote_to_durable,
    read_last_jsonl_lines
)

class TestMemoryLifecycle(unittest.TestCase):
    def setUp(self):
        # Создаем временную директорию для тестов
        self.test_dir = Path(tempfile.mkdtemp())
        self.vault_path = self.test_dir / "vault"
        self.vault_path.mkdir()
        
        # Создаем необходимую структуру папок в тестовом Vault
        (self.vault_path / "memory/sessions").mkdir(parents=True)
        (self.vault_path / "memory/patterns").mkdir(parents=True)
        (self.vault_path / "loops/self-improving").mkdir(parents=True)
        
        # Готовим мок-запись сессии с высоким Ralph Score (для продвижения)
        self.good_session = {
            "id": "test-good-uuid",
            "key": "run:test-run-1",
            "status": "completed",
            "payload": {
                "objective": "оптимизировать производительность сборки",
                "overall_ralph_score": 0.92,
                "route": {
                    "complexity": "C3",
                    "task_type": "T3",
                    "primary_model": "google/gemini-2.0-flash-001",
                    "telemetry": {
                        "ralph_loop_score": 0.92
                    }
                }
            }
        }
        
        # Готовим мок-запись сессии с низким Ralph Score (без продвижения)
        self.bad_session = {
            "id": "test-bad-uuid",
            "key": "run:test-run-2",
            "status": "completed",
            "payload": {
                "objective": "проверить тривиальный коммит",
                "overall_ralph_score": 0.65,
                "route": {
                    "complexity": "C1",
                    "task_type": "T1",
                    "primary_model": "qwen-local",
                    "telemetry": {
                        "ralph_loop_score": 0.65
                    }
                }
            }
        }

    def tearDown(self):
        # Удаляем временную директорию после тестов
        shutil.rmtree(self.test_dir)

    def test_distill_session(self):
        """Проверяет, что сессия правильно сдистиллирована в markdown."""
        target_file = distill_session(self.good_session, self.vault_path, dry_run=False)
        self.assertIsNotNone(target_file)
        self.assertTrue(target_file.exists())
        
        # Проверяем контент файла
        content = target_file.read_text(encoding='utf-8')
        self.assertIn("type: session", content)
        self.assertIn("status: validated", content)
        self.assertIn("оптимизировать производительность сборки", content)
        self.assertIn("google/gemini-2.0-flash-001", content)

    def test_promotion_rules_success(self):
        """Проверяет, что сессия с высоким Ralph Score проходит отбор на продвижение."""
        lifecycle_cfg = {
            "promotion_pipeline": {
                "session_to_project": {
                    "criteria": ["ralph_score >= 0.80"]
                }
            }
        }
        should_promote, reason = check_promotion_rules(self.good_session, lifecycle_cfg)
        self.assertTrue(should_promote)
        self.assertIn("Отличное качество решения", reason)

    def test_promotion_rules_failure(self):
        """Проверяет, что сессия с низким Ralph Score отсеивается."""
        lifecycle_cfg = {
            "promotion_pipeline": {
                "session_to_project": {
                    "criteria": ["ralph_score >= 0.80"]
                }
            }
        }
        should_promote, reason = check_promotion_rules(self.bad_session, lifecycle_cfg)
        self.assertFalse(should_promote)
        self.assertIn("не удовлетворяет качественному порогу", reason)

    def test_promote_to_durable(self):
        """Проверяет создание файла долгосрочного паттерна (memory/patterns)."""
        reason = "Ralph Score 0.92 >= 0.80"
        target_file = promote_to_durable(self.good_session, self.vault_path, reason, dry_run=False)
        self.assertIsNotNone(target_file)
        self.assertTrue(target_file.exists())
        
        content = target_file.read_text(encoding='utf-8')
        self.assertIn("type: canonical_pattern", content)
        self.assertIn("status: promoted", content)
        self.assertIn("Ralph Score 0.92 >= 0.80", content)

if __name__ == "__main__":
    unittest.main()
