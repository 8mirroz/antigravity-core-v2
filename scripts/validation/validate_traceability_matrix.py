#!/usr/bin/env python3
"""
Antigravity Core — Traceability Matrix Validator
Проверяет, что все функциональные требования из PRD (01_PRD.md)
покрыты и задокументированы в матрице трассируемости (09_TRACEABILITY_MATRIX.md).
"""
import os
import sys
import re

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def get_prd_requirements(prd_path):
    requirements = set()
    if not os.path.exists(prd_path):
        return requirements
        
    with open(prd_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    # Ищем упоминания формата REQ-xxx
    req_matches = re.findall(r"REQ-\d{3}", content)
    for req in req_matches:
        requirements.add(req)
        
    return requirements

def get_matrix_requirements(matrix_path):
    requirements = set()
    if not os.path.exists(matrix_path):
        return requirements
        
    with open(matrix_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    # Ищем упоминания REQ-xxx в матрице
    req_matches = re.findall(r"REQ-\d{3}", content)
    for req in req_matches:
        requirements.add(req)
        
    return requirements

def main():
    print("🚦 Валидация матрицы трассируемости требований...")
    
    prd_path = os.path.join(WORKSPACE_ROOT, "genesis", "v1", "01_PRD.md")
    matrix_path = os.path.join(WORKSPACE_ROOT, "genesis", "v1", "09_TRACEABILITY_MATRIX.md")
    
    if not os.path.exists(prd_path):
        print(f"❌ Файл PRD требований не найден: {prd_path}")
        sys.exit(1)
        
    if not os.path.exists(matrix_path):
        print(f"❌ Матрица трассируемости не найдена: {matrix_path}")
        sys.exit(1)
        
    prd_reqs = get_prd_requirements(prd_path)
    matrix_reqs = get_matrix_requirements(matrix_path)
    
    print(f"📋 Найдено требований в PRD: {len(prd_reqs)} ({', '.join(sorted(prd_reqs))})")
    print(f"📋 Найдено требований в матрице: {len(matrix_reqs)}")
    
    missing_reqs = prd_reqs - matrix_reqs
    if missing_reqs:
        print(f"❌ Следующие требования из PRD НЕ покрыты в матрице трассируемости: {', '.join(sorted(missing_reqs))}")
        sys.exit(1)
        
    print("✅ Все требования из PRD успешно покрыты в матрице трассируемости!")
    sys.exit(0)

if __name__ == "__main__":
    main()
