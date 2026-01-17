# SchoolFlow OS - Примеры Использования

## 1. Использование системы многоязычности

```javascript
// Установить язык интерфейса
i18n.setLanguage('en'); // 'ru', 'en', 'es'

// Получить перевод
const loginText = i18n.t('auth.login');
console.log(loginText); // "Вход в систему" или "Sign In"

// Обновить весь интерфейс
i18n.updatePageLanguage();

// Слушатель для селектора языка
document.getElementById('language-selector').addEventListener('change', (e) => {
  i18n.setLanguage(e.target.value);
  showToast('Язык изменён');
});
```

---

## 2. Регистрация ученика

```javascript
// HTML форма
<form id="student-registration">
  <input type="text" id="r-name" placeholder="Имя Фамилия" required>
  <input type="email" id="r-email" placeholder="Email" required>
  <input type="password" id="r-password" placeholder="Пароль" required>
  <input type="text" id="r-class" placeholder="Класс (5А, 10Б)" required>
  <button type="submit">Регистрация</button>
</form>

// JavaScript обработка
document.getElementById('student-registration').addEventListener('submit', (e) => {
  e.preventDefault();

  const data = {
    name: document.getElementById('r-name').value,
    email: document.getElementById('r-email').value,
    password: document.getElementById('r-password').value,
    classStr: document.getElementById('r-class').value.toUpperCase(),
    role: 'student'
  };

  // Валидация
  const validation = authSystem.validateStudentRegistration(data);

  if (!validation.valid) {
    validation.errors.forEach(err => showToast(err, 'danger'));
    return;
  }

  // Сохраняем пользователя
  const user = {
    id: 'student_' + Date.now(),
    ...data,
    password_hash: authSystem.hashPassword(data.password),
    created_at: new Date().toISOString(),
    email_verified: false // Нужна верификация по email
  };

  const users = JSON.parse(localStorage.getItem('sf_users')) || [];
  users.push(user);
  localStorage.setItem('sf_users', JSON.stringify(users));

  showToast('✅ Профиль создан! Подтвердите Email.', 'success');

  // В реальности: отправить письмо с ссылкой верификации
  // POST /api/auth/send-verification-email
});
```

---

## 3. Регистрация учителя - Вариант 1 (Секретный код)

```javascript
// HTML форма для учителя
<form id="teacher-registration-code">
  <input type="text" id="t-name" placeholder="ФИО" required>
  <input type="email" id="t-email" placeholder="Email" required>
  <input type="password" id="t-password" placeholder="Пароль" required>
  <input type="text" id="t-code" placeholder="Секретный код учителя" required>
  <button type="submit">Регистрация как Учитель</button>
</form>

// Обработка
document.getElementById('teacher-registration-code').addEventListener('submit', (e) => {
  e.preventDefault();

  const data = {
    name: document.getElementById('t-name').value,
    email: document.getElementById('t-email').value,
    password: document.getElementById('t-password').value,
    teacherCode: document.getElementById('t-code').value,
    role: 'teacher',
    method: 'code'
  };

  const validation = authSystem.validateTeacherRegistration(data);

  if (!validation.valid) {
    validation.errors.forEach(err => showToast(err, 'danger'));
    return;
  }

  const user = {
    id: 'teacher_' + Date.now(),
    ...data,
    password_hash: authSystem.hashPassword(data.password),
    teacher_verified: true,
    created_at: new Date().toISOString()
  };

  const users = JSON.parse(localStorage.getItem('sf_users')) || [];
  users.push(user);
  localStorage.setItem('sf_users', JSON.stringify(users));

  showToast('✅ Учитель зарегистрирован!', 'success');
});
```

---

## 4. Регистрация учителя - Вариант 2 (Проверка по возрасту)

```javascript
// HTML форма
<form id="teacher-registration-age">
  <input type="text" id="t-name" placeholder="ФИО" required>
  <input type="email" id="t-email" placeholder="Email" required>
  <input type="password" id="t-password" placeholder="Пароль" required>
  <input type="date" id="t-birth" placeholder="Дата рождения" required>
  <p>⚠️ Требуется быть старше 18 лет для регистрации учителем</p>
  <button type="submit">Регистрация как Учитель</button>
</form>

// Обработка
document.getElementById('teacher-registration-age').addEventListener('submit', (e) => {
  e.preventDefault();

  const data = {
    name: document.getElementById('t-name').value,
    email: document.getElementById('t-email').value,
    password: document.getElementById('t-password').value,
    birthDate: document.getElementById('t-birth').value,
    role: 'teacher',
    method: 'age'
  };

  const validation = authSystem.validateTeacherRegistration(data);

  if (!validation.valid) {
    validation.errors.forEach(err => showToast(err, 'danger'));
    return;
  }

  const age = authSystem.checkTeacherAge(data.birthDate);

  const user = {
    id: 'teacher_' + Date.now(),
    ...data,
    password_hash: authSystem.hashPassword(data.password),
    age: age,
    teacher_verified: true,
    created_at: new Date().toISOString()
  };

  const users = JSON.parse(localStorage.getItem('sf_users')) || [];
  users.push(user);
  localStorage.setItem('sf_users', JSON.stringify(users));

  showToast(`✅ Добро пожаловать, учитель (${age} лет)!`, 'success');
});
```

---

## 5. Отслеживание прогресса при чтении книги

```javascript
// Когда пользователь открывает книгу
function openBook(bookId, bookUrl) {
  const bookElement = contentManager.embedBook(bookId, bookUrl, 'pdf');
  document.getElementById('content-area').appendChild(bookElement);

  // Логируем событие
  analytics.logEvent('book_opened', {
    bookId,
    timestamp: Date.now()
  });
}

// Когда закрывает книгу
function closeBook(sessionId) {
  const result = progressTracker.endSession(sessionId);

  const stats = progressTracker.getStats(DB.currentUser.id, 'book');

  showToast(`
    Сессия завершена!
    Время: ${result.duration} сек
    Засчитано: ${result.qualifies ? 'Да ✅' : 'Нет ❌'}
    Всего прочитано: ${stats.totalTime} минут
  `, 'success');

  analytics.logEvent('book_closed', {
    sessionId,
    duration: result.duration,
    qualifies: result.qualifies
  });
}
```

---

## 6. Встраивание игры и отслеживание

```javascript
// Открытие игры
function playGame(gameId, gameUrl) {
  const gameElement = contentManager.embedGame(gameId, gameUrl);
  document.getElementById('content-area').appendChild(gameElement);

  analytics.logEvent('game_started', { gameId });

  // Сообщение в iframe
  const iframe = document.querySelector(`#game_${gameId} iframe`);
  iframe.contentWindow.postMessage({
    type: 'init_session',
    userId: DB.currentUser.id,
    language: i18n.currentLanguage
  }, '*');
}

// Когда игра отправляет результаты (postMessage)
// Это обрабатывается в contentManager.setupMessageListener()
```

**Пример из внешней игры (как отправить результаты):**

```javascript
// Игра на другом домене отправляет результаты
window.parent.postMessage({
  type: 'game_end',
  data: {
    score: 8500,
    level: 5,
    achievements: ['speedrun', 'perfect_score']
  }
}, 'https://platform.com');
```

---

## 7. Система тестов

```javascript
// Данные теста (от учителя)
const testData = {
  testId: 'test_123',
  title: 'Тест по Географии',
  timeLimit: 30, // минут
  questions: [
    {
      id: 'q1',
      text: 'Столица России?',
      type: 'multiple_choice',
      options: ['Москва', 'Санкт-Петербург', 'Казань', 'Новосибирск'],
      correctAnswer: 'Москва'
    },
    {
      id: 'q2',
      text: 'Сколько материков на Земле?',
      type: 'short_answer',
      correctAnswer: '7'
    }
  ]
};

// Начать тест
const testHtml = testSystem.startTest(
  testData.testId,
  testData.questions,
  testData.timeLimit
);

document.getElementById('content-area').innerHTML = testHtml;

// Система автоматически:
// 1. Отсчитывает время
// 2. Записывает ответы
// 3. Предупреждает за 5 минут
// 4. Автоматически сдает если время истекло
```

---

## 8. Панель учителя - Просмотр статистики

```javascript
// Получить статистику для класса
function showClassStats(classId) {
  const stats = analytics.getTeacherStats(classId);

  let html = `
    <div class="teacher-stats">
      <h2>Статистика класса</h2>
      <div class="stat-card">
        <h3>Всего студентов</h3>
        <p>${stats.totalStudents}</p>
      </div>
      <div class="stat-card">
        <h3>Активных сегодня</h3>
        <p>${stats.activeToday}</p>
      </div>
      <div class="stat-card">
        <h3>Общее время чтения</h3>
        <p>${Math.round(stats.totalReadingTime / 60)} минут</p>
      </div>
      <div class="stat-card">
        <h3>Общее время игр</h3>
        <p>${Math.round(stats.totalGameTime / 60)} минут</p>
      </div>
      <div class="stat-card">
        <h3>Средняя оценка по тестам</h3>
        <p>${stats.avgTestScore.toFixed(1)}%</p>
      </div>
    </div>
  `;

  document.getElementById('stats-area').innerHTML = html;
}
```

---

## 9. Логирование всех действий

```javascript
// Все действия автоматически логируются
// Примеры логирования:

analytics.logEvent('login', {
  userId: 'user_123',
  role: 'student'
});

analytics.logEvent('book_activity', {
  bookId: 'book_456',
  action: 'reading',
  duration: 1200
});

analytics.logEvent('game_activity', {
  gameId: 'game_789',
  score: 5000,
  level: 3
});

analytics.logEvent('test_submitted', {
  testId: 'test_101',
  score: 85,
  duration: 1800
});
```

---

## 10. Переключение темы

```javascript
// HTML селектор тем
<select id="theme-selector">
  <option value="auto">Автоматически (по классу)</option>
  <option value="elementary">Elementary (Rainbow)</option>
  <option value="middle">Middle (Glass)</option>
  <option value="high">High (Cyber)</option>
</select>

// Обработка
document.getElementById('theme-selector').addEventListener('change', (e) => {
  const theme = e.target.value;
  document.body.setAttribute('data-theme', theme);
  localStorage.setItem('sf_theme', theme);
  showToast('Тема изменена');
});
```

---

## 11. Безопасные операции

```javascript
// Валидация перед отправкой
function secureSubmit(data, endpoint) {
  // 1. Валидация
  if (!data.userId) {
    showToast('Ошибка: не авторизованы', 'danger');
    return;
  }

  // 2. Санитизация
  data.text = escapeHtml(data.text);

  // 3. Отправка с JWT токеном
  fetch(`/api${endpoint}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getAuthToken()}`
    },
    body: JSON.stringify(data)
  })
  .then(r => r.json())
  .then(result => {
    if (result.success) {
      showToast('✅ Успешно', 'success');
    } else {
      showToast('❌ ' + result.error, 'danger');
    }
  })
  .catch(err => {
    showToast('Сетевая ошибка', 'danger');
  });
}
```

---

## 12. Полный цикл: Ученик читает книгу

```javascript
// 1. Открывает библиотеку
function browsLibrary() {
  const books = [
    { id: 'book_1', title: 'Война и Мир', url: '/books/ww.pdf', tier: 'high' },
    { id: 'book_2', title: 'Азбука', url: '/books/abc.pdf', tier: 'elementary' }
  ];

  let html = '<div class="library">';
  books.forEach(book => {
    html += `
      <div class="book-card">
        <h3>${book.title}</h3>
        <button onclick="openBookForReading('${book.id}', '${book.url}')">
          Читать
        </button>
      </div>
    `;
  });
  html += '</div>';

  document.getElementById('content').innerHTML = html;
}

// 2. Открывает книгу для чтения
function openBookForReading(bookId, bookUrl) {
  const sessionId = progressTracker.startBookSession(bookId);
  
  const bookElement = contentManager.embedBook(bookId, bookUrl, 'pdf');
  document.getElementById('content').innerHTML = '';
  document.getElementById('content').appendChild(bookElement);

  analytics.logEvent('book_opened', {
    bookId,
    sessionId,
    time: Date.now()
  });

  showToast('📖 Книга открыта. Время отсчитывается...', 'info');
}

// 3. Закрывает книгу (после ≥15 минут)
function closeReading(sessionId) {
  const result = progressTracker.endSession(sessionId);

  if (result.qualifies) {
    // Ученик получает награду за достаточное время чтения
    DB.currentUser.coins += 10;
    DB.currentUser.rating_score += 5;
    saveUser();

    showToast('🎉 Поздравляем! Вы получили награду за чтение!', 'success');
  } else {
    showToast(`⏱️ Нужно читать минимум 15 минут (прочитали ${Math.round(result.duration / 60)} мин)`, 'warning');
  }

  analytics.logEvent('book_closed', {
    sessionId,
    duration: result.duration,
    rewarded: result.qualifies
  });

  // Обновляем UI
  updateProfileUI();
}

// 4. Учитель видит отчет
function teacherViewReport() {
  const stats = analytics.getTeacherStats('class_5a');
  
  console.log(`
    📊 Отчет по классу 5А:
    - Студентов: ${stats.totalStudents}
    - Всего прочитано: ${Math.round(stats.totalReadingTime / 60)} минут
    - Среднее время игр: ${Math.round(stats.totalGameTime / stats.totalStudents / 60)} минут
    - Средняя оценка: ${stats.avgTestScore}%
  `);
}
```

---

## Резюме: Что реализовано

✅ **Многоязычность** - переключение языка в реальном времени
✅ **Регистрация ученика** - с валидацией email и пароля
✅ **Регистрация учителя** - с двумя методами проверки (код + возраст)
✅ **Отслеживание книг** - heartbeat каждые 30 сек, минимум 15 мин для засчета
✅ **Отслеживание игр** - через postMessage с безопасностью
✅ **Тестирование** - с таймером, автоматической сдачей и логированием
✅ **Панель учителя** - статистика по классу и студентам
✅ **Безопасность** - валидация, санитизация, логирование
✅ **Аналитика** - полное логирование всех действий

**Далее нужно реализовать backend на Node.js/Python!**
