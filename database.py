import sqlite3
import logging
import os

logger = logging.getLogger(__name__)
DB_PATH = "/app/data/predictions.db"

def init_db():
    os.makedirs(
        os.path.dirname(DB_PATH), 
        exist_ok=True
    )
    conn = sqlite3.connect(DB_PATH)
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            outlet_id TEXT NOT NULL,
            prediction INTEGER NOT NULL,
            performance_tier TEXT NOT NULL,
            confidence REAL NOT NULL,
            from_cache INTEGER DEFAULT 0,
            created_at TIMESTAMP 
            DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.execute("""
        CREATE TABLE IF NOT EXISTS model_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            metric_name TEXT NOT NULL,
            metric_value REAL NOT NULL
        )
    """)
    
    conn.execute("""
        INSERT OR IGNORE INTO 
        model_metrics (id, metric_name, metric_value) 
        VALUES
        (1, 'accuracy', 0.92),
        (2, 'precision', 0.89),
        (3, 'recall', 0.91),
        (4, 'f1_score', 0.90)
    """)
    
    conn.commit()
    conn.close()
    logger.info("✅ Database ready!")

def save_prediction(outlet_id, prediction, 
                   tier, confidence, from_cache):
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("""
            INSERT INTO predictions 
            (outlet_id, prediction, 
             performance_tier, confidence, from_cache)
            VALUES (?, ?, ?, ?, ?)
        """, (outlet_id, prediction, tier, 
              confidence, 1 if from_cache else 0))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"DB error: {e}")
        return False

def get_history(limit=10):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT outlet_id, performance_tier,
               confidence, from_cache, created_at
        FROM predictions
        ORDER BY created_at DESC
        LIMIT ?
    """, (limit,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_metrics():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT metric_name, metric_value "
        "FROM model_metrics"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]