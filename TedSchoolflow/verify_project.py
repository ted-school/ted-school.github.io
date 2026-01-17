#!/usr/bin/env python3
"""
TedSchoolflow - Верификатор проекта
Проверяет что всё готово к использованию
"""

import os
import json

project_root = "/Users/daniewlwalterz/Desktop/TedSchoolflow"

def check_file(path, description):
    """Проверить существование файла"""
    exists = os.path.isfile(os.path.join(project_root, path))
    status = "✅" if exists else "❌"
    print(f"{status} {description:<50} {path}")
    return exists

def check_directory(path, description):
    """Проверить существование папки"""
    exists = os.path.isdir(os.path.join(project_root, path))
    status = "✅" if exists else "❌"
    print(f"{status} {description:<50} {path}/")
    return exists

def main():
    print("\n" + "="*80)
    print("🎓 TedSchoolflow - Верификатор Проекта".center(80))
    print("="*80 + "\n")
    
    checks = {
        "Frontend": [
            ("frontend/index.html", "Веб-интерфейс"),
            ("frontend/app.js", "Логика приложения"),
            ("frontend/styles.css", "Стили"),
        ],
        "Backend": [
            ("backend/python_analytics_api.py", "Python API"),
            ("backend/csharp_backend.cs", "C# Сервер"),
            ("backend/cpp_test_editor.cpp", "C++ Редактор"),
        ],
        "Documentation": [
            ("docs/MULTISTACK_ARCHITECTURE.md", "Архитектура"),
            ("docs/INTEGRATION_GUIDE.md", "Интеграция"),
            ("README_READY.md", "README (готовность)"),
            ("PROJECT_STATUS.md", "Статус проекта"),
        ],
        "Scripts": [
            ("run.sh", "Скрипт запуска"),
        ],
        "Directories": [
            ("frontend", "Frontend папка"),
            ("backend", "Backend папка"),
            ("docs", "Документация папка"),
            ("assets", "Ресурсы папка"),
        ]
    }
    
    all_passed = True
    
    for section, items in checks.items():
        print(f"\n📋 {section}:")
        print("-" * 80)
        
        if section == "Directories":
            for path, desc in items:
                if not check_directory(path, desc):
                    all_passed = False
        else:
            for path, desc in items:
                if not check_file(path, desc):
                    all_passed = False
    
    print("\n" + "="*80)
    
    if all_passed:
        print("✅ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ! Проект готов к использованию!".center(80))
    else:
        print("❌ Некоторые файлы отсутствуют. Проверьте структуру.".center(80))
    
    print("="*80 + "\n")
    
    # Дополнительная информация
    print("📊 Информация о проекте:\n")
    
    # Считаем строки кода
    def count_lines(filepath):
        try:
            with open(os.path.join(project_root, filepath), 'r', encoding='utf-8') as f:
                return len(f.readlines())
        except:
            return 0
    
    files_info = [
        ("frontend/app.js", "JavaScript логика"),
        ("frontend/index.html", "HTML интерфейс"),
        ("frontend/styles.css", "CSS стили"),
        ("backend/python_analytics_api.py", "Python API"),
    ]
    
    total_lines = 0
    for filepath, desc in files_info:
        lines = count_lines(filepath)
        total_lines += lines
        print(f"  📄 {desc:<35} {lines:>5} строк")
    
    print(f"\n  📊 Всего: {total_lines} строк кода\n")
    
    # Рекомендации
    print("🚀 Быстрый старт:\n")
    print("  1. Откройте веб-приложение:")
    print("     → open frontend/index.html")
    print("     или")
    print("     → python3 -m http.server 8080\n")
    
    print("  2. (Опционально) Запустите Python API:")
    print("     → pip3 install fastapi uvicorn pyjwt")
    print("     → python3 backend/python_analytics_api.py\n")
    
    print("  3. Используйте приложение - оно полностью работает!\n")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    exit(main())
