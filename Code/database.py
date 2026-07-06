import sqlite3
from datetime import datetime
import os

DB_NAME = "vbcua_core.db"

def init_db():
    """
    Initialize the SQLite database with the full 10-table normalized ER schema.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. USER Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS USER (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100),
        email VARCHAR(150),
        role VARCHAR(20),
        created_at DATETIME
    )''')

    # 2. SESSION Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS SESSION (
        session_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        started_at DATETIME,
        ended_at DATETIME,
        status VARCHAR(20),
        FOREIGN KEY (user_id) REFERENCES USER(user_id)
    )''')

    # 3. AUDIO_FILE Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS AUDIO_FILE (
        audio_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        file_name VARCHAR(255),
        file_path VARCHAR(255),
        duration_sec FLOAT,
        uploaded_at DATETIME,
        status VARCHAR(20),
        FOREIGN KEY (user_id) REFERENCES USER(user_id)
    )''')

    # 4. REFERENCE_CONCEPT Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS REFERENCE_CONCEPT (
        ref_concept_id INTEGER PRIMARY KEY AUTOINCREMENT,
        concept_title VARCHAR(255),
        concept_text TEXT,
        created_at DATETIME
    )''')

    # 5. TRANSCRIPT Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS TRANSCRIPT (
        transcript_id INTEGER PRIMARY KEY AUTOINCREMENT,
        audio_id INTEGER,
        transcript_text TEXT,
        created_at DATETIME,
        FOREIGN KEY (audio_id) REFERENCES AUDIO_FILE(audio_id)
    )''')

    # 6. AUDIO_FEATURE Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS AUDIO_FEATURE (
        feature_id INTEGER PRIMARY KEY AUTOINCREMENT,
        audio_id INTEGER,
        pause_ratio FLOAT,
        rms_energy FLOAT,
        zero_crossing_rate FLOAT,
        duration_sec FLOAT,
        created_at DATETIME,
        FOREIGN KEY (audio_id) REFERENCES AUDIO_FILE(audio_id)
    )''')

    # 7. FILLER_WORD_STATS Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS FILLER_WORD_STATS (
        filler_id INTEGER PRIMARY KEY AUTOINCREMENT,
        transcript_id INTEGER,
        filler_word_count INT,
        total_words INT,
        filler_ratio FLOAT,
        created_at DATETIME,
        FOREIGN KEY (transcript_id) REFERENCES TRANSCRIPT(transcript_id)
    )''')

    # 8. SEMANTIC_SIMILARITY Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS SEMANTIC_SIMILARITY (
        similarity_id INTEGER PRIMARY KEY AUTOINCREMENT,
        transcript_id INTEGER,
        ref_concept_id INTEGER,
        similarity_score FLOAT,
        created_at DATETIME,
        FOREIGN KEY (transcript_id) REFERENCES TRANSCRIPT(transcript_id),
        FOREIGN KEY (ref_concept_id) REFERENCES REFERENCE_CONCEPT(ref_concept_id)
    )''')

    # 9. EVALUATION_RESULT Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS EVALUATION_RESULT (
        result_id INTEGER PRIMARY KEY AUTOINCREMENT,
        audio_id INTEGER,
        ref_concept_id INTEGER,
        overall_score FLOAT,
        understanding_level VARCHAR(20),
        created_at DATETIME,
        notes TEXT,
        FOREIGN KEY (audio_id) REFERENCES AUDIO_FILE(audio_id),
        FOREIGN KEY (ref_concept_id) REFERENCES REFERENCE_CONCEPT(ref_concept_id)
    )''')

    # 10. REPORT Table
    cursor.execute('''CREATE TABLE IF NOT EXISTS REPORT (
        report_id INTEGER PRIMARY KEY AUTOINCREMENT,
        result_id INTEGER,
        pdf_path VARCHAR(255),
        generated_at DATETIME,
        file_size_kb INT,
        FOREIGN KEY (result_id) REFERENCES EVALUATION_RESULT(result_id)
    )''')

    conn.commit()
    
    # Create default user if none exists
    cursor.execute("SELECT COUNT(*) FROM USER")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO USER (name, email, role, created_at) VALUES (?, ?, ?, ?)", 
                       ("Guest User", "guest@vbcua.com", "student", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()

    conn.close()

def save_session_detailed(audio_data: dict, concept_text: str, transcript_text: str, 
                         audio_features: dict, filler_stats: dict, 
                         similarity_score: float, final_scores: dict, ai_feedback: str, pdf_path: str = ""):
    """
    Inserts data across all 10 normalized tables.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    try:
        # Get default user
        cursor.execute("SELECT user_id FROM USER LIMIT 1")
        user_id = cursor.fetchone()[0]
        
        # 1. Start SESSION
        cursor.execute("INSERT INTO SESSION (user_id, started_at, ended_at, status) VALUES (?, ?, ?, ?)",
                      (user_id, current_time, current_time, "COMPLETED"))
        
        # 2. Save AUDIO_FILE
        cursor.execute("INSERT INTO AUDIO_FILE (user_id, file_name, file_path, duration_sec, uploaded_at, status) VALUES (?, ?, ?, ?, ?, ?)",
                      (user_id, audio_data.get('name', 'audio.wav'), audio_data.get('path', ''), 
                       audio_features.get('duration', 0), current_time, "PROCESSED"))
        audio_id = cursor.lastrowid
        
        # 3. Save REFERENCE_CONCEPT
        cursor.execute("INSERT INTO REFERENCE_CONCEPT (concept_title, concept_text, created_at) VALUES (?, ?, ?)",
                      ("Concept Evaluation", concept_text, current_time))
        ref_concept_id = cursor.lastrowid
        
        # 4. Save TRANSCRIPT
        cursor.execute("INSERT INTO TRANSCRIPT (audio_id, transcript_text, created_at) VALUES (?, ?, ?)",
                      (audio_id, transcript_text, current_time))
        transcript_id = cursor.lastrowid
        
        # 5. Save AUDIO_FEATURE
        cursor.execute("INSERT INTO AUDIO_FEATURE (audio_id, pause_ratio, rms_energy, zero_crossing_rate, duration_sec, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                      (audio_id, audio_features.get('pause_ratio', 0), audio_features.get('mean_rms', 0), 
                       0, audio_features.get('duration', 0), current_time))
                       
        # 6. Save FILLER_WORD_STATS
        cursor.execute("INSERT INTO FILLER_WORD_STATS (transcript_id, filler_word_count, total_words, filler_ratio, created_at) VALUES (?, ?, ?, ?, ?)",
                      (transcript_id, filler_stats.get('total_fillers', 0), filler_stats.get('total_words', 0), 
                       filler_stats.get('filler_ratio', 0), current_time))
                       
        # 7. Save SEMANTIC_SIMILARITY
        cursor.execute("INSERT INTO SEMANTIC_SIMILARITY (transcript_id, ref_concept_id, similarity_score, created_at) VALUES (?, ?, ?, ?)",
                      (transcript_id, ref_concept_id, similarity_score, current_time))
                      
        # 8. Save EVALUATION_RESULT
        cursor.execute("INSERT INTO EVALUATION_RESULT (audio_id, ref_concept_id, overall_score, understanding_level, created_at, notes) VALUES (?, ?, ?, ?, ?, ?)",
                      (audio_id, ref_concept_id, final_scores['final_score'], final_scores['classification'], current_time, ai_feedback))
        result_id = cursor.lastrowid
        
        # 9. Save REPORT
        if pdf_path and os.path.exists(pdf_path):
            file_size = int(os.path.getsize(pdf_path) / 1024)
            cursor.execute("INSERT INTO REPORT (result_id, pdf_path, generated_at, file_size_kb) VALUES (?, ?, ?, ?)",
                          (result_id, pdf_path, current_time, file_size))
                          
        conn.commit()
    except Exception as e:
        print(f"DB Error: {e}")
        conn.rollback()
    finally:
        conn.close()

def get_history_detailed():
    """
    Retrieves history by joining the relevant tables.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    query = '''
    SELECT 
        e.result_id as id,
        e.created_at as date_time,
        r.concept_text as reference_concept,
        t.transcript_text as transcript,
        e.overall_score as final_score,
        e.understanding_level as classification,
        s.similarity_score as semantic_score,
        e.notes as ai_feedback
    FROM EVALUATION_RESULT e
    JOIN REFERENCE_CONCEPT r ON e.ref_concept_id = r.ref_concept_id
    JOIN AUDIO_FILE a ON e.audio_id = a.audio_id
    JOIN TRANSCRIPT t ON a.audio_id = t.audio_id
    JOIN SEMANTIC_SIMILARITY s ON t.transcript_id = s.transcript_id
    ORDER BY e.result_id DESC
    '''
    
    cursor.execute(query)
    rows = cursor.fetchall()
    column_names = [description[0] for description in cursor.description]
    conn.close()
    
    history = []
    for row in rows:
        history.append(dict(zip(column_names, row)))
        
    return history
