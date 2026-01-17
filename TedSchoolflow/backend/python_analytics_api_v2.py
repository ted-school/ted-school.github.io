#!/usr/bin/env python3
"""
TedSchoolflow API - Улучшенный FastAPI сервер
Система управления пользователями, аутентификацией, и аналитикой
"""

from fastapi import FastAPI, HTTPException, Depends, Header, BackgroundTasks, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from pydantic import BaseModel, Field, EmailStr, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import json
import sqlite3
import hashlib
import jwt
import secrets
import re
from pathlib import Path
from enum import Enum

# Безопасный импорт sklearn
try:
    from sklearn.preprocessing import StandardScaler
    from sklearn.ensemble import RandomForestClassifier
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("⚠️ scikit-learn не установлена. ML функции отключены.")
    print("   Установите: pip3 install scikit-learn numpy pandas")

import numpy as np
import logging

# Конфигурация логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация приложения
app = FastAPI(
    title="TedSchoolflow API",
    description="API для управления пользователями, аутентификацией и аналитикой",
    version="2.0.0"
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
JWT_SECRET = "tedschoolflow_secret_key_2024_secure"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24
DATABASE_PATH = "tedschoolflow.db"
TEACHER_CODE = "TEACHER2024SECRET"

# Перечисления
class UserRole(str, Enum):
    STUDENT = "student"
    TEACHER = "teacher"
    ADMIN = "admin"

class DifficultyLevel(str, Enum):
    EASY = "Легко"
    MEDIUM = "Средне"
    HARD = "Трудно"

# ==================== МОДЕЛИ ДАННЫХ ====================

class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    role: UserRole = UserRole.STUDENT
    class_name: Optional[str] = None
    teacher_code: Optional[str] = None
    birthdate: Optional[str] = None

    @validator('password')
    def validate_password(cls, v):
        if not re.search(r'[a-zA-Z]', v) or not re.search(r'\d', v):
            raise ValueError('Пароль должен содержать буквы и цифры')
        return v

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    role: UserRole
    class_name: Optional[str]
    created_at: str
    progress: Dict[str, Any]

class UserProgress(BaseModel):
    user_id: str
    books_completed: int = 0
    tests_completed: int = 0
    games_played: int = 0
    hours_spent: float = 0
    last_activity: str = Field(default_factory=lambda: datetime.now().isoformat())
    score: float = 0

class TestResult(BaseModel):
    user_id: str
    test_id: str
    questions_correct: int
    total_questions: int
    time_spent_seconds: int
    difficulty_level: str
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class HealthCheck(BaseModel):
    status: str
    version: str
    timestamp: str

# ==================== ИНИЦИАЛИЗАЦИЯ БД ====================

def init_db():
    """Инициализация базы данных"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Таблица пользователей
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            class_name TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Таблица прогресса
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            books_completed INTEGER DEFAULT 0,
            tests_completed INTEGER DEFAULT 0,
            games_played INTEGER DEFAULT 0,
            hours_spent REAL DEFAULT 0,
            total_score REAL DEFAULT 0,
            last_activity TEXT,
            updated_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Таблица результатов тестов
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS test_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            test_id TEXT NOT NULL,
            score REAL NOT NULL,
            questions_correct INTEGER,
            total_questions INTEGER,
            time_spent_seconds INTEGER,
            difficulty_level TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    # Таблица достижений
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            achievement_id TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            earned_at TEXT NOT NULL,
            points INTEGER DEFAULT 10,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    logger.info("✓ База данных инициализирована")

# Инициализировать БД при запуске
init_db()

# ==================== ФУНКЦИИ БЕЗОПАСНОСТИ ====================

def hash_password(password: str) -> str:
    """Хеширование пароля SHA-256 (в production использовать bcrypt!)"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверка пароля"""
    return hash_password(plain_password) == hashed_password

def create_access_token(user_id: str, role: str) -> str:
    """Создание JWT токена"""
    payload = {
        'user_id': user_id,
        'role': role,
        'exp': datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_token(token: str) -> Dict:
    """Проверка JWT токена"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Токен истёк")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный токен")

# ==================== ENDPOINTS ===================

@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Проверка здоровья API"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat()
    }

# ===== АВТОРИЗАЦИЯ =====

@app.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    """Регистрация нового пользователя"""
    
    # Проверка кода учителя
    if user_data.role == UserRole.TEACHER:
        if user_data.teacher_code != TEACHER_CODE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Неверный код учителя"
            )
    
    # Проверка возраста администратора
    if user_data.role == UserRole.ADMIN:
        if not user_data.birthdate:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Администраторы должны указать дату рождения"
            )
        birth = datetime.fromisoformat(user_data.birthdate)
        age = (datetime.now() - birth).days // 365
        if age < 18:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Администраторы должны быть старше 18 лет"
            )
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Проверка на существование email
    cursor.execute("SELECT id FROM users WHERE email = ?", (user_data.email,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email уже зарегистрирован"
        )
    
    # Создание пользователя
    user_id = 'user_' + secrets.token_hex(8)
    hashed_password = hash_password(user_data.password)
    now = datetime.now().isoformat()
    
    cursor.execute('''
        INSERT INTO users (id, name, email, password, role, class_name, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, user_data.name, user_data.email, hashed_password, user_data.role, 
          user_data.class_name, now, now))
    
    # Создание записи прогресса
    cursor.execute('''
        INSERT INTO user_progress (user_id, last_activity, updated_at)
        VALUES (?, ?, ?)
    ''', (user_id, now, now))
    
    conn.commit()
    
    # Создание токена
    token = create_access_token(user_id, user_data.role)
    
    conn.close()
    
    logger.info(f"✓ Новый пользователь: {user_data.email} ({user_data.role})")
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "name": user_data.name,
            "email": user_data.email,
            "role": user_data.role,
            "class_name": user_data.class_name,
            "created_at": now,
            "progress": {
                "books_completed": 0,
                "tests_completed": 0,
                "games_played": 0,
                "hours_spent": 0,
                "total_score": 0
            }
        }
    }

@app.post("/auth/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    """Вход в систему"""
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users WHERE email = ?", (credentials.email,))
    user_row = cursor.fetchone()
    
    if not user_row or not verify_password(credentials.password, user_row[3]):
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверные учетные данные"
        )
    
    user_id, name, email, _, role, class_name, created_at, _, _ = user_row
    
    # Получить прогресс
    cursor.execute('''
        SELECT books_completed, tests_completed, games_played, hours_spent, total_score
        FROM user_progress WHERE user_id = ?
    ''', (user_id,))
    progress_row = cursor.fetchone()
    
    progress = {
        "books_completed": progress_row[0] if progress_row else 0,
        "tests_completed": progress_row[1] if progress_row else 0,
        "games_played": progress_row[2] if progress_row else 0,
        "hours_spent": progress_row[3] if progress_row else 0,
        "total_score": progress_row[4] if progress_row else 0
    }
    
    conn.close()
    
    token = create_access_token(user_id, role)
    
    logger.info(f"✓ Пользователь вошел: {email}")
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "name": name,
            "email": email,
            "role": role,
            "class_name": class_name,
            "created_at": created_at,
            "progress": progress
        }
    }

@app.get("/auth/verify")
async def verify_auth(authorization: str = Header(None)):
    """Проверка авторизации"""
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    try:
        token = authorization.replace("Bearer ", "")
        payload = verify_token(token)
        return {"valid": True, "user_id": payload['user_id']}
    except:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

# ===== ПОЛЬЗОВАТЕЛИ =====

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, authorization: str = Header(None)):
    """Получить информацию пользователя"""
    
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    
    if payload['user_id'] != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, name, email, role, class_name, created_at FROM users WHERE id = ?
    ''', (user_id,))
    
    user_row = cursor.fetchone()
    if not user_row:
        conn.close()
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    cursor.execute('''
        SELECT books_completed, tests_completed, games_played, hours_spent, total_score
        FROM user_progress WHERE user_id = ?
    ''', (user_id,))
    
    progress_row = cursor.fetchone()
    progress = {
        "books_completed": progress_row[0] if progress_row else 0,
        "tests_completed": progress_row[1] if progress_row else 0,
        "games_played": progress_row[2] if progress_row else 0,
        "hours_spent": progress_row[3] if progress_row else 0,
        "total_score": progress_row[4] if progress_row else 0
    }
    
    conn.close()
    
    return {
        "id": user_row[0],
        "name": user_row[1],
        "email": user_row[2],
        "role": user_row[3],
        "class_name": user_row[4],
        "created_at": user_row[5],
        "progress": progress
    }

@app.put("/users/{user_id}")
async def update_user(user_id: str, update_data: Dict, authorization: str = Header(None)):
    """Обновить информацию пользователя"""
    
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    
    if payload['user_id'] != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    if 'name' in update_data:
        cursor.execute('''
            UPDATE users SET name = ?, updated_at = ? WHERE id = ?
        ''', (update_data['name'], datetime.now().isoformat(), user_id))
    
    if 'class_name' in update_data:
        cursor.execute('''
            UPDATE users SET class_name = ?, updated_at = ? WHERE id = ?
        ''', (update_data['class_name'], datetime.now().isoformat(), user_id))
    
    conn.commit()
    conn.close()
    
    return {"status": "updated"}

# ===== ПРОГРЕСС =====

@app.get("/progress/{user_id}")
async def get_progress(user_id: str, authorization: str = Header(None)):
    """Получить прогресс пользователя"""
    
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    token = authorization.replace("Bearer ", "")
    verify_token(token)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT books_completed, tests_completed, games_played, hours_spent, total_score
        FROM user_progress WHERE user_id = ?
    ''', (user_id,))
    
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    
    return {
        "user_id": user_id,
        "books_completed": row[0],
        "tests_completed": row[1],
        "games_played": row[2],
        "hours_spent": row[3],
        "total_score": row[4]
    }

@app.post("/progress/{user_id}/update")
async def update_progress(user_id: str, progress: UserProgress, authorization: str = Header(None)):
    """Обновить прогресс пользователя"""
    
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    
    if payload['user_id'] != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE user_progress 
        SET books_completed = ?, tests_completed = ?, games_played = ?,
            hours_spent = ?, total_score = ?, last_activity = ?, updated_at = ?
        WHERE user_id = ?
    ''', (
        progress.books_completed,
        progress.tests_completed,
        progress.games_played,
        progress.hours_spent,
        progress.score,
        progress.last_activity,
        datetime.now().isoformat(),
        user_id
    ))
    
    conn.commit()
    conn.close()
    
    return {"status": "updated"}

# ===== РЕЗУЛЬТАТЫ ТЕСТОВ =====

@app.post("/test-results")
async def create_test_result(result: TestResult, authorization: str = Header(None)):
    """Сохранить результат теста"""
    
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    
    if payload['user_id'] != result.user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    score = (result.questions_correct / result.total_questions) * 100
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO test_results 
        (user_id, test_id, score, questions_correct, total_questions, 
         time_spent_seconds, difficulty_level, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        result.user_id,
        result.test_id,
        score,
        result.questions_correct,
        result.total_questions,
        result.time_spent_seconds,
        result.difficulty_level,
        result.timestamp
    ))
    
    conn.commit()
    conn.close()
    
    return {
        "status": "saved",
        "score": score,
        "timestamp": result.timestamp
    }

@app.get("/test-results/{user_id}")
async def get_test_results(user_id: str, authorization: str = Header(None)):
    """Получить результаты тестов пользователя"""
    
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    
    if payload['user_id'] != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, test_id, score, questions_correct, total_questions, 
               time_spent_seconds, difficulty_level, created_at
        FROM test_results WHERE user_id = ? ORDER BY created_at DESC
    ''', (user_id,))
    
    results = []
    for row in cursor.fetchall():
        results.append({
            "id": row[0],
            "test_id": row[1],
            "score": row[2],
            "questions_correct": row[3],
            "total_questions": row[4],
            "time_spent_seconds": row[5],
            "difficulty_level": row[6],
            "created_at": row[7]
        })
    
    conn.close()
    
    return {"results": results}

# ===== АНАЛИТИКА =====

@app.get("/analytics/students")
async def get_students_analytics(authorization: str = Header(None)):
    """Получить аналитику всех студентов"""
    
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    
    token = authorization.replace("Bearer ", "")
    payload = verify_token(token)
    
    if payload['role'] != 'admin':
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT u.id, u.name, u.email, u.class_name, p.books_completed, 
               p.tests_completed, p.games_played, p.hours_spent
        FROM users u
        LEFT JOIN user_progress p ON u.id = p.user_id
        WHERE u.role = 'student'
    ''')
    
    students = []
    for row in cursor.fetchall():
        students.append({
            "id": row[0],
            "name": row[1],
            "email": row[2],
            "class": row[3],
            "books_completed": row[4] or 0,
            "tests_completed": row[5] or 0,
            "games_played": row[6] or 0,
            "hours_spent": row[7] or 0
        })
    
    conn.close()
    
    return {"students": students, "total": len(students)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
