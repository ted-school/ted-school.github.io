#!/bin/bash

# 🎓 TedSchoolflow - Быстрый Запуск
# Этот скрипт запускает полное приложение для школьников

echo "🚀 TedSchoolflow - Платформа Онлайн Обучения"
echo "================================================"
echo ""

# Проверка структуры проекта
echo "📁 Проверка структуры проекта..."
if [ -d "frontend" ] && [ -d "backend" ]; then
    echo "✅ Структура проекта в порядке"
else
    echo "❌ Ошибка: папки frontend/backend не найдены"
    exit 1
fi

echo ""
echo "📖 ОПЦИИ ЗАПУСКА:"
echo "================================================"
echo "1. Открыть веб-приложение в браузере"
echo "2. Запустить Python Analytics API"
echo "3. Показать информацию о проекте"
echo "4. Выход"
echo ""

read -p "Выберите опцию (1-4): " choice

case $choice in
    1)
        echo ""
        echo "📱 Открытие веб-приложения..."
        echo "🌐 Веб-интерфейс для школьников находится в: frontend/index.html"
        echo ""
        echo "Запуск локального сервера на порту 8080..."
        python3 -m http.server 8080 --directory .
        ;;
    2)
        echo ""
        echo "🔧 Запуск Python Analytics API..."
        echo ""
        echo "Проверка зависимостей..."
        python3 -c "import fastapi; import uvicorn; import jwt" 2>/dev/null
        
        if [ $? -ne 0 ]; then
            echo "⚠️  Требуются зависимости. Установка..."
            pip3 install fastapi uvicorn pyjwt
        fi
        
        echo ""
        echo "✅ Запуск API на http://localhost:8000"
        echo "📚 Документация доступна на http://localhost:8000/docs"
        echo ""
        python3 backend/python_analytics_api.py
        ;;
    3)
        echo ""
        echo "📚 ИНФОРМАЦИЯ О ПРОЕКТЕ:"
        echo "================================================"
        echo "Название: TedSchoolflow"
        echo "Описание: Платформа онлайн-обучения для школьников"
        echo ""
        echo "📁 Структура:"
        echo "  • frontend/ - Веб-приложение (HTML, CSS, JS)"
        echo "  • backend/ - Серверные компоненты (Python, C#, C++)"
        echo "  • docs/ - Документация и гайды"
        echo "  • assets/ - Ресурсы"
        echo ""
        echo "🎯 Возможности:"
        echo "  ✅ Учебники по разным предметам"
        echo "  ✅ Интерактивные тесты"
        echo "  ✅ Образовательные игры"
        echo "  ✅ Отслеживание прогресса"
        echo "  ✅ Аналитика для учителей"
        echo "  ✅ ML предсказания отсева"
        echo ""
        echo "🛠️  Технологии:"
        echo "  • Frontend: HTML5, CSS3, JavaScript ES6+"
        echo "  • Backend: Python (FastAPI), C# (ASP.NET Core), C++"
        echo "  • База: SQLite / PostgreSQL"
        echo "  • ML: scikit-learn"
        echo ""
        echo "📖 Документация:"
        echo "  • README_READY.md - Полное описание"
        echo "  • docs/MULTISTACK_ARCHITECTURE.md - Архитектура"
        echo "  • docs/INTEGRATION_GUIDE.md - Интеграция"
        echo ""
        ;;
    4)
        echo "👋 До встречи!"
        exit 0
        ;;
    *)
        echo "❌ Неверный выбор. Выход."
        exit 1
        ;;
esac
