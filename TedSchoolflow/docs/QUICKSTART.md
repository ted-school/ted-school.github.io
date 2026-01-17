# 🚀 QUICK START - SchoolFlow v4.0

## За 30 секунд до запуска

### Способ 1: Через браузер (самый быстрый)
```bash
# Просто откройте файл в браузере
open TedSchoolflow.html
# или
start TedSchoolflow.html  # Windows
xdg-open TedSchoolflow.html  # Linux
```

### Способ 2: Локальный сервер (рекомендуется для разработки)

**macOS/Linux:**
```bash
cd /Users/daniewlwalterz/Desktop/TedSchoolflow
python3 -m http.server 8000
# Откройте в браузере: http://localhost:8000/TedSchoolflow.html
```

**Windows (PowerShell):**
```powershell
cd C:\path\to\TedSchoolflow
python -m http.server 8000
```

**Node.js (если установлен):**
```bash
npm install -g http-server
cd /Users/daniewlwalterz/Desktop/TedSchoolflow
http-server -p 8000
```

## 📱 Тестирование на мобильных

### iOS
1. Откройте Safari → Адресная строка → `http://ваш-компьютер-ip:8000`
2. Нажмите "Поделиться" → "На главный экран"
3. Приложение установится как PWA

### Android
1. Откройте Chrome → адрес `http://ваш-компьютер-ip:8000`
2. Нажмите меню (⋯) → "Установить приложение"

## 🔐 Тестовые учетные данные

| Роль | ID | Пароль | Класс |
|------|-----|--------|-------|
| Администратор | 007 | (любой) | Admin |

### Создать новый аккаунт
1. Нажать "Нет аккаунта? Регистрация"
2. Заполнить форму
3. Выбрать роль (Ученик/Учитель)
4. Готово!

## 🎯 Основные функции для тестирования

### 👤 Профиль
- [ ] Смена аватара
- [ ] Смена рамки профиля
- [ ] Просмотр статистики

### 📚 Библиотека
- [ ] Просмотр ресурсов
- [ ] Чтение книг (добавление в прочитанное)
- [ ] Получение награды (баллы + монеты)

### ✅ Задания
- [ ] Просмотр списка заданий
- [ ] Отметить как выполненное
- [ ] Получить награду

### 💬 Чат класса
- [ ] Написать сообщение
- [ ] Просмотр истории
- [ ] Отправить сообщение учителю

### 🏆 Рейтинг
- [ ] Просмотр топ-50 учеников
- [ ] Ваше место в рейтинге
- [ ] Фильтр по классам

### 🛍️ Магазин
- [ ] Просмотр доступных товаров
- [ ] Покупка аватара (150 монет)
- [ ] Покупка рамки (500-1200 монет)
- [ ] Проверка инвентаря

### 🎮 Игры (если доступно)
- [ ] Запуск игры
- [ ] Получение награды за прохождение

### ⚙️ Настройки
- [ ] Смена темы (Elementary, Auto, High)
- [ ] Просмотр версии
- [ ] Выход из системы

## 🧪 Тестирование производительности

### Проверка скорости загрузки
```javascript
// Откройте консоль (F12) и введите:
performance.timing.loadEventEnd - performance.timing.navigationStart
// Результат должен быть < 2000ms
```

### Размер хранилища
```javascript
// В консоли:
const size = new Blob(Object.values(localStorage)).size;
console.log(`LocalStorage: ${(size/1024).toFixed(2)} KB`);
```

### Количество пользователей в БД
```javascript
// В консоли:
console.log(`Users: ${DB.loadUsers().length}`);
console.log(`Tasks: ${DB.loadTasks().length}`);
```

## 🌍 Тестирование офлайн режима

1. Загрузить приложение в Chrome
2. Открыть DevTools (F12) → Network → Offline
3. Приложение должно работать (из кэша)
4. Можно читать книги, просматривать рейтинг
5. При попытке синхронизации - ошибка (как и ожидается)

## 🐛 Отладка

### Включить логирование
```javascript
// В консоли (F12):
localStorage.setItem('DEBUG', 'true');
location.reload();
```

### Очистить все данные
```javascript
// В консоли:
localStorage.clear();
indexedDB.deleteDatabase('SchoolFlow_v4');
location.reload();
```

### Проверить ошибки
```javascript
// В консоли:
console.log('Ошибки:', window.errors || []);
```

## 📊 Экспорт тестовых данных

```javascript
// В консоли:
const data = {
    users: DB.loadUsers(),
    tasks: DB.loadTasks(),
    chat: DB.chat || []
};
console.table(data);

// Скопировать и сохранить:
JSON.stringify(data, null, 2);
```

## 🔄 Обновление данных

### Загрузить новые данные с сервера (когда будет)
```javascript
// В консоли:
await window.SF_API.syncData({});
```

### Перезагрузить страницу с очисткой кэша
```javascript
Ctrl+Shift+R (Windows/Linux)
Cmd+Shift+R (macOS)
```

## 🚀 Развертывание на продакшене

### GitHub Pages (бесплатно)
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/ваш-username/schoolflow.git
git push -u origin main
```
Затем включить Pages в настройках репо.

### Vercel (рекомендуется)
```bash
npm install -g vercel
vercel
# Следуйте инструкциям
```

### AWS S3 + CloudFront
```bash
aws s3 cp . s3://schoolflow-bucket --recursive
```

## ❓ Часто задаваемые вопросы

**Q: Нужен ли интернет?**  
A: Нет, работает полностью офлайн. С интернетом синхронизирует данные.

**Q: Где хранятся данные?**  
A: В LocalStorage браузера (~5MB) и IndexedDB (неограниченно).

**Q: Как добавить своих учеников?**  
A: Через форму регистрации. Каждый создает свой аккаунт.

**Q: Как сброс данных?**  
A: В консоли: `localStorage.clear(); location.reload();`

**Q: Поддерживает ли мобильные?**  
A: Да! Responsive дизайн для всех размеров экранов.

## 📞 Нужна помощь?

1. Проверьте консоль (F12) на наличие ошибок
2. Очистите кэш и перезагрузите (Ctrl+Shift+R)
3. Попробуйте другой браузер
4. Проверьте интернет соединение
5. Создайте issue на GitHub

---

**Версия**: 4.0.0  
**Последнее обновление**: Январь 2026  
**Статус**: ✅ Ready to Use
