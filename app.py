from contextlib import asynccontextmanager
from fastapi import FastAPI
import psycopg2
import os
from datetime import datetime

# Директорія для файлових логів
os.makedirs("/app/logs", exist_ok=True)
LOG_FILE = "/app/logs/security_audit.log"

def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "db"),
        database=os.environ.get("POSTGRES_DB", "cyberdb"),
        user=os.environ.get("POSTGRES_USER", "admin"),
        password=os.environ.get("POSTGRES_PASSWORD", "secret_pass")
    )

# Новий механізм Lifespan замість on_event
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- Логіка STARTUP (виконується до запуску сервера) ---
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS security_logs (
                id SERIAL PRIMARY KEY,
                timestamp TIMESTAMP NOT NULL,
                message TEXT NOT NULL
            )
        """)
        conn.commit()
        cur.close()
        conn.close()
        print("Таблиця security_logs успішно ініціалізована.")
    except Exception as e:
        print(f"Помилка ініціалізації БД: {e}")
        
    yield  # У цей момент управління передається FastAPI, і додаток починає приймати запити

    # --- Логіка SHUTDOWN (виконується після зупинки сервера) ---
    print("Додаток безпечно зупиняється...")

# Передаємо lifespan під час ініціалізації додатку
app = FastAPI(lifespan=lifespan)

def log_security_event(message: str):
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    timestamp_db = datetime.now()
    
    # 1. Запис у текстовий файл
    try:
        with open(LOG_FILE, "a") as f:
            f.write(f"[{timestamp_str}] {message}\n")
    except Exception as e:
        print(f"Помилка файлу: {e}")

    # 2. Запис у БД
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO security_logs (timestamp, message) VALUES (%s, %s)",
            (timestamp_db, message)
        )
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Помилка БД: {e}")

@app.get("/")
def read_root():
    log_security_event("Access granted to root endpoint")
    return {"message": "Secure API is running. Logs saved to DB and File."}

@app.get("/db-status")
def check_db():
    try:
        conn = get_db_connection()
        conn.close()
        log_security_event("Database connection verified")
        return {"status": "success"}
    except Exception as e:
        return {"status": "error", "message": str(e)}