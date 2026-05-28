#!/usr/bin/env python3
"""
Antigravity Core — Contract Registry Validator
Проверяет целостность реестра контрактов registry.yaml и валидность JSON-схем.
"""
import os
import sys
import json
import re

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def parse_simple_yaml(text):
    lines = text.splitlines()
    data = {}
    current_list_name = None
    current_list = []
    current_item = None
    current_list_property = None
    
    for line in lines:
        if not line.strip() or line.strip().startswith('#'):
            continue
        
        # Определение ключа верхнего уровня, например "contracts:"
        top_match = re.match(r'^(\w+):\s*$', line)
        if top_match:
            current_list_name = top_match.group(1)
            current_list = []
            data[current_list_name] = current_list
            continue
            
        # Элемент списка, например "  - id: "document_contract""
        list_item_match = re.match(r'^\s+-\s+(\w+):\s*"?([^"\n]+)"?\s*$', line)
        if list_item_match:
            if current_item is not None and current_list_name:
                current_list.append(current_item)
            current_item = {}
            key = list_item_match.group(1)
            val = list_item_match.group(2)
            current_item[key] = val
            current_list_property = None
            continue
            
        # Обычное свойство внутри элемента, например "    name: "Markdown...""
        prop_match = re.match(r'^\s+(\w+):\s*"?([^"\n]+)"?\s*$', line)
        if prop_match:
            key = prop_match.group(1)
            val = prop_match.group(2)
            if current_item is not None:
                current_item[key] = val
            current_list_property = None
            continue
            
        # Список внутри свойства, например "    required_metadata:"
        list_prop_match = re.match(r'^\s+(\w+):\s*$', line)
        if list_prop_match:
            current_list_property = list_prop_match.group(1)
            if current_item is not None:
                current_item[current_list_property] = []
            continue
            
        # Элемент вложенного списка, например "      - "title""
        nested_item_match = re.match(r'^\s+-\s*"?([^"\n]+)"?\s*$', line)
        if nested_item_match:
            val = nested_item_match.group(1)
            if current_item is not None and current_list_property is not None:
                current_item[current_list_property].append(val)
            continue
            
    if current_item is not None and current_list_name:
        current_list.append(current_item)
        
    return data

def main():
    print("🚦 Валидация реестра контрактов...")
    registry_path = os.path.join(WORKSPACE_ROOT, "genesis", "v1", "contracts", "registry.yaml")
    
    if not os.path.exists(registry_path):
        print(f"❌ Реестр контрактов не найден по пути: {registry_path}")
        sys.exit(1)
        
    with open(registry_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    try:
        registry = parse_simple_yaml(content)
    except Exception as e:
        print(f"❌ Ошибка парсинга YAML: {e}")
        sys.exit(1)
        
    contracts = registry.get("contracts", [])
    if not contracts:
        print("❌ В реестре registry.yaml не найдено контрактов (список 'contracts' пуст)!")
        sys.exit(1)
        
    print(f"📦 Найдено {len(contracts)} контрактов в реестре.")
    
    required_fields = ["id", "name", "schema_file", "target_path", "owner", "lifecycle"]
    
    for contract in contracts:
        # Проверка обязательных полей самого контракта в реестре
        for field in required_fields:
            if field not in contract:
                print(f"❌ Контракт {contract.get('id', 'UNKNOWN')} не содержит обязательное поле '{field}'!")
                sys.exit(1)
                
        # Проверка существования файла схемы
        schema_path = os.path.join(WORKSPACE_ROOT, contract["schema_file"])
        if not os.path.exists(schema_path):
            print(f"❌ Файл JSON-схемы для '{contract['id']}' не найден по пути: {schema_path}")
            sys.exit(1)
            
        # Проверка корректности JSON схемы
        try:
            with open(schema_path, "r", encoding="utf-8") as sf:
                schema = json.load(sf)
            if not isinstance(schema, dict) or "$schema" not in schema:
                print(f"❌ Файл схемы '{contract['schema_file']}' имеет неверный формат JSON Schema!")
                sys.exit(1)
        except Exception as e:
            print(f"❌ Ошибка чтения схемы '{contract['schema_file']}': {e}")
            sys.exit(1)
            
        print(f"✅ Контракт '{contract['id']}' успешно валидирован.")
        
    print("🎉 Все контракты в реестре успешно проверены!")
    sys.exit(0)

if __name__ == "__main__":
    main()
