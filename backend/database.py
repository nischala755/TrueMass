"""
TrueMass Database Module
SQLite database operations for mass balance evaluation system
"""
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from contextlib import contextmanager

DATABASE_PATH = "truemass.db"

@contextmanager
def get_db():
    """Context manager for database connections"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_database():
    """Initialize database with schema"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Studies table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS studies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                api_name TEXT NOT NULL,
                description TEXT,
                analyst TEXT,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Samples table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS samples (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_id INTEGER NOT NULL,
                stress_condition TEXT NOT NULL,
                time_point TEXT,
                initial_api_percent REAL NOT NULL,
                final_api_percent REAL NOT NULL,
                degradants JSON,
                total_degradants_percent REAL,
                theoretical_mass REAL,
                recovered_mass REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (study_id) REFERENCES studies (id)
            )
        ''')
        
        # Analysis Results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analysis_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_id INTEGER NOT NULL,
                sample_id INTEGER,
                smb_value REAL,
                amb_value REAL,
                ambd_value REAL,
                rmb_value REAL,
                rmbd_value REAL,
                overall_score REAL,
                status TEXT,
                validation_results JSON,
                recommendations JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (study_id) REFERENCES studies (id),
                FOREIGN KEY (sample_id) REFERENCES samples (id)
            )
        ''')
        
        conn.commit()

# ============== Study Operations ==============

def create_study(name: str, api_name: str, description: str = "", analyst: str = "") -> int:
    """Create a new study and return its ID"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO studies (name, api_name, description, analyst)
            VALUES (?, ?, ?, ?)
        ''', (name, api_name, description, analyst))
        conn.commit()
        return cursor.lastrowid

def get_all_studies() -> List[Dict]:
    """Get all studies with sample counts"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, 
                   COUNT(DISTINCT sa.id) as sample_count,
                   COUNT(DISTINCT ar.id) as analysis_count
            FROM studies s
            LEFT JOIN samples sa ON s.id = sa.study_id
            LEFT JOIN analysis_results ar ON s.id = ar.study_id
            GROUP BY s.id
            ORDER BY s.created_at DESC
        ''')
        return [dict(row) for row in cursor.fetchall()]

def get_study_by_id(study_id: int) -> Optional[Dict]:
    """Get a single study by ID"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM studies WHERE id = ?', (study_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def update_study_status(study_id: int, status: str):
    """Update study status"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE studies SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (status, study_id))
        conn.commit()

# ============== Sample Operations ==============

def create_sample(study_id: int, stress_condition: str, time_point: str,
                  initial_api: float, final_api: float, degradants: List[Dict],
                  theoretical_mass: float = 100.0, recovered_mass: float = None) -> int:
    """Create a new sample"""
    total_degradants = sum(d.get('percent', 0) for d in degradants)
    if recovered_mass is None:
        recovered_mass = final_api + total_degradants
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO samples (study_id, stress_condition, time_point, 
                                initial_api_percent, final_api_percent, degradants,
                                total_degradants_percent, theoretical_mass, recovered_mass)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (study_id, stress_condition, time_point, initial_api, final_api,
              json.dumps(degradants), total_degradants, theoretical_mass, recovered_mass))
        conn.commit()
        return cursor.lastrowid

def get_samples_by_study(study_id: int) -> List[Dict]:
    """Get all samples for a study"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM samples WHERE study_id = ? ORDER BY created_at
        ''', (study_id,))
        samples = []
        for row in cursor.fetchall():
            sample = dict(row)
            sample['degradants'] = json.loads(sample['degradants']) if sample['degradants'] else []
            samples.append(sample)
        return samples

def get_sample_by_id(sample_id: int) -> Optional[Dict]:
    """Get a single sample"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM samples WHERE id = ?', (sample_id,))
        row = cursor.fetchone()
        if row:
            sample = dict(row)
            sample['degradants'] = json.loads(sample['degradants']) if sample['degradants'] else []
            return sample
        return None

# ============== Analysis Results Operations ==============

def save_analysis_result(study_id: int, sample_id: int, results: Dict) -> int:
    """Save analysis results"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO analysis_results 
            (study_id, sample_id, smb_value, amb_value, ambd_value, rmb_value, rmbd_value,
             overall_score, status, validation_results, recommendations)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            study_id, sample_id,
            results.get('smb'), results.get('amb'), results.get('ambd'),
            results.get('rmb'), results.get('rmbd'),
            results.get('overall_score'), results.get('status'),
            json.dumps(results.get('validation', {})),
            json.dumps(results.get('recommendations', []))
        ))
        conn.commit()
        return cursor.lastrowid

def get_analysis_results(study_id: int) -> List[Dict]:
    """Get all analysis results for a study"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ar.*, s.stress_condition, s.time_point
            FROM analysis_results ar
            LEFT JOIN samples s ON ar.sample_id = s.id
            WHERE ar.study_id = ?
            ORDER BY ar.created_at DESC
        ''', (study_id,))
        results = []
        for row in cursor.fetchall():
            result = dict(row)
            result['validation_results'] = json.loads(result['validation_results']) if result['validation_results'] else {}
            result['recommendations'] = json.loads(result['recommendations']) if result['recommendations'] else []
            results.append(result)
        return results

def get_latest_study_analysis(study_id: int) -> Optional[Dict]:
    """Get the most recent analysis result for a study"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM analysis_results 
            WHERE study_id = ? 
            ORDER BY created_at DESC LIMIT 1
        ''', (study_id,))
        row = cursor.fetchone()
        if row:
            result = dict(row)
            result['validation_results'] = json.loads(result['validation_results']) if result['validation_results'] else {}
            result['recommendations'] = json.loads(result['recommendations']) if result['recommendations'] else []
            return result
        return None

# ============== Dashboard Statistics ==============

def get_dashboard_stats() -> Dict:
    """Get overall dashboard statistics"""
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Total studies
        cursor.execute('SELECT COUNT(*) FROM studies')
        total_studies = cursor.fetchone()[0]
        
        # Active studies
        cursor.execute("SELECT COUNT(*) FROM studies WHERE status = 'active'")
        active_studies = cursor.fetchone()[0]
        
        # Total samples
        cursor.execute('SELECT COUNT(*) FROM samples')
        total_samples = cursor.fetchone()[0]
        
        # Total analyses
        cursor.execute('SELECT COUNT(*) FROM analysis_results')
        total_analyses = cursor.fetchone()[0]
        
        # Average score
        cursor.execute('SELECT AVG(overall_score) FROM analysis_results WHERE overall_score IS NOT NULL')
        avg_score = cursor.fetchone()[0] or 0
        
        # Status distribution
        cursor.execute('''
            SELECT status, COUNT(*) as count 
            FROM analysis_results 
            GROUP BY status
        ''')
        status_dist = {row['status']: row['count'] for row in cursor.fetchall()}
        
        # Recent analyses
        cursor.execute('''
            SELECT ar.*, st.name as study_name, st.api_name
            FROM analysis_results ar
            JOIN studies st ON ar.study_id = st.id
            ORDER BY ar.created_at DESC
            LIMIT 5
        ''')
        recent = []
        for row in cursor.fetchall():
            r = dict(row)
            r['validation_results'] = json.loads(r['validation_results']) if r['validation_results'] else {}
            r['recommendations'] = json.loads(r['recommendations']) if r['recommendations'] else []
            recent.append(r)
        
        return {
            'total_studies': total_studies,
            'active_studies': active_studies,
            'total_samples': total_samples,
            'total_analyses': total_analyses,
            'average_score': round(avg_score, 1),
            'status_distribution': status_dist,
            'recent_analyses': recent
        }

def clear_database():
    """Clear all data (for testing)"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM analysis_results')
        cursor.execute('DELETE FROM samples')
        cursor.execute('DELETE FROM studies')
        conn.commit()
