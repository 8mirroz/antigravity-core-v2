#!/usr/bin/env python3
"""
Antigravity Core — Genesis Completeness Validator
Проверяет наличие всех необходимых файлов спецификаций и архитектуры в genesis/v1/.
"""
import os
import sys

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

REQUIRED_GENESIS_FILES = [
    "genesis/v1/00_MANIFEST.md",
    "genesis/v1/01_PRD.md",
    "genesis/v1/02_ARCHITECTURE_OVERVIEW.md",
    "genesis/v1/concept_model.json",
    "genesis/v1/05_TASKS.md",
    "genesis/v1/06_CHANGELOG.md",
    "genesis/v1/07_INSTALLED_SKILLS.md",
    "genesis/v1/08_PHASE2_CONTROL_PLANE_EVOLUTION.md",
    "genesis/v1/09_TRACEABILITY_MATRIX.md",
    "genesis/v1/10_QUALITY_GATES.md",
    "genesis/v1/11_AGENT_ORCHESTRATION.md",
    "genesis/v1/12_MEMORY_POLICY.md",
    "genesis/v1/13_RELEASE_PROTOCOL.md",
    "genesis/v1/14_ROADMAP.md",
    "genesis/v1/15_RISK_REGISTER.md"
]

def main():
    print("🚦 Проверка полноты файлов архитектурного контура Genesis v1...")
    
    missing_files = []
    for rel_path in REQUIRED_GENESIS_FILES:
        full_path = os.path.join(WORKSPACE_ROOT, rel_path)
        if not os.path.exists(full_path):
            missing_files.append(rel_path)
            
    if missing_files:
        print("❌ Обнаружены недостающие файлы в контуре Genesis v1:")
        for f in missing_files:
            print(f"  - {f}")
        sys.exit(1)
        
    print(f"✅ Все {len(REQUIRED_GENESIS_FILES)} файлов в контуре Genesis v1 успешно обнаружены.")
    sys.exit(0)

if __name__ == "__main__":
    main()
