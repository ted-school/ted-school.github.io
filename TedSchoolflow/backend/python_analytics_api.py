#!/usr/bin/env python3
"""
TedSchoolflow Analytics API - FastAPI с поддержкой ML моделей
Предоставляет аналитику, отслеживание прогресса и предсказания
"""

from fastapi import FastAPI, HTTPException, Depends, Header, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import json
import sqlite3
import hashlib
import jwt
from pathlib import Path

# Безопасный импорт sklearn с обработкой ошибок
try:
    from sklearn.preprocessing import StandardScaler
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.model_selection import train_test_split
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("⚠️ scikit-learn не установлена. ML функции отключены.")
    print("Установите: pip install scikit-learn numpy pandas")

# Импорты для базовой функциональности
import numpy as np
import logging
from functools import lru_cache

# Конфигурация логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация приложения
app = FastAPI(
    title="TedSchoolflow Analytics API",
    description="API для аналитики и отслеживания прогресса",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Константы
JWT_SECRET = "tedschoolflow_secret_key_2024"
JWT_ALGORITHM = "HS256"
DATABASE_PATH = "tedschoolflow.db"

# ==================== МОДЕЛИ ДАННЫХ ====================

class UserProgress(BaseModel):
    user_id: str = Field(..., description="ID пользователя")
    books_completed: int = Field(default=0, description="Завершено учебников")
    tests_completed: int = Field(default=0, description="Завершено тестов")
    games_played: int = Field(default=0, description="Сыграно игр")
    hours_spent: float = Field(default=0, description="Часов потрачено")
    last_activity: str = Field(default_factory=datetime.now().isoformat)
    score: float = Field(default=0, description="Общий балл")

class UserStats(BaseModel):
    user_id: str
    total_sessions: int
    average_session_time: float
    completion_rate: float
    performance_score: float
    predictions: Dict[str, Any] = {}

class TestResult(BaseModel):
    user_id: str
    test_id: str
    questions_correct: int
    total_questions: int
    time_spent_seconds: int
    difficulty_level: str
    timestamp: str = Field(default_factory=datetime.now().isoformat)

class DropoutPrediction(BaseModel):
    user_id: str
    risk_score: float
    recommendation: str
    factors: List[str]

class AchievementData(BaseModel):
    achievement_id: str
    user_id: str
    title: str
    description: str
    earned_at: str = Field(default_factory=datetime.now().isoformat)
    points: int = 10

# ==================== БАЗА ДАННЫХ ====================

def init_database():
    """Инициализация базы данных"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT,
            class TEXT,
            school TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            books_completed INTEGER DEFAULT 0,
            tests_completed INTEGER DEFAULT 0,
            games_played INTEGER DEFAULT 0,
            hours_spent REAL DEFAULT 0,
            last_activity TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS test_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            test_id TEXT,
            questions_correct INTEGER,
            total_questions INTEGER,
            time_spent_seconds INTEGER,
            difficulty_level TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            achievement_id TEXT,
            title TEXT,
            points INTEGER DEFAULT 10,
            earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    logger.info("✓ База данных инициализирована")

# Инициализация при старте
@app.on_event("startup")
async def startup_event():
    init_database()
    logger.info("🚀 TedSchoolflow Analytics API запущена")

# ==================== ФУНКЦИИ АУТЕНТИФИКАЦИИ ====================

def create_jwt_token(user_id: str) -> str:
    """Создание JWT токена"""
    payload = {
        "user_id": user_id,
        "exp": datetime.utcnow() + timedelta(days=30),
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_jwt_token(token: str) -> Optional[str]:
    """Проверка JWT токена"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload.get("user_id")
    except:
        return None

def get_current_user(authorization: Optional[str] = Header(None)) -> str:
    """Зависимость для получения текущего пользователя"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Требуется аутентификация")
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Неверная схема аутентификации")
        
        user_id = verify_jwt_token(token)
        if not user_id:
            raise HTTPException(status_code=401, detail="Невалидный токен")
        
        return user_id
    except:
        raise HTTPException(status_code=401, detail="Ошибка аутентификации")

# ==================== ML МОДЕЛИ ====================

class MLModel:
    """Класс для работы с ML моделями"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.is_trained = False
    
    def train_dropout_model(self, data: List[Dict[str, Any]]):
        """Обучение модели предсказания отсева"""
        if not SKLEARN_AVAILABLE:
            logger.warning("⚠️ sklearn недоступна - ML модель не обучена")
            return False
        
        try:
            # Подготовка данных
            X = []
            y = []
            
            for record in data:
                # Признаки: часы обучения, завершено тестов, завершено учебников
                features = [
                    record.get('hours_spent', 0),
                    record.get('tests_completed', 0),
                    record.get('books_completed', 0),
                    record.get('games_played', 0),
                    record.get('days_inactive', 0)
                ]
                X.append(features)
                # Целевая переменная: рискует ли пользователь отвалиться
                y.append(record.get('at_risk', 0))
            
            if len(X) < 10:
                logger.warning("⚠️ Недостаточно данных для обучения")
                return False
            
            X = np.array(X)
            y = np.array(y)
            
            # Масштабирование
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
            
            # Обучение модели
            self.model = GradientBoostingClassifier(n_estimators=100, random_state=42)
            self.model.fit(X_scaled, y)
            self.is_trained = True
            
            logger.info("✓ ML модель успешно обучена")
            return True
        except Exception as e:
            logger.error(f"✗ Ошибка при обучении модели: {e}")
            return False
    
    def predict_dropout_risk(self, features: List[float]) -> float:
        """Предсказание риска отсева"""
        if not SKLEARN_AVAILABLE or not self.is_trained or not self.model:
            # Простая эвристика, если ML недоступна
            return simple_dropout_heuristic(features)
        
        try:
            X = np.array([features])
            X_scaled = self.scaler.transform(X)
            risk_score = self.model.predict_proba(X_scaled)[0][1]
            return float(risk_score)
        except:
            return simple_dropout_heuristic(features)

def simple_dropout_heuristic(features: List[float]) -> float:
    """Простая эвристика без ML"""
    hours_spent, tests_completed, books_completed, games_played, days_inactive = features
    
    # Базовый риск 50%
    risk = 0.5
    
    # Уменьшаем риск если активность высокая
    if hours_spent > 10:
        risk -= 0.2
    if tests_completed > 5:
        risk -= 0.1
    if books_completed > 3:
        risk -= 0.1
    
    # Увеличиваем риск если неактивен
    if days_inactive > 7:
        risk += 0.3
    
    return max(0, min(1, risk))  # Зажимаем между 0 и 1

# Глобальная ML модель
ml_model = MLModel()

# ==================== REST API ENDPOINTS ====================

@app.get("/")
async def root():
    """Корневой endpoint"""
    return {
        "name": "TedSchoolflow Analytics API",
        "version": "1.0.0",
        "status": "online",
        "sklearn_available": SKLEARN_AVAILABLE,
        "endpoints": {
            "auth": "/api/auth/login",
            "progress": "/api/progress/{user_id}",
            "stats": "/api/stats/{user_id}",
            "predictions": "/api/predictions/{user_id}",
            "results": "/api/test-results"
        }
    }

@app.post("/api/auth/login")
async def login(user_id: str, name: str = "User"):
    """Вход пользователя"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute('INSERT OR IGNORE INTO users (id, name) VALUES (?, ?)',
                      (user_id, name))
        cursor.execute('UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?',
                      (user_id,))
        
        conn.commit()
        conn.close()
        
        token = create_jwt_token(user_id)
        logger.info(f"✓ Пользователь {user_id} вошел в систему")
        
        return {
            "status": "success",
            "token": token,
            "user_id": user_id,
            "message": "Успешно авторизованы"
        }
    except Exception as e:
        logger.error(f"✗ Ошибка входа: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/progress")
async def update_progress(
    progress: UserProgress,
    user_id: str = Depends(get_current_user)
):
    """Обновление прогресса пользователя"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO progress 
            (user_id, books_completed, tests_completed, games_played, hours_spent, last_activity)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(user_id) DO UPDATE SET
            books_completed = excluded.books_completed,
            tests_completed = excluded.tests_completed,
            games_played = excluded.games_played,
            hours_spent = excluded.hours_spent,
            last_activity = CURRENT_TIMESTAMP
        ''', (user_id, progress.books_completed, progress.tests_completed, 
              progress.games_played, progress.hours_spent))
        
        conn.commit()
        conn.close()
        
        return {
            "status": "success",
            "message": "Прогресс обновлен",
            "data": progress.dict()
        }
    except Exception as e:
        logger.error(f"✗ Ошибка обновления прогресса: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/progress/{user_id}")
async def get_progress(
    user_id: str,
    current_user: str = Depends(get_current_user)
):
    """Получение прогресса пользователя"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT books_completed, tests_completed, games_played, hours_spent, last_activity
            FROM progress WHERE user_id = ?
        ''', (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return {
                "user_id": user_id,
                "books_completed": 0,
                "tests_completed": 0,
                "games_played": 0,
                "hours_spent": 0
            }
        
        return {
            "user_id": user_id,
            "books_completed": row[0],
            "tests_completed": row[1],
            "games_played": row[2],
            "hours_spent": row[3],
            "last_activity": row[4]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/test-results")
async def submit_test_result(
    result: TestResult,
    user_id: str = Depends(get_current_user)
):
    """Отправка результата теста"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO test_results
            (user_id, test_id, questions_correct, total_questions, time_spent_seconds, difficulty_level)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, result.test_id, result.questions_correct, result.total_questions,
              result.time_spent_seconds, result.difficulty_level))
        
        conn.commit()
        conn.close()
        
        # Рассчитаем оценку
        score = (result.questions_correct / result.total_questions) * 100
        
        return {
            "status": "success",
            "score": score,
            "message": f"Результат сохранен: {int(score)}%"
        }
    except Exception as e:
        logger.error(f"✗ Ошибка сохранения результата: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/stats/{user_id}")
async def get_stats(
    user_id: str,
    current_user: str = Depends(get_current_user)
):
    """Получение статистики пользователя"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Количество сессий
        cursor.execute(
            'SELECT COUNT(*) FROM test_results WHERE user_id = ?',
            (user_id,)
        )
        total_sessions = cursor.fetchone()[0]
        
        # Средняя длина сессии
        cursor.execute(
            'SELECT AVG(time_spent_seconds) FROM test_results WHERE user_id = ?',
            (user_id,)
        )
        avg_time = cursor.fetchone()[0] or 0
        
        # Процент завершения
        cursor.execute(
            'SELECT AVG(CAST(questions_correct AS FLOAT) / total_questions) FROM test_results WHERE user_id = ?',
            (user_id,)
        )
        completion_rate = (cursor.fetchone()[0] or 0) * 100
        
        conn.close()
        
        performance_score = min(100, (total_sessions * 5) + completion_rate) / 2
        
        return UserStats(
            user_id=user_id,
            total_sessions=total_sessions,
            average_session_time=avg_time / 60 if avg_time else 0,
            completion_rate=completion_rate,
            performance_score=performance_score,
            predictions={}
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/predictions/{user_id}")
async def predict_dropout(
    user_id: str,
    current_user: str = Depends(get_current_user)
):
    """Предсказание риска отсева"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT hours_spent, tests_completed, books_completed, games_played
            FROM progress WHERE user_id = ?
        ''', (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            features = [0, 0, 0, 0, 0]
        else:
            # Рассчитываем дни неактивности (просто для примера)
            features = list(row) + [0]
        
        # Предсказываем риск
        risk_score = ml_model.predict_dropout_risk(features)
        
        # Рекомендация
        if risk_score > 0.7:
            recommendation = "⚠️ Высокий риск. Требуется внимание учителя."
            factors = ["Низкая активность", "Мало завершенных тестов"]
        elif risk_score > 0.4:
            recommendation = "⚡ Средний риск. Нужна мотивация."
            factors = ["Неравномерная активность"]
        else:
            recommendation = "✓ Низкий риск. Хороший прогресс!"
            factors = []
        
        return DropoutPrediction(
            user_id=user_id,
            risk_score=risk_score,
            recommendation=recommendation,
            factors=factors
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/achievements/{user_id}")
async def earn_achievement(
    user_id: str,
    achievement: AchievementData,
    current_user: str = Depends(get_current_user)
):
    """Сохранение достижения"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO achievements
            (user_id, achievement_id, title, points)
            VALUES (?, ?, ?, ?)
        ''', (user_id, achievement.achievement_id, achievement.title, achievement.points))
        
        conn.commit()
        conn.close()
        
        return {
            "status": "success",
            "message": f"Достижение '{achievement.title}' получено!",
            "points": achievement.points
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Проверка здоровья API"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database": "connected",
        "sklearn_available": SKLEARN_AVAILABLE,
        "ml_model_trained": ml_model.is_trained
    }

# ==================== ЗАПУСК ====================

if __name__ == "__main__":
    import uvicorn
    print("🚀 Запуск TedSchoolflow Analytics API...")
    print("📍 http://localhost:8000")
    print("📚 Документация: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
