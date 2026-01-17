/**
 * DEVELOPER GUIDE - SchoolFlow v4.0
 * Полная документация для разработчиков
 */

// ========================================
// 1. ИНИЦИАЛИЗАЦИЯ ПРИЛОЖЕНИЯ
// ========================================

// Приложение инициализируется автоматически при загрузке
// Порядок загрузки:
// 1. HTML парсинг
// 2. CSS загрузка
// 3. api.js (API клиент) 
// 4. script.js (основная логика)
// 5. Инициализация Service Worker
// 6. Инициализация PWA

// Точка входа находится в script.js:
// window.addEventListener('DOMContentLoaded', ...)

// ========================================
// 2. API КЛИЕНТ
// ========================================

// Используется глобальный экземпляр: window.SF_API

// Примеры использования:

// Логин
window.SF_API.login('007', 'Администратор')
    .then(response => {
        console.log('Вошли как:', response.user.name);
        // Токен автоматически сохраняется
    })
    .catch(error => {
        console.error('Ошибка входа:', error);
        // Работает с кэшем, если нет интернета
    });

// Получение данных
const tasks = await window.SF_API.getTasks('5А');
const user = await window.SF_API.getUser('user123');

// Массовые операции
const users = await window.SF_API.batchGetUsers(['001', '002', '003']);

// Синхронизация
window.SF_API.startAutoSync(30000); // каждые 30 секунд

// ========================================
// 3. СИСТЕМА БАЗ ДАННЫХ
// ========================================

// LocalStorage (легкие данные)
const DB = {
    users: [], // Активные пользователи
    tasks: [], // Задания
    chat: [],  // Сообщения
    currentUser: null
};

// Сохранение:
function saveDB() {
    localStorage.setItem('sf_os_v4_users', JSON.stringify(DB.users));
    localStorage.setItem('sf_os_v4_tasks', JSON.stringify(DB.tasks));
    localStorage.setItem('sf_os_v4_chat', JSON.stringify(DB.chat));
}

// IndexedDB (большие объемы данных)
// Автоматически инициализируется для кэширования
// Поддерживает миллионы записей

// ========================================
// 4. СИСТЕМА СИНХРОНИЗАЦИИ
// ========================================

// SYNC_SYSTEM обеспечивает батчинг операций:

SYNC_SYSTEM.queueWrite({
    type: 'user_update',
    userId: 'user123',
    data: { score: 100 }
});

// Автоматически отправляется батчем каждые 500ms
// На сервере: POST /api/sync { batch: [...] }

// Real-time синхронизация:
SYNC_SYSTEM.broadcastChange('user_score_updated', {
    userId: 'user123',
    newScore: 100
});

// Слушание изменений:
window.addEventListener('db-change', (e) => {
    console.log('Данные изменились:', e.detail.type);
});

// ========================================
// 5. ДОБАВЛЕНИЕ НОВОГО ФУНКЦИОНАЛА
// ========================================

// Пример: Добавление новой страницы/экрана

// 1. Добавить в HTML:
/*
<div id="my-screen" class="screen">
    <h1>Мой экран</h1>
    <div id="content"></div>
</div>
*/

// 2. Добавить в навигацию:
/*
<div class="nav-item" data-screen="my-screen">
    <i class="fas fa-star"></i>
    <span>Мой экран</span>
</div>
*/

// 3. Добавить обработчик в script.js:
function renderMyScreen() {
    const content = document.getElementById('content');
    
    // Получить данные
    const data = await window.SF_API.getMyData();
    
    // Отобразить
    content.innerHTML = `
        <div class="grid-layout">
            ${data.map(item => `
                <div class="card">
                    <h3>${item.title}</h3>
                    <p>${item.description}</p>
                </div>
            `).join('')}
        </div>
    `;
}

// 4. Добавить в список рендеров при переключении
// Найти скрипт handleScreenSwitch и добавить:
// if (screen === 'my-screen') renderMyScreen();

// ========================================
// 6. СТИЛИЗАЦИЯ
// ========================================

// CSS использует CSS переменные для тем:

/*
:root {
    --primary: #4f46e5;
    --primary-dark: #4338ca;
    --secondary: #ec4899;
    --success: #10b981;
    --danger: #ef4444;
    --bg-body: #f3f4f6;
    --bg-panel: #ffffff;
    --text-main: #111827;
    --radius-md: 12px;
    --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

[data-theme="high"] {
    --primary: #D4AF37;
    --bg-body: #050505;
    --text-main: #E5E7EB;
}
*/

// Использование:
const element = document.createElement('div');
element.style.background = 'var(--bg-panel)';
element.style.color = 'var(--text-main)';

// ========================================
// 7. ПРОИЗВОДИТЕЛЬНОСТЬ & ОПТИМИЗАЦИЯ
// ========================================

// Ленивая загрузка данных:
const DB = {
    users: null,
    
    loadUsers() {
        if (!this.users) {
            this.users = JSON.parse(localStorage.getItem('sf_os_v4_users')) || [];
        }
        return this.users;
    }
};

// Батчинг запросов:
const BATCH_SIZE = 100;
async function loadUsersInBatches(userIds) {
    const batches = [];
    for (let i = 0; i < userIds.length; i += BATCH_SIZE) {
        batches.push(
            window.SF_API.batchGetUsers(userIds.slice(i, i + BATCH_SIZE))
        );
    }
    return Promise.all(batches);
}

// Кэширование результатов:
const cache = new Map();

function getCached(key, fetchFn, ttl = 300000) { // 5 минут
    if (cache.has(key)) {
        const { data, timestamp } = cache.get(key);
        if (Date.now() - timestamp < ttl) {
            return Promise.resolve(data);
        }
    }
    return fetchFn().then(data => {
        cache.set(key, { data, timestamp: Date.now() });
        return data;
    });
}

// ========================================
// 8. ОБРАБОТКА ОШИБОК
// ========================================

// Глобальный обработчик ошибок:
window.addEventListener('error', (event) => {
    console.error('❌ Критическая ошибка:', event.error);
    
    // Отправить на сервер для анализа
    window.SF_API.request('POST', '/errors', {
        message: event.error.message,
        stack: event.error.stack,
        userAgent: navigator.userAgent
    }).catch(() => {});
});

// Обработка ошибок в Promises:
window.addEventListener('unhandledrejection', (event) => {
    console.error('❌ Promise ошибка:', event.reason);
});

// ========================================
// 9. ТЕСТИРОВАНИЕ
// ========================================

// Функция для создания тестовых данных:
function createTestData() {
    const users = [];
    for (let i = 0; i < 1000; i++) {
        users.push({
            id: `user_${i}`,
            name: `Ученик ${i}`,
            role: i % 10 === 0 ? 'teacher' : 'student',
            score: Math.floor(Math.random() * 1000),
            coins: Math.floor(Math.random() * 500)
        });
    }
    DB.users = users;
    saveDB();
    console.log(`✅ Создано ${users.length} тестовых пользователей`);
}

// Функция для мониторинга производительности:
function monitorPerformance() {
    const metrics = {
        loadTime: performance.timing.loadEventEnd - performance.timing.navigationStart,
        renderTime: performance.now(),
        memoryUsage: performance.memory?.usedJSHeapSize
    };
    
    console.table(metrics);
    
    if (window.SF_API) {
        window.SF_API.request('POST', '/telemetry', metrics).catch(() => {});
    }
}

// Запуск после загрузки:
// window.addEventListener('load', monitorPerformance);

// ========================================
// 10. РАЗВЕРТЫВАНИЕ И МАСШТАБИРОВАНИЕ
// ========================================

// Для развертывания на сервер:

/*
ВАРИАНТ 1: Статический хостинг
- GitHub Pages
- Vercel
- Netlify
- AWS S3 + CloudFront

Команда: git push
*/

/*
ВАРИАНТ 2: С Node.js бэкендом
- Создать express приложение
- Подключить PostgreSQL
- Настроить WebSocket для real-time
- Развернуть на Heroku/Railway/AWS

Структура:
/backend
  /src
    /routes
      - auth.js
      - users.js
      - tasks.js
    /models
      - User.js
      - Task.js
    - server.js
*/

/*
ВАРИАНТ 3: Микросервисы (10M+ пользователей)
- API Gateway (Kong/Traefik)
- Service 1: Authentication
- Service 2: Classroom
- Service 3: Analytics
- Service 4: Chat
- Message Queue: RabbitMQ/Kafka
- Cache: Redis
- DB: PostgreSQL + Sharding
- Container: Docker + Kubernetes
*/

// ========================================
// 11. ПОЛЕЗНЫЕ КОМАНДЫ
// ========================================

// Очистить кэш
localStorage.clear();
indexedDB.deleteDatabase('SchoolFlow_v4');

// Получить все активные пользователи
console.table(DB.loadUsers());

// Проверить размер LocalStorage
const storageSize = new Blob(Object.values(localStorage)).size;
console.log(`Размер хранилища: ${(storageSize / 1024).toFixed(2)} KB`);

// Отправить диагностику
window.SF_API.request('POST', '/diagnostics', {
    loadTime: performance.now(),
    storageSize: storageSize,
    userCount: DB.loadUsers().length,
    online: navigator.onLine
});

console.log('✅ SchoolFlow v4.0 готова!');
