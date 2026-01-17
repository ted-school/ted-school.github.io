# SchoolFlow OS - Полная Архитектура Платформы
## Версия 4.0 Enterprise Edition

---

## 📋 1. ОБЩАЯ АРХИТЕКТУРА

### 1.1 Стек Технологий

**Frontend:**
- HTML5 + CSS3 (Responsive Design)
- JavaScript ES6+ (Vanilla, без фреймворков для легкости)
- Service Worker (PWA, офлайн режим)
- IndexedDB (локальное хранилище)

**Backend (рекомендуется):**
- Node.js + Express или Python + FastAPI
- PostgreSQL или MongoDB (база данных)
- Redis (кэширование сессий)
- JWT токены для авторизации

**Инфраструктура:**
- Docker контейнеризация
- NGINX reverse proxy
- SSL/TLS шифрование
- CDN для статических ресурсов

---

## 🏗️ 2. АРХИТЕКТУРА БАЗЫ ДАННЫХ

### 2.1 Таблица USERS (Пользователи)

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,  -- bcrypt хеш
    full_name VARCHAR(255) NOT NULL,
    role ENUM('student', 'teacher', 'admin') DEFAULT 'student',
    birth_date DATE,  -- для проверки возраста учителя
    teacher_code_verified BOOLEAN DEFAULT false,
    teacher_secret_code VARCHAR(255) UNIQUE,  -- учитель должен знать
    profile_avatar_url VARCHAR(255),
    language ENUM('ru', 'en', 'es') DEFAULT 'ru',
    theme ENUM('auto', 'elementary', 'middle', 'high') DEFAULT 'auto',
    created_at TIMESTAMP DEFAULT NOW(),
    last_login TIMESTAMP,
    email_verified BOOLEAN DEFAULT false,
    email_verification_token VARCHAR(255),
    is_active BOOLEAN DEFAULT true,
    school_id UUID REFERENCES schools(id),
    class_id UUID REFERENCES classes(id),
    coins INT DEFAULT 0,
    rating_score INT DEFAULT 0
);
```

### 2.2 Таблица SCHOOLS (Школы)

```sql
CREATE TABLE schools (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address VARCHAR(500),
    admin_id UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 2.3 Таблица CLASSES (Классы)

```sql
CREATE TABLE classes (
    id UUID PRIMARY KEY,
    school_id UUID REFERENCES schools(id),
    name VARCHAR(50) NOT NULL,  -- "5А", "10Б"
    teacher_id UUID REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 2.4 Таблица BOOKS (Книги)

```sql
CREATE TABLE books (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255),
    description TEXT,
    content_url VARCHAR(500),  -- ссылка на PDF или встроенный контент
    category VARCHAR(100),
    tier ENUM('elementary', 'middle', 'high') DEFAULT 'middle',
    estimated_read_time INT,  -- в минутах
    cover_image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 2.5 Таблица STUDENT_BOOK_PROGRESS (Прогресс чтения)

```sql
CREATE TABLE student_book_progress (
    id UUID PRIMARY KEY,
    student_id UUID REFERENCES users(id),
    book_id UUID REFERENCES books(id),
    status ENUM('not_started', 'reading', 'completed') DEFAULT 'not_started',
    pages_read INT DEFAULT 0,
    total_pages INT,
    time_spent_minutes INT DEFAULT 0,  -- суммарное время
    last_access_timestamp TIMESTAMP,
    completion_date TIMESTAMP,
    reading_sessions JSONB,  -- массив сессий: [{start, end, duration}]
    understanding_score INT,  -- тест на понимание (0-100)
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(student_id, book_id)
);
```

### 2.6 Таблица GAMES (Игры)

```sql
CREATE TABLE games (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    category VARCHAR(100),
    tier ENUM('elementary', 'middle', 'high') DEFAULT 'middle',
    game_url VARCHAR(500),  -- URL для встраивания (iframe)
    api_endpoint VARCHAR(500),  -- если результаты через API
    icon_url VARCHAR(500),
    min_session_time_minutes INT DEFAULT 15,  -- минимум для засчёта
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 2.7 Таблица STUDENT_GAME_PROGRESS (Прогресс игр)

```sql
CREATE TABLE student_game_progress (
    id UUID PRIMARY KEY,
    student_id UUID REFERENCES users(id),
    game_id UUID REFERENCES games(id),
    session_id VARCHAR(255) UNIQUE,
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP,
    duration_seconds INT,
    score INT,
    level_reached INT,
    achievements JSONB,  -- ["badge1", "badge2"]
    counted BOOLEAN DEFAULT false,  -- засчитано ли в статистику
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 2.8 Таблица TESTS (Тесты)

```sql
CREATE TABLE tests (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    teacher_id UUID REFERENCES users(id),
    class_id UUID REFERENCES classes(id),
    questions JSONB,  -- массив вопросов с ответами
    external_api_url VARCHAR(500),  -- если внешний API
    iframe_url VARCHAR(500),  -- если встроенный iframe
    max_score INT DEFAULT 100,
    time_limit_minutes INT,
    due_date TIMESTAMP,
    is_published BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 2.9 Таблица TEST_RESULTS (Результаты тестов)

```sql
CREATE TABLE test_results (
    id UUID PRIMARY KEY,
    test_id UUID REFERENCES tests(id),
    student_id UUID REFERENCES users(id),
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP,
    duration_seconds INT,
    score INT,
    max_score INT,
    answers JSONB,  -- ответы студента
    status ENUM('in_progress', 'completed', 'submitted') DEFAULT 'in_progress',
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(test_id, student_id)
);
```

### 2.10 Таблица ACTIVITY_LOG (Логирование активности)

```sql
CREATE TABLE activity_log (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    action_type ENUM(
        'login', 'logout', 
        'book_opened', 'book_closed', 
        'game_started', 'game_ended',
        'test_started', 'test_submitted',
        'profile_updated'
    ),
    resource_type VARCHAR(50),  -- 'book', 'game', 'test'
    resource_id UUID,
    timestamp TIMESTAMP DEFAULT NOW(),
    ip_address INET,
    user_agent VARCHAR(500),
    duration_seconds INT,
    INDEX (user_id, timestamp)
);
```

### 2.11 Таблица TEACHER_STATS (Статистика учителя)

```sql
CREATE TABLE teacher_stats (
    id UUID PRIMARY KEY,
    teacher_id UUID REFERENCES users(id),
    class_id UUID REFERENCES classes(id),
    date DATE,
    total_active_students INT,
    avg_reading_time INT,
    avg_game_time INT,
    avg_test_score INT,
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(teacher_id, class_id, date)
);
```

---

## 🔐 3. СИСТЕМА АВТОРИЗАЦИИ И БЕЗОПАСНОСТИ

### 3.1 Процесс Регистрации УЧЕНИКА

```
1. Ученик заполняет форму:
   - Email
   - Пароль (минимум 8 символов, буквы+цифры)
   - Полное имя
   - Дата рождения (для возрастных ограничений)
   - Выбор класса

2. Backend проверяет:
   - Email уникален
   - Пароль соответствует требованиям
   - Возраст >= 6 лет (для учеников)

3. Отправляется email с ссылкой верификации:
   - Генерируется token: JWT с временем жизни 24 часа
   - Ссылка: https://platform.com/verify?token=XXX

4. Ученик подтверждает email
   - Удаляется verification_token
   - Устанавливается email_verified = true
   - Может логиниться
```

### 3.2 Процесс Регистрации УЧИТЕЛЯ

```
1. На форме регистрации выбирает "Я учитель"
   - Появляется поле: "Секретный код учителя" или "Дата рождения"

2. Вариант А - Секретный код:
   - Учитель вводит SECRET_TEACHER_CODE (установлено админом)
   - Backend проверяет: teacher_secret_code == входящий код
   - teacher_code_verified = true

3. Вариант B - Проверка по возрасту:
   - Учитель вводит дату рождения
   - Проверка: birth_date < NOW() - 18 лет
   - Отправляется email на одобрение админу

4. После верификации:
   - role = 'teacher'
   - Может создавать классы и отправлять тесты
```

### 3.3 JWT Токены

```javascript
// Access Token (15 минут)
{
  "sub": "user_id",
  "email": "teacher@example.com",
  "role": "teacher",
  "school_id": "school_123",
  "exp": 1234567890,
  "iat": 1234567000
}

// Refresh Token (7 дней)
{
  "sub": "user_id",
  "type": "refresh",
  "exp": 1234567890 + 604800
}
```

### 3.4 Защита от атак

```
1. CSRF защита: 
   - SameSite=Strict cookies
   - CSRF токены для POST запросов

2. XSS защита:
   - Все пользовательские данные экранируются
   - Content-Security-Policy заголовки

3. Защита iframe:
   - X-Frame-Options: DENY/SAMEORIGIN
   - Проверка Origin заголовка
   - Sandbox атрибуты для iframe

4. Rate limiting:
   - 5 попыток входа за 15 минут
   - 10 запросов в минуту на API

5. Хеширование пароля:
   - bcrypt с солью (cost factor 12)
```

---

## 📚 4. СИСТЕМА КНИГ

### 4.1 Встраивание Книг

```html
<!-- Вариант 1: PDF Viewer (PDF.js) -->
<iframe 
  id="pdf-reader"
  src="https://mozilla.github.io/pdf.js/web/viewer.html?file=/books/my-book.pdf"
  style="width:100%; height:600px; border:none;">
</iframe>

<!-- Вариант 2: EPUB Reader -->
<div id="epub-reader"></div>
<script>
  const reader = new ePub('/books/my-book.epub');
  reader.attach('epub-reader');
</script>

<!-- Вариант 3: HTML контент внутри платформы -->
<div id="book-content" class="book-viewer"></div>
```

### 4.2 Отслеживание Прогресса Чтения

```javascript
class BookTracker {
  constructor(studentId, bookId) {
    this.studentId = studentId;
    this.bookId = bookId;
    this.sessionStart = Date.now();
    this.isActive = true;
  }

  // Каждые 30 секунд отправляем heartbeat
  sendHeartbeat() {
    if (!this.isActive) return;
    
    const now = Date.now();
    const sessionDuration = (now - this.sessionStart) / 60000; // минуты
    
    fetch('/api/books/track-progress', {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({
        bookId: this.bookId,
        duration: sessionDuration,
        currentPage: this.getCurrentPage(),
        timestamp: now
      })
    });
  }

  // При закрытии книги
  endSession() {
    this.isActive = false;
    const totalTime = (Date.now() - this.sessionStart) / 60000;
    
    // Отправляем финальные данные
    fetch('/api/books/end-session', {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({
        bookId: this.bookId,
        totalTimeMinutes: totalTime,
        finalPage: this.getCurrentPage()
      })
    });
  }
}
```

### 4.3 Backend для отслеживания книг

```javascript
// POST /api/books/track-progress
router.post('/books/track-progress', authenticate, async (req, res) => {
  const { bookId, duration, currentPage } = req.body;
  const studentId = req.user.id;

  // Получаем или создаем прогресс
  let progress = await StudentBookProgress.findOne({ 
    student_id: studentId, 
    book_id: bookId 
  });

  if (!progress) {
    progress = new StudentBookProgress({
      student_id: studentId,
      book_id: bookId,
      status: 'reading',
      reading_sessions: []
    });
  }

  // Добавляем новую сессию
  const session = {
    start: new Date(Date.now() - duration * 60000),
    end: new Date(),
    duration: Math.round(duration)
  };

  progress.reading_sessions.push(session);
  progress.time_spent_minutes += Math.round(duration);
  progress.pages_read = currentPage;
  progress.last_access_timestamp = new Date();

  await progress.save();

  // Логируем активность
  await ActivityLog.create({
    user_id: studentId,
    action_type: 'book_activity',
    resource_type: 'book',
    resource_id: bookId,
    duration_seconds: Math.round(duration * 60)
  });

  res.json({ success: true, timeSpent: progress.time_spent_minutes });
});
```

---

## 🎮 5. СИСТЕМА ИГР

### 5.1 Встраивание Игр через iframe

```html
<!-- Встраивание игры -->
<div id="game-container">
  <iframe 
    id="game-iframe"
    src="https://games-server.com/embed?session_id=ABC123&token=JWT_TOKEN"
    sandbox="allow-scripts allow-same-origin allow-popups"
    style="width:100%; height:700px; border:none;">
  </iframe>
</div>

<script>
  class GameSessionManager {
    constructor(gameId) {
      this.gameId = gameId;
      this.sessionId = this.generateSessionId();
      this.startTime = Date.now();
      this.minSessionTime = 15 * 60 * 1000; // 15 минут в мс
      
      this.setupPostMessageListener();
      this.setupHeartbeat();
    }

    setupPostMessageListener() {
      window.addEventListener('message', (event) => {
        // Проверяем origin для безопасности
        if (event.origin !== 'https://games-server.com') return;
        
        const { type, data } = event.data;
        
        if (type === 'game_score') {
          this.handleGameScore(data.score, data.level);
        }
        if (type === 'game_end') {
          this.endSession(data);
        }
      });
    }

    setupHeartbeat() {
      setInterval(() => {
        if (!this.isActive) return;
        
        const iframe = document.getElementById('game-iframe');
        iframe.contentWindow.postMessage({
          type: 'heartbeat',
          sessionId: this.sessionId
        }, 'https://games-server.com');
      }, 10000);
    }

    endSession(result) {
      const duration = (Date.now() - this.startTime) / 1000; // секунды
      const qualifies = duration >= (this.minSessionTime / 1000);

      fetch('/api/games/record-session', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: JSON.stringify({
          gameId: this.gameId,
          sessionId: this.sessionId,
          duration,
          score: result.score,
          level: result.level,
          achievements: result.achievements,
          counted: qualifies
        })
      });
    }

    generateSessionId() {
      return `session_${Date.now()}_${Math.random().toString(36)}`;
    }
  }

  // Инициализация
  const gameManager = new GameSessionManager(gameId);
</script>
```

### 5.2 Backend для игр

```javascript
// POST /api/games/record-session
router.post('/games/record-session', authenticate, async (req, res) => {
  const { gameId, sessionId, duration, score, level, achievements, counted } = req.body;
  const studentId = req.user.id;

  const minSessionMinutes = 15;

  // Создаем запись игровой сессии
  const session = new StudentGameProgress({
    student_id: studentId,
    game_id: gameId,
    session_id: sessionId,
    start_time: new Date(Date.now() - duration * 1000),
    end_time: new Date(),
    duration_seconds: duration,
    score: score,
    level_reached: level,
    achievements: achievements,
    counted: duration >= minSessionMinutes * 60 && counted
  });

  await session.save();

  // Если игра засчитана, обновляем рейтинг ученика
  if (session.counted) {
    const user = await User.findById(studentId);
    user.coins += Math.floor(score / 10); // награда за игру
    user.rating_score += 5;
    await user.save();
  }

  res.json({ 
    success: true, 
    counted: session.counted,
    reward: session.counted ? Math.floor(score / 10) : 0
  });
});
```

---

## 📝 6. СИСТЕМА ТЕСТОВ

### 6.1 Создание теста учителем

```javascript
// POST /api/tests/create
router.post('/tests/create', authenticate, authorize('teacher'), async (req, res) => {
  const { title, description, classId, questions, timeLimitMinutes, dueDate } = req.body;
  const teacherId = req.user.id;

  const test = new Test({
    title,
    description,
    teacher_id: teacherId,
    class_id: classId,
    questions: questions.map(q => ({
      id: uuidv4(),
      text: q.text,
      type: q.type, // 'multiple_choice', 'short_answer', 'essay'
      options: q.options,
      correct_answer: q.correctAnswer,
      points: q.points
    })),
    max_score: questions.reduce((sum, q) => sum + q.points, 0),
    time_limit_minutes: timeLimitMinutes,
    due_date: new Date(dueDate),
    is_published: false
  });

  await test.save();
  res.json({ success: true, testId: test.id });
});

// GET /api/tests/:testId (получить тест для прохождения)
router.get('/tests/:testId', authenticate, async (req, res) => {
  const { testId } = req.params;
  const studentId = req.user.id;

  const test = await Test.findById(testId);
  
  // Не показываем правильные ответы до сдачи теста
  const testForStudent = {
    id: test.id,
    title: test.title,
    description: test.description,
    timeLimit: test.time_limit_minutes,
    questions: test.questions.map(q => ({
      id: q.id,
      text: q.text,
      type: q.type,
      options: q.options // без правильного ответа!
    }))
  };

  res.json(testForStudent);
});
```

### 6.2 Прохождение теста

```javascript
class TestSession {
  constructor(testId, studentId) {
    this.testId = testId;
    this.studentId = studentId;
    this.startTime = Date.now();
    this.answers = {};
    this.setupTimeLimit();
  }

  setupTimeLimit() {
    // Получить лимит времени с бэка
    fetch(`/api/tests/${this.testId}`)
      .then(r => r.json())
      .then(test => {
        this.timeLimit = test.timeLimit * 60 * 1000;
        
        // Автоматически сдать если время истекло
        setTimeout(() => this.submitTest(), this.timeLimit);
        
        // Показывать предупреждение за 5 минут
        setTimeout(() => {
          alert('Осталось 5 минут!');
        }, this.timeLimit - 5 * 60 * 1000);
      });
  }

  recordAnswer(questionId, answer) {
    this.answers[questionId] = {
      answer: answer,
      timestamp: Date.now()
    };
  }

  async submitTest() {
    const duration = Date.now() - this.startTime;

    const response = await fetch('/api/tests/submit', {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({
        testId: this.testId,
        answers: this.answers,
        duration: Math.round(duration / 1000)
      })
    });

    const result = await response.json();
    
    // Показываем результат
    this.showResults(result);
  }

  showResults(result) {
    const percentage = (result.score / result.maxScore) * 100;
    
    alert(`
      Ваш результат: ${result.score}/${result.maxScore} (${percentage.toFixed(1)}%)
      Время прохождения: ${Math.floor(result.duration / 60)} минут
    `);
  }
}
```

### 6.3 Проверка и оценивание

```javascript
// POST /api/tests/submit
router.post('/tests/submit', authenticate, async (req, res) => {
  const { testId, answers, duration } = req.body;
  const studentId = req.user.id;

  const test = await Test.findById(testId);
  let score = 0;
  const detailedResults = [];

  // Проверяем каждый ответ
  for (const [questionId, studentAnswer] of Object.entries(answers)) {
    const question = test.questions.find(q => q.id === questionId);
    let isCorrect = false;

    if (question.type === 'multiple_choice') {
      isCorrect = studentAnswer.answer === question.correct_answer;
    } else if (question.type === 'short_answer') {
      // Проверка регулярным выражением или точное совпадение
      isCorrect = studentAnswer.answer.toLowerCase() === question.correct_answer.toLowerCase();
    }

    if (isCorrect) {
      score += question.points;
    }

    detailedResults.push({
      questionId,
      studentAnswer: studentAnswer.answer,
      correct: isCorrect,
      correctAnswer: question.correct_answer
    });
  }

  // Сохраняем результат
  const testResult = new TestResult({
    test_id: testId,
    student_id: studentId,
    start_time: new Date(Date.now() - duration * 1000),
    end_time: new Date(),
    duration_seconds: duration,
    score: score,
    max_score: test.max_score,
    answers: answers,
    status: 'completed'
  });

  await testResult.save();

  // Обновляем рейтинг ученика
  const user = await User.findById(studentId);
  const scorePercentage = (score / test.max_score) * 100;
  user.rating_score += Math.max(0, Math.floor(scorePercentage / 10));
  await user.save();

  res.json({
    success: true,
    score: score,
    maxScore: test.max_score,
    percentage: scorePercentage,
    detailedResults: detailedResults
  });
});
```

---

## 🌐 7. МНОГОЯЗЫЧНОСТЬ

### 7.1 Система локализации

```javascript
// i18n.js
const translations = {
  ru: {
    auth: {
      login: 'Вход в систему',
      register: 'Регистрация',
      email: 'Email',
      password: 'Пароль',
      student: 'Я ученик',
      teacher: 'Я учитель',
      teacherCode: 'Секретный код учителя',
      age18: 'Вам должно быть 18+ для регистрации учителем'
    },
    menu: {
      dashboard: 'Главная',
      books: 'Библиотека',
      games: 'Игры',
      tests: 'Тесты',
      chat: 'Чат',
      profile: 'Профиль'
    }
  },
  en: {
    auth: {
      login: 'Login',
      register: 'Register',
      email: 'Email',
      password: 'Password',
      student: 'I am a student',
      teacher: 'I am a teacher',
      teacherCode: 'Teacher Secret Code',
      age18: 'You must be 18+ to register as a teacher'
    },
    menu: {
      dashboard: 'Dashboard',
      books: 'Library',
      games: 'Games',
      tests: 'Tests',
      chat: 'Chat',
      profile: 'Profile'
    }
  }
};

class I18n {
  constructor() {
    this.currentLanguage = this.detectLanguage();
  }

  detectLanguage() {
    // Проверяем локальное хранилище
    let lang = localStorage.getItem('language');
    
    // Если нет - берем из браузера
    if (!lang) {
      lang = navigator.language.split('-')[0];
    }
    
    // Если язык не поддерживается - русский по умолчанию
    return translations[lang] ? lang : 'ru';
  }

  setLanguage(lang) {
    if (translations[lang]) {
      this.currentLanguage = lang;
      localStorage.setItem('language', lang);
      document.documentElement.lang = lang;
      this.updatePageLanguage();
    }
  }

  t(path) {
    // Переводит 'auth.login' -> translations.ru.auth.login
    const keys = path.split('.');
    let result = translations[this.currentLanguage];
    
    for (const key of keys) {
      result = result?.[key];
    }
    
    return result || path;
  }

  updatePageLanguage() {
    // Обновляет все элементы с data-i18n
    document.querySelectorAll('[data-i18n]').forEach(el => {
      el.textContent = this.t(el.dataset.i18n);
    });
  }
}

const i18n = new I18n();
```

### 7.2 HTML с поддержкой i18n

```html
<button id="btn-login" data-i18n="auth.login">Вход в систему</button>
<label data-i18n="auth.email">Email</label>
<select id="language-selector">
  <option value="ru">Русский</option>
  <option value="en">English</option>
  <option value="es">Español</option>
</select>

<script>
  // При загрузке страницы
  i18n.updatePageLanguage();

  // При смене языка
  document.getElementById('language-selector').addEventListener('change', (e) => {
    i18n.setLanguage(e.target.value);
  });
</script>
```

---

## 📊 8. ПАНЕЛЬ УЧИТЕЛЯ - ОТСЛЕЖИВАНИЕ ПРОГРЕССА

### 8.1 API для учителя

```javascript
// GET /api/teacher/class/:classId/students
router.get('/teacher/class/:classId/students', authenticate, authorize('teacher'), async (req, res) => {
  const { classId } = req.params;
  const teacherId = req.user.id;

  // Проверяем, что учитель преподает этот класс
  const classData = await Class.findOne({ id: classId, teacher_id: teacherId });
  if (!classData) return res.status(403).json({ error: 'Access denied' });

  const students = await User.find({ class_id: classId });

  // Для каждого ученика собираем статистику
  const stats = await Promise.all(students.map(async (student) => {
    const bookProgress = await StudentBookProgress.find({ student_id: student.id });
    const gameProgress = await StudentGameProgress.find({ student_id: student.id });
    const testResults = await TestResult.find({ student_id: student.id });

    const totalReadingTime = bookProgress.reduce((sum, p) => sum + p.time_spent_minutes, 0);
    const totalGameTime = gameProgress.reduce((sum, g) => sum + g.duration_seconds, 0) / 60;
    const avgTestScore = testResults.length > 0 
      ? (testResults.reduce((sum, t) => sum + (t.score / t.max_score) * 100, 0) / testResults.length).toFixed(1)
      : 0;

    return {
      studentId: student.id,
      name: student.full_name,
      email: student.email,
      readingMinutes: totalReadingTime,
      gameMinutes: Math.round(totalGameTime),
      testsTaken: testResults.length,
      averageTestScore: avgTestScore,
      ratingScore: student.rating_score,
      lastActivity: student.last_login
    };
  }));

  res.json({ students: stats });
});

// GET /api/teacher/student/:studentId/detailed-progress
router.get('/teacher/student/:studentId/detailed-progress', authenticate, async (req, res) => {
  const { studentId } = req.params;
  const teacherId = req.user.id;

  // Вся информация об активности ученика
  const activityLog = await ActivityLog
    .find({ user_id: studentId })
    .sort({ timestamp: -1 })
    .limit(100);

  const bookProgress = await StudentBookProgress.find({ student_id: studentId });
  const gameProgress = await StudentGameProgress.find({ student_id: studentId });
  const testResults = await TestResult.find({ student_id: studentId });

  res.json({
    activity: activityLog,
    books: bookProgress,
    games: gameProgress,
    tests: testResults
  });
});
```

### 8.2 Frontend для учителя

```html
<div id="teacher-dashboard">
  <h2>Класс 5А - Статистика</h2>
  
  <table id="students-table">
    <thead>
      <tr>
        <th>ФИО</th>
        <th>Время чтения (мин)</th>
        <th>Время игр (мин)</th>
        <th>Тестов пройдено</th>
        <th>Средняя оценка (%)</th>
        <th>Рейтинг</th>
        <th>Последняя активность</th>
        <th>Подробнее</th>
      </tr>
    </thead>
    <tbody id="students-tbody"></tbody>
  </table>
</div>

<script>
  async function loadStudents() {
    const response = await fetch(`/api/teacher/class/${classId}/students`, {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    
    const { students } = await response.json();
    
    students.forEach(student => {
      const row = document.createElement('tr');
      row.innerHTML = `
        <td>${student.name}</td>
        <td>${student.readingMinutes}</td>
        <td>${student.gameMinutes}</td>
        <td>${student.testsTaken}</td>
        <td>${student.averageTestScore}</td>
        <td>${student.ratingScore}</td>
        <td>${new Date(student.lastActivity).toLocaleString('ru-RU')}</td>
        <td><a href="/teacher/student/${student.studentId}">Просмотр</a></td>
      `;
      document.getElementById('students-tbody').appendChild(row);
    });
  }

  loadStudents();
</script>
```

---

## 🔒 9. БЕЗОПАСНОСТЬ И BEST PRACTICES

### 9.1 Чек-лист безопасности

- [ ] HTTPS везде (SSL/TLS)
- [ ] HSTS заголовки (Strict-Transport-Security)
- [ ] CSP (Content-Security-Policy)
- [ ] CORS правильно настроен
- [ ] Rate limiting на API
- [ ] Input validation везде
- [ ] SQL injection prevention (parameterized queries)
- [ ] XSS prevention (escaping, sanitization)
- [ ] CSRF protection (SameSite cookies)
- [ ] Пароли в bcrypt с солью
- [ ] JWT с коротким TTL
- [ ] Логирование всех действий
- [ ] Регулярные обновления зависимостей
- [ ] Тестирование на уязвимости

### 9.2 Примеры защиты

```javascript
// Валидация входных данных
const { body, validationResult } = require('express-validator');

router.post('/auth/register', [
  body('email').isEmail().normalizeEmail(),
  body('password').isLength({ min: 8 }).matches(/[A-Z]/).matches(/[0-9]/),
  body('fullName').trim().escape(),
  body('birthDate').isISO8601().toDate()
], (req, res) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) return res.status(400).json({ errors: errors.array() });
  
  // Обработка...
});

// CORS
const cors = require('cors');
app.use(cors({
  origin: 'https://platform.com',
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'DELETE']
}));

// Rate limiting
const rateLimit = require('express-rate-limit');
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000,
  max: 100,
  message: 'Слишком много запросов'
});
app.use('/api/', limiter);

// Helmet.js для заголовков
const helmet = require('helmet');
app.use(helmet());
```

---

## 📈 10. МАСШТАБИРОВАНИЕ

### 10.1 Рекомендации для 1M+ пользователей

1. **БД шардирование** по school_id
2. **Redis** для кэширования сессий
3. **Kubernetes** для оркестрации контейнеров
4. **Elasticsearch** для логирования
5. **CDN** для статических ресурсов (фото, книги, игры)
6. **Message Queue** (RabbitMQ/Kafka) для асинхронных операций
7. **GraphQL** вместо REST для оптимизации
8. **Microservices** архитектура для разных модулей

---

## 🚀 11. РАЗВЕРТЫВАНИЕ

### 11.1 Docker Compose

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:14
    environment:
      POSTGRES_DB: schoolflow
      POSTGRES_PASSWORD: secure_password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build: ./backend
    ports:
      - "3000:3000"
    environment:
      DATABASE_URL: postgresql://postgres:password@postgres/schoolflow
      REDIS_URL: redis://redis:6379
      JWT_SECRET: your_secret_key
    depends_on:
      - postgres
      - redis

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend

volumes:
  postgres_data:
```

---

Это полная архитектура! Хотите, чтобы я реализовал конкретные части в коде?
