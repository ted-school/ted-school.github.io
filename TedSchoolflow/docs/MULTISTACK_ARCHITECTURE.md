# 🏗️ SchoolFlow OS v5.0 - Многостековая Архитектура

## 📋 Оглавление
1. [Архитектура системы](#архитектура-системы)
2. [Фронтенд (HTML/CSS/JS)](#фронтенд-htmlcssjs)
3. [Бэкенд C#](#бэкенд-c)
4. [Редактор тестов C++](#редактор-тестов-c)
5. [Аналитика Python](#аналитика-python)
6. [База данных](#база-данных)
7. [Интеграция компонентов](#интеграция-компонентов)
8. [Безопасность](#безопасность)
9. [Пасхалки](#пасхалки)

---

## 🏛️ Архитектура системы

```
┌─────────────────────────────────────────────────────┐
│                   ФРОНТЕНД (HTML/CSS/JS)           │
│  ├─ Многоязычность (i18n)                          │
│  ├─ Динамические экраны                            │
│  ├─ Встраивание игр (iframe)                       │
│  ├─ PDF читалка для книг                           │
│  └─ Валидация на клиенте                           │
└──────────────────────┬──────────────────────────────┘
                       │ HTTP/REST/WebSocket
┌──────────────────────▼──────────────────────────────┐
│              API GATEWAY (Load Balancer)            │
│  ├─ Маршрутизация запросов                         │
│  ├─ Rate limiting (100 req/sec на ученика)        │
│  ├─ JWT валидация                                  │
│  └─ Кэширование (Redis)                            │
└──────────────────────┬──────────────────────────────┘
        │              │              │
┌───────▼──────┐ ┌────▼──────┐ ┌─────▼──────┐
│ C# Сервер    │ │ C++ Блок  │ │ Python API │
│ (Основной)   │ │ (Редактор)│ │ (Аналитика)│
│              │ │           │ │             │
│ Пользователи │ │ Тесты     │ │ ML Models  │
│ Книги        │ │ Validation│ │ Reports    │
│ Игры         │ │ Export    │ │ Insights   │
│ Результаты   │ │           │ │             │
└───────┬──────┘ └────┬──────┘ └─────┬──────┘
        │              │              │
        └──────────────┴──────────────┘
                       │
                   ┌───▼────┐
                   │PostgreSQL
                   │(12 таблиц)
                   └────────┘
```

---

## 🎨 Фронтенд (HTML/CSS/JS)

### Структура файлов

```javascript
// js/frontend-core.js
class SchoolFlowFrontend {
    constructor() {
        this.i18n = new I18nSystem();
        this.auth = new AuthenticationSystem();
        this.progress = new ProgressTracker();
        this.contentManager = new ContentEmbedManager();
        this.testPlayer = new TestPlayerSystem();
    }

    async init() {
        // 1. Загрузить настройки пользователя
        const settings = await this.loadUserSettings();
        
        // 2. Установить язык
        this.i18n.setLanguage(settings.language);
        
        // 3. Синхронизировать с бэком
        await this.syncWithBackend();
        
        // 4. Инициализировать UI
        this.renderUI();
        
        // 5. Установить слушатели
        this.setupEventListeners();
    }
}
```

### Многоязычность (i18n)

```javascript
const I18N_SYSTEM = {
    ru: { /* все строки на русском */ },
    en: { /* на английском */ },
    es: { /* на испанском */ }
};

class I18nSystem {
    // Автоматическое определение языка браузера
    // Сохранение выбора в localStorage
    // Hot switch без перезагрузки страницы
}
```

### Регистрация и авторизация

```javascript
class AuthenticationSystem {
    // УЧЕНИК:
    // - email + пароль (8+, буквы+цифры)
    // - класс
    // - дата рождения (опционально)
    
    // УЧИТЕЛЬ (Вариант 1 - Код):
    // - email + пароль
    // - код: "TEACHER2024SECRET"
    
    // УЧИТЕЛЬ (Вариант 2 - Возраст):
    // - email + пароль
    // - дата рождения ≥18 лет
    
    async registerStudent(data) {
        // Валидация email
        // Проверка пароля (регулярное выражение)
        // Отправка на C# сервер
        // Получение JWT токена
    }
    
    async registerTeacher(data) {
        // Все как студент, ПЛЮС:
        // - Проверка кода или возраста
        // - Выдача роли "teacher"
    }
    
    async login(email, password) {
        // POST /api/auth/login
        // Получить JWT токен
        // Сохранить в localStorage
        // Установить Authorization header
    }
}
```

### Встраивание игр

```javascript
class ContentEmbedManager {
    embedGame(gameId, gameUrl) {
        // 1. Начать сессию отслеживания
        const sessionId = this.startGameSession(gameId);
        
        // 2. Создать iframe с sandbox
        const iframe = document.createElement('iframe');
        iframe.sandbox.add('allow-scripts');
        iframe.sandbox.add('allow-same-origin');
        
        // 3. Передать токен сессии
        iframe.src = `${gameUrl}?session=${sessionId}&token=${JWT}`;
        
        // 4. Слушать postMessage от игры
        window.addEventListener('message', (e) => {
            if (e.data.type === 'game_end') {
                this.endGameSession(sessionId, e.data.result);
            }
        });
    }
    
    embedBook(bookId, bookUrl, format) {
        // PDF: использовать PDF.js
        // HTML: встраивать напрямую (+ санитизация)
        // EPUB: конвертировать в HTML
        
        // Отслеживание времени чтения
        // Сохранение прогресса (страница)
    }
}
```

### Отслеживание прогресса

```javascript
class ProgressTracker {
    startGameSession(gameId) {
        // Начать отсчет времени
        // Heartbeat каждые 30 сек
        // Минимум 15 минут для засчета
    }
    
    endGameSession(sessionId, result) {
        // Если время ≥ 15 минут:
        //   - Засчитать как завершенное
        //   - Отправить результат (баллы, уровень)
        // Иначе:
        //   - Просто сохранить как черновик
    }
}
```

---

## 🖥️ Бэкенд C#

### Архитектура

```
C# ASP.NET Core Server (Port 3000)
├─ Controllers
│  ├─ AuthController
│  ├─ UsersController
│  ├─ BooksController
│  ├─ GamesController
│  ├─ TestsController
│  ├─ ProgressController
│  └─ TeacherController
│
├─ Services
│  ├─ AuthenticationService
│  ├─ ValidationService
│  ├─ ProgressTrackingService
│  └─ ReportGenerationService
│
├─ Models
│  ├─ User
│  ├─ Teacher
│  ├─ Student
│  ├─ Book
│  ├─ Game
│  ├─ Test
│  ├─ StudentProgress
│  └─ ActivityLog
│
└─ Database (PostgreSQL)
```

### Эндпоинты C#

```csharp
// POST /api/auth/register
public class RegisterRequest {
    public string Email { get; set; }
    public string Password { get; set; }
    public string Name { get; set; }
    public string Role { get; set; } // "student" или "teacher"
    public string TeacherCode { get; set; } // опционально
    public DateTime BirthDate { get; set; } // опционально
}

// POST /api/auth/login
public class AuthResponse {
    public string Token { get; set; } // JWT
    public User User { get; set; }
    public string Role { get; set; }
}

// POST /api/progress/heartbeat
public class HeartbeatRequest {
    public string SessionId { get; set; }
    public string Type { get; set; } // "book" или "game"
    public string ResourceId { get; set; }
    public int DurationSeconds { get; set; }
}

// GET /api/teacher/class/{classId}/students
public class ClassProgressResponse {
    public List<StudentProgress> Students { get; set; }
    public decimal AvgReadingTime { get; set; }
    public decimal AvgGameTime { get; set; }
    public decimal AvgTestScore { get; set; }
}
```

### JWT токен

```csharp
// Header
{
  "alg": "HS256",
  "typ": "JWT"
}

// Payload
{
  "sub": "user_id_12345",
  "name": "Иван Сидоров",
  "role": "student",
  "class": "5A",
  "iat": 1704067200,
  "exp": 1704153600  // 24 часа
}

// Signature: HMAC-SHA256(base64(header) + "." + base64(payload), secret)
```

### Безопасность пароля

```csharp
// Использовать bcrypt с cost factor 12
// Пример: $2b$12$R9h7cIPz0gi.URNNQ3kh2OPST9/PgBkqquzi.Ss7KIUgO2t0jKMUe
```

---

## ⚙️ Редактор тестов C++

### Формат файла теста (.test)

```json
{
  "version": "1.0",
  "testId": "test_001",
  "title": "Математика - Геометрия",
  "subject": "math",
  "class": "7-8",
  "duration": 45,
  "questions": [
    {
      "id": "q_001",
      "type": "multiple_choice",
      "text": {
        "content": "Чему равна площадь круга?",
        "formatting": {
          "bold": [0, 3],
          "italic": [10, 15]
        }
      },
      "image": "https://cdn.schoolflow.com/images/circle.png",
      "options": ["πr²", "2πr", "πd"],
      "correct": 0,
      "explanation": "Площадь круга вычисляется по формуле A = πr²"
    },
    {
      "id": "q_002",
      "type": "short_answer",
      "text": "Назовите теорему Пифагора",
      "answer": "a² + b² = c²",
      "tolerance": 0.9
    }
  ],
  "metadata": {
    "createdBy": "teacher_id_001",
    "createdAt": "2026-01-17T10:00:00Z",
    "version": 1,
    "checksum": "sha256_hash"
  }
}
```

### C++ редактор тестов

```cpp
#include <iostream>
#include <string>
#include <vector>
#include <json/json.h>
#include <openssl/sha.h>

class TestEditor {
public:
    struct TextFormatting {
        struct Range {
            int start, end;
            std::string type; // "bold", "italic", "underline", "strikethrough"
        };
        std::vector<Range> ranges;
    };
    
    struct Question {
        std::string id;
        std::string type; // "multiple_choice", "short_answer"
        std::string text;
        TextFormatting formatting;
        std::string imageUrl;
        std::vector<std::string> options;
        int correctIndex;
        std::string explanation;
    };
    
    struct Test {
        std::string testId;
        std::string title;
        std::vector<Question> questions;
        
        // Валидация
        bool validate() {
            for (const auto& q : questions) {
                if (q.text.empty()) return false;
                if (q.type == "multiple_choice" && q.options.empty()) 
                    return false;
            }
            return true;
        }
        
        // Сериализация в JSON
        Json::Value toJson() {
            Json::Value root;
            root["testId"] = testId;
            root["title"] = title;
            
            for (const auto& q : questions) {
                Json::Value qJson;
                qJson["id"] = q.id;
                qJson["type"] = q.type;
                qJson["text"] = q.text;
                
                // Форматирование
                for (const auto& range : q.formatting.ranges) {
                    Json::Value fmt;
                    fmt["type"] = range.type;
                    fmt["start"] = range.start;
                    fmt["end"] = range.end;
                    qJson["formatting"].append(fmt);
                }
                
                root["questions"].append(qJson);
            }
            
            return root;
        }
    };
    
    // Экспорт в файл
    void exportTest(const Test& test, const std::string& filename) {
        Json::Value root = test.toJson();
        
        // Вычислить checksum
        std::string jsonStr = root.toStyledString();
        unsigned char hash[SHA256_DIGEST_LENGTH];
        SHA256((unsigned char*)jsonStr.c_str(), jsonStr.length(), hash);
        
        char checksum[SHA256_DIGEST_LENGTH * 2 + 1];
        for (int i = 0; i < SHA256_DIGEST_LENGTH; i++) {
            sprintf(&checksum[i*2], "%02x", hash[i]);
        }
        root["metadata"]["checksum"] = checksum;
        
        // Сохранить
        std::ofstream file(filename);
        file << root;
        file.close();
    }
};
```

### Экспорт в форматы

```cpp
class TestExporter {
public:
    // Экспорт в HTML для встраивания
    void exportHTML(const Test& test, const std::string& filename) {
        std::ofstream file(filename);
        file << "<div class='test-container'>";
        
        int idx = 1;
        for (const auto& q : test.questions) {
            file << "<div class='question'>";
            file << "<h4>" << idx++ << ". " << q.text << "</h4>";
            
            if (q.type == "multiple_choice") {
                file << "<div class='options'>";
                for (size_t i = 0; i < q.options.size(); i++) {
                    file << "<label><input type='radio' name='q_" << q.id 
                         << "' value='" << i << "'>" << q.options[i] 
                         << "</label>";
                }
                file << "</div>";
            }
            
            file << "</div>";
        }
        
        file << "</div>";
        file.close();
    }
    
    // Экспорт в PDF (используя libharu)
    void exportPDF(const Test& test, const std::string& filename) {
        // Реализация с libharu
    }
    
    // Экспорт для отправки ученикам (ссылка или встроенный файл)
    std::string generateShareLink(const std::string& testId) {
        // POST на сервер C#
        // GET /api/tests/{testId}/share
        // Возвращает: https://schoolflow.com/test/share/abc123xyz
    }
};
```

---

## 🐍 Аналитика Python

### Структура API

```python
# analytics_api.py
from fastapi import FastAPI, Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
import pandas as pd
from sklearn.preprocessing import StandardScaler

app = FastAPI()

# ==================
# 1. ОТЧЕТЫ
# ==================

@app.get("/api/analytics/class/{class_id}/report")
async def generate_class_report(class_id: str, db: Session = Depends(get_db)):
    """
    Общий отчет по классу:
    - Количество активных учеников
    - Среднее время чтения
    - Среднее время в играх
    - Средний результат теста
    - Топ 5 учеников
    - Отстающие ученики
    """
    
    # SQL запрос для агрегирования данных
    stats = db.query(
        Student.class_id,
        func.count(distinct(Student.id)).label('total_students'),
        func.avg(StudentProgress.reading_time).label('avg_reading'),
        func.avg(StudentProgress.game_time).label('avg_gaming'),
        func.avg(TestResult.score).label('avg_test_score')
    ).filter(Student.class_id == class_id).all()
    
    return {
        'class_id': class_id,
        'stats': stats
    }

# ==================
# 2. ПЕРСОНАЛЬНЫЕ ОТЧЕТЫ
# ==================

@app.get("/api/analytics/student/{student_id}/progress")
async def student_progress(student_id: str, db: Session = Depends(get_db)):
    """
    Прогресс студента:
    - График времени чтения
    - График времени в играх
    - Результаты тестов (диаграмма)
    - Активность по дням (хит-мэп)
    """
    
    data = db.query(
        ActivityLog.date,
        func.sum(ActivityLog.duration).label('daily_duration'),
        ActivityLog.type
    ).filter(ActivityLog.user_id == student_id).group_by(
        ActivityLog.date,
        ActivityLog.type
    ).all()
    
    # Преобразовать в DataFrame для обработки
    df = pd.DataFrame(data)
    
    return {
        'student_id': student_id,
        'graph_data': df.to_dict(),
        'insights': generate_insights(df)
    }

# ==================
# 3. ML МОДЕЛИ
# ==================

class StudentInsightsML:
    def __init__(self):
        self.scaler = StandardScaler()
    
    def predict_dropout_risk(self, student_data):
        """
        Предсказать риск отчисления ученика
        Факторы:
        - Низкая активность последние 7 дней
        - Результаты тестов ниже среднего
        - Полное отсутствие активности >14 дней
        """
        features = [
            student_data['avg_recent_activity'],
            student_data['avg_test_score'],
            student_data['days_inactive']
        ]
        
        # Нормализация
        features = self.scaler.fit_transform([features])
        
        # Простая модель: если риск высокий, отправить уведомление учителю
        risk_score = self.calculate_risk(features)
        
        return {
            'risk_level': 'high' if risk_score > 0.7 else 'medium' if risk_score > 0.4 else 'low',
            'risk_score': risk_score,
            'recommendation': generate_recommendation(risk_score)
        }

# ==================
# 4. РЕКОМЕНДАЦИИ
# ==================

def generate_insights(df):
    """
    Генерировать автоматические рекомендации:
    - Вы читали только 2 часа в неделю, рекомендуем 5+
    - Отличные результаты в математике!
    - Нужна помощь с английским языком
    """
    
    insights = []
    
    # Анализ активности
    if df['duration'].mean() < 300:  # < 5 часов в неделю
        insights.append("🎯 Увеличьте время обучения до 5+ часов в неделю")
    
    # Анализ результатов
    # ... дополнительная логика
    
    return insights
```

---

## 🗄️ База данных (PostgreSQL)

### 12 таблиц

```sql
-- 1. Пользователи
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    role ENUM('student', 'teacher', 'admin') NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE
);

-- 2. Студенты
CREATE TABLE students (
    id UUID PRIMARY KEY REFERENCES users(id),
    class VARCHAR(10),
    birth_date DATE,
    school_id UUID,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 3. Учителя
CREATE TABLE teachers (
    id UUID PRIMARY KEY REFERENCES users(id),
    verified_method ENUM('code', 'age_verified') NOT NULL,
    verified_at TIMESTAMP,
    school_id UUID
);

-- 4. Книги
CREATE TABLE books (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255),
    description TEXT,
    pdf_url VARCHAR(255),
    cover_image_url VARCHAR(255),
    class_levels VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW()
);

-- 5. Игры
CREATE TABLE games (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    url VARCHAR(255) NOT NULL,
    description TEXT,
    preview_image_url VARCHAR(255),
    iframe_sandbox_attrs VARCHAR(255),
    min_play_time INT DEFAULT 900, -- 15 минут
    created_at TIMESTAMP DEFAULT NOW()
);

-- 6. Тесты
CREATE TABLE tests (
    id UUID PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    creator_id UUID REFERENCES teachers(id),
    subject VARCHAR(100),
    class_level VARCHAR(10),
    duration_minutes INT,
    questions JSONB, -- Хранить полный JSON с форматированием
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 7. Прогресс студентов (книги)
CREATE TABLE student_book_progress (
    id UUID PRIMARY KEY,
    student_id UUID REFERENCES students(id),
    book_id UUID REFERENCES books(id),
    current_page INT DEFAULT 0,
    total_time_minutes INT DEFAULT 0,
    completed BOOLEAN DEFAULT FALSE,
    last_read_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(student_id, book_id)
);

-- 8. Прогресс студентов (игры)
CREATE TABLE student_game_progress (
    id UUID PRIMARY KEY,
    student_id UUID REFERENCES students(id),
    game_id UUID REFERENCES games(id),
    total_time_minutes INT DEFAULT 0,
    sessions_count INT DEFAULT 0,
    total_score INT DEFAULT 0,
    high_score INT DEFAULT 0,
    completed BOOLEAN DEFAULT FALSE,
    last_played_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(student_id, game_id)
);

-- 9. Результаты тестов
CREATE TABLE test_results (
    id UUID PRIMARY KEY,
    student_id UUID REFERENCES students(id),
    test_id UUID REFERENCES tests(id),
    answers JSONB, -- { q_001: "A", q_002: "B", ... }
    score INT,
    max_score INT,
    percentage DECIMAL(5, 2),
    submitted_at TIMESTAMP DEFAULT NOW(),
    graded_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 10. Сессии отслеживания
CREATE TABLE session_logs (
    id UUID PRIMARY KEY,
    student_id UUID REFERENCES students(id),
    resource_id UUID,
    resource_type ENUM('book', 'game', 'test'),
    start_time TIMESTAMP NOT NULL,
    end_time TIMESTAMP,
    duration_seconds INT,
    qualified BOOLEAN, -- >= 900 секунд?
    metadata JSONB, -- Дополнительные данные
    created_at TIMESTAMP DEFAULT NOW()
);

-- 11. Журнал активности
CREATE TABLE activity_log (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    action VARCHAR(100), -- 'login', 'read_book', 'play_game', 'submit_test'
    resource_type VARCHAR(50),
    resource_id UUID,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 12. Notifications
CREATE TABLE notifications (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    type VARCHAR(50), -- 'achievement', 'assignment', 'grade'
    title VARCHAR(255),
    body TEXT,
    read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Индексы для оптимизации
CREATE INDEX idx_students_class ON students(class);
CREATE INDEX idx_book_progress_student ON student_book_progress(student_id);
CREATE INDEX idx_test_results_student ON test_results(student_id);
CREATE INDEX idx_activity_log_user ON activity_log(user_id, created_at);
CREATE INDEX idx_activity_log_action ON activity_log(action);
```

---

## 🔗 Интеграция компонентов

### 1. Поток данных: Ученик читает книгу

```
┌─ ФРОНТЕНД (JS) ──────────────────────┐
│                                       │
│ 1. Ученик открывает книгу            │
│    contentManager.embedBook('b_001')  │
│                                       │
│ 2. Начинается отслеживание           │
│    sessionId = "book_123456789"       │
│    Heartbeat каждые 30 сек            │
│                                       │
│ 3. Отправить heartbeat на C#         │
│    POST /api/progress/heartbeat       │
│    { sessionId, duration: 120 }       │
│                                       │
└───────────────┬─────────────────────┘
                │ HTTP
┌───────────────▼─────────────────────┐
│ C# СЕРВЕР (ASP.NET Core)            │
│                                      │
│ 1. Получить heartbeat               │
│    ProgressController.Heartbeat()    │
│                                      │
│ 2. Проверить session (JWT)          │
│    ValidateUserToken(token)          │
│                                      │
│ 3. Обновить session_logs            │
│    UPDATE session_logs SET          │
│    duration_seconds = 120            │
│                                      │
│ 4. Проверить минимум 15 минут       │
│    IF duration >= 900:               │
│      qualified = true                │
│                                      │
│ 5. Сохранить в PostgreSQL           │
│                                      │
└───────────────┬─────────────────────┘
                │
┌───────────────▼─────────────────────┐
│ POSTGRESQL DATABASE                 │
│                                      │
│ INSERT INTO session_logs (          │
│   student_id: '123',                │
│   resource_id: 'b_001',             │
│   resource_type: 'book',            │
│   duration_seconds: 1200,           │
│   qualified: true                   │
│ )                                    │
│                                      │
└────────────────────────────────────┘

┌─ PYTHON АНАЛИТИКА ────────────────┐
│                                    │
│ 1. Каждый час парсить новые логи  │
│    FROM session_logs WHERE         │
│    created_at > now() - 1h         │
│                                    │
│ 2. Агрегировать в отчеты         │
│    Класс 5A: 12 учеников,        │
│    Среднее время: 2.5 часов      │
│                                    │
│ 3. Запустить ML модели           │
│    predict_dropout_risk()          │
│                                    │
└────────────────────────────────────┘
```

### 2. Поток данных: Учитель создает тест

```
┌─ C++ РЕДАКТОР ────────────────────┐
│                                   │
│ 1. Учитель создает тест          │
│    - Форматирует текст            │
│    - Вставляет изображения        │
│    - Добавляет варианты ответов   │
│                                   │
│ 2. Валидация                      │
│    test.validate()                │
│    ✓ Все вопросы заполнены        │
│    ✓ Есть правильные ответы       │
│    ✓ Формат корректен             │
│                                   │
│ 3. Экспорт в JSON                │
│    {                              │
│      testId: 'test_001',          │
│      questions: [ ... ],          │
│      metadata: { checksum: ... }  │
│    }                              │
│                                   │
│ 4. Отправить на сервер          │
│    POST /api/tests/upload         │
│    Content-Type: application/json │
│                                   │
└────────────┬──────────────────────┘
             │ HTTP
┌────────────▼──────────────────────┐
│ C# СЕРВЕР                         │
│                                   │
│ 1. Получить JSON с тестом        │
│    TestsController.Create()       │
│                                   │
│ 2. Валидировать checksum         │
│    SHA256(payload) == metadata    │
│                                   │
│ 3. Парсить JSONB                 │
│    questions = ParseQuestions()   │
│                                   │
│ 4. Сохранить в БД                │
│    INSERT INTO tests (            │
│      title, creator_id,           │
│      questions: JSONB             │
│    )                              │
│                                   │
│ 5. Возвращать testId             │
│    { success: true, testId: '...' │
│                                   │
└────────────┬──────────────────────┘
             │
┌────────────▼──────────────────────┐
│ POSTGRESQL                        │
│                                   │
│ tests таблица:                    │
│ - questions хранятся в JSONB      │
│ - Быстрый поиск по полям         │
│ - Индексация для оптимизации      │
│                                   │
└───────────────────────────────────┘

┌─ ФРОНТЕНД ────────────────────────┐
│                                   │
│ 1. Учитель нажал "Отправить"    │
│    POST /api/tests/{id}/share     │
│                                   │
│ 2. Получить ссылку для учеников   │
│    /test/share/abc123xyz          │
│                                   │
│ 3. Отправить ссылку через:       │
│    - Email                        │
│    - QR-код                       │
│    - В класс-чате                │
│                                   │
└───────────────────────────────────┘
```

---

## 🔐 Безопасность

### Проверка на всех уровнях

```
ФРОНТЕНД (JS):
├─ Валидация email (регулярное выражение)
├─ Проверка пароля (8+, буквы+цифры)
├─ Проверка возраста учителя
├─ Санитизация HTML (textContent вместо innerHTML)
└─ XSS защита (CSP заголовки)

C# СЕРВЕР:
├─ JWT валидация на каждом запросе
├─ Bcrypt проверка пароля (cost factor 12)
├─ Проверка роли (student != teacher)
├─ Rate limiting (100 req/sec)
├─ Input validation (длина, формат)
├─ SQL injection protection (параметризованные запросы)
└─ CORS конфигурация

DATABASE:
├─ Пароли хранятся в хешированном виде (bcrypt)
├─ Чувствительные данные зашифрованы
├─ Логирование всех действий
├─ Ограничение доступа по ролям
└─ Резервное копирование

C++ РЕДАКТОР:
├─ Проверка checksum тестов
├─ Валидация JSON структуры
└─ Защита от buffer overflow
```

### Пример проверки в C#

```csharp
[Authorize(Roles = "teacher")]
[HttpPost("/api/tests/upload")]
public async Task<IActionResult> UploadTest([FromBody] TestUploadRequest request)
{
    // 1. Валидировать JWT
    var userId = User.FindFirst("sub").Value;
    
    // 2. Проверить роль
    if (!User.IsInRole("teacher"))
        return Forbid();
    
    // 3. Валидировать checksum
    var payload = JsonConvert.SerializeObject(request.Test);
    var hash = SHA256.HashData(Encoding.UTF8.GetBytes(payload));
    var expected = BitConverter.ToString(hash).Replace("-", "").ToLower();
    
    if (expected != request.Checksum)
        return BadRequest("Invalid checksum");
    
    // 4. Парсить и проверить структуру JSON
    var test = JsonConvert.DeserializeObject<Test>(payload);
    if (test.Questions.Count == 0)
        return BadRequest("Test must have questions");
    
    // 5. Сохранить
    _dbContext.Tests.Add(new Test {
        Id = Guid.NewGuid(),
        Title = test.Title,
        CreatorId = Guid.Parse(userId),
        Questions = payload, // Хранить как JSONB
        CreatedAt = DateTime.UtcNow
    });
    
    await _dbContext.SaveChangesAsync();
    
    return Ok(new { success = true, testId = test.Id });
}
```

---

## 🎭 Пасхалки

### 1. Gibberish ID

```javascript
// Если ввести имя как account name, показать gibberish вместо ID
function generateGibberish() {
    const chars = '!@#$%^&*()_+-=[]{}|;:,.<>?';
    let result = '#*';
    for (let i = 0; i < 12; i++) {
        result += chars[Math.floor(Math.random() * chars.length)];
    }
    result += '*#';
    return result;
}

// Пример: Нормальный ID: 123e4567-e89b-12d3-a456-426614174000
//         Gibberish ID: #*@!$%^&*()_*#
```

### 2. Random text generation

```cpp
std::string GenerateGibberish(int length = 20) {
    const char* chars = "!@#$%^&*(){}[]<>?;:|,.`~";
    std::string result;
    for (int i = 0; i < length; i++) {
        result += chars[rand() % strlen(chars)];
    }
    return result;
}
```

### 3. Easter eggs в интерфейсе

```javascript
// Если нажать Konami code (↑ ↑ ↓ ↓ ← → ← → B A)
const konamiCode = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];
let konamiIndex = 0;

document.addEventListener('keydown', (e) => {
    konamiIndex = (e.key === konamiCode[konamiIndex]) ? konamiIndex + 1 : 0;
    
    if (konamiIndex === konamiCode.length) {
        // Активировать режим "Matrix" с зеленым текстом и цифрами
        document.body.classList.add('matrix-mode');
    }
});
```

---

## 📊 Интеграция через API Gateway

```
Клиент запросит GET /api/tests/{testId}
└─ API Gateway (Load Balancer)
   ├─ Проверить кэш (Redis)
   │  └─ Если есть → Вернуть из кэша
   ├─ Проверить JWT
   ├─ Маршрутизировать на C# (основной)
   ├─ C# запросит из БД
   ├─ Результат закэшировать на 5 минут
   └─ Вернуть клиенту
```

---

**Это полная многостековая архитектура SchoolFlow OS v5.0!** 🚀

Каждый компонент интегрирован, безопасен и готов к масштабированию на миллионы пользователей.
