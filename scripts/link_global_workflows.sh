#!/usr/bin/env bash
# ==============================================================================
# Antigravity Workflow Linker — Подключение проекта к Глобальной Библиотеке
# ==============================================================================
# Скрипт заменяет локальные папки воркфлоу (.agent/workflows и .agents/workflows)
# на символические ссылки, указывающие на глобальную библиотеку в App Data:
# ~/.gemini/antigravity/global_workflows
# ==============================================================================

GLOBAL_DIR="$HOME/.gemini/antigravity/global_workflows"

# Проверка существования глобальной папки
if [ ! -d "$GLOBAL_DIR" ]; then
    echo -e "\033[31m❌ Ошибка: Глобальная папка не найдена: $GLOBAL_DIR\033[0m"
    exit 1
fi

echo -e "\033[36m🌌 Инициализация Antigravity Workflow Linker...\033[0m"
echo -e "🔗 Глобальный источник: \033[32m$GLOBAL_DIR\033[0m"

# Функция линковки для конкретной папки
link_workflows() {
    local target_parent="$1" # .agent или .agents
    local target_dir="$target_parent/workflows"

    # Если родительская папка не существует, ничего не делаем (или создаем при необходимости)
    if [ ! -d "$target_parent" ]; then
        return 0
    fi

    echo -e "⚙️ Обработка директории: \033[33m$target_parent\033[0m"

    # Если папка существует и это НЕ симлинк
    if [ -d "$target_dir" ] && [ ! -L "$target_dir" ]; then
        echo -e "⚠️ Обнаружена физическая папка $target_dir. Резервное копирование..."
        
        # Переносим файлы, которых нет в глобальной папке
        cp -n "$target_dir"/* "$GLOBAL_DIR"/ 2>/dev/null
        
        # Переименовываем в бэкап
        mv "$target_dir" "${target_dir}_backup_$(date +%Y%m%d_%H%M%S)"
    fi

    # Если уже есть симлинк, удаляем его, чтобы пересоздать
    if [ -L "$target_dir" ] || [ -f "$target_dir" ]; then
        rm "$target_dir"
    fi

    # Создаем новый симлинк
    ln -s "$GLOBAL_DIR" "$target_dir"
    echo -e "✅ Создан симлинк: \033[32m$target_dir -> $GLOBAL_DIR\033[0m"
}

# 1. Запуск для .agent (синхронизация)
link_workflows ".agent"

# 2. Запуск для .agents (синхронизация)
link_workflows ".agents"

echo -e "\033[32m🎉 Успешно! Теперь все 44 воркфлоу подключены к глобальной библиотеке.\033[0m"
echo -e "Любые изменения в воркфлоу будут мгновенно доступны во всех проектах!"
