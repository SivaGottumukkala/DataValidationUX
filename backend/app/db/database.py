"""
SQLite Database for Job Persistence
Replaces JSON file storage with proper database
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from contextlib import contextmanager


class Database:
    """SQLite database manager for validation jobs"""

    def __init__(self, db_path: Optional[str] = None):
        """Initialize database connection"""
        if db_path is None:
            # Default: backend/validations.db
            backend_dir = Path(__file__).parent.parent.parent
            db_path = str(backend_dir / "validations.db")

        self.db_path = db_path
        self.init_database()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def init_database(self):
        """Create tables if they don't exist"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Main jobs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    progress INTEGER DEFAULT 0,
                    message TEXT,
                    source_path TEXT,
                    target_path TEXT,
                    output_name TEXT,
                    key_column TEXT,
                    folder_path TEXT,
                    pattern TEXT,
                    report_path TEXT,
                    report_filename TEXT,
                    error TEXT,
                    created_at TIMESTAMP NOT NULL,
                    updated_at TIMESTAMP NOT NULL,
                    completed_at TIMESTAMP,
                    duration_seconds REAL
                )
            ''')

            # Metadata table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS job_metadata (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    category TEXT,
                    dev_cycle TEXT,
                    developer TEXT,
                    qa TEXT,
                    business_user TEXT,
                    FOREIGN KEY (job_id) REFERENCES jobs (job_id) ON DELETE CASCADE
                )
            ''')

            # Results table (stores validation results as JSON)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS job_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    results_json TEXT,
                    FOREIGN KEY (job_id) REFERENCES jobs (job_id) ON DELETE CASCADE
                )
            ''')

            # Batch results table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS job_batch_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    pairs_detected INTEGER,
                    index_report TEXT,
                    batch_results_json TEXT,
                    FOREIGN KEY (job_id) REFERENCES jobs (job_id) ON DELETE CASCADE
                )
            ''')

            # Create indexes for performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_jobs_created_at ON jobs(created_at)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_jobs_type ON jobs(type)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_jobs_completed_at ON jobs(completed_at)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_metadata_job_id ON job_metadata(job_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_results_job_id ON job_results(job_id)')

            conn.commit()
            print("[OK] Database initialized successfully")

    def save_job(self, job_data: Dict[str, Any]):
        """Save or update a job"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Extract metadata
            metadata = job_data.get('metadata', {})
            results = job_data.get('results')
            batch_results = job_data.get('batch_results')
            pairs_detected = job_data.get('pairs_detected')
            index_report = job_data.get('index_report')

            # Insert or replace main job record
            cursor.execute('''
                INSERT OR REPLACE INTO jobs (
                    job_id, type, status, progress, message,
                    source_path, target_path, output_name, key_column,
                    folder_path, pattern, report_path, report_filename,
                    error, created_at, updated_at, completed_at, duration_seconds
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                job_data.get('job_id'),
                job_data.get('type'),
                job_data.get('status'),
                job_data.get('progress', 0),
                job_data.get('message'),
                job_data.get('source_path'),
                job_data.get('target_path'),
                job_data.get('output_name'),
                job_data.get('key_column'),
                job_data.get('folder_path'),
                job_data.get('pattern'),
                job_data.get('report_path'),
                job_data.get('report_filename'),
                job_data.get('error'),
                job_data.get('created_at'),
                job_data.get('updated_at'),
                job_data.get('completed_at'),
                job_data.get('duration_seconds')
            ))

            # Save metadata if present
            if metadata:
                cursor.execute('DELETE FROM job_metadata WHERE job_id = ?', (job_data['job_id'],))
                cursor.execute('''
                    INSERT INTO job_metadata (
                        job_id, category, dev_cycle, developer, qa, business_user
                    ) VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    job_data['job_id'],
                    metadata.get('category'),
                    metadata.get('dev_cycle'),
                    metadata.get('developer'),
                    metadata.get('qa'),
                    metadata.get('business_user')
                ))

            # Save results if present
            if results:
                cursor.execute('DELETE FROM job_results WHERE job_id = ?', (job_data['job_id'],))
                cursor.execute('''
                    INSERT INTO job_results (job_id, results_json)
                    VALUES (?, ?)
                ''', (job_data['job_id'], json.dumps(results)))

            # Save batch results if present
            if batch_results:
                cursor.execute('DELETE FROM job_batch_results WHERE job_id = ?', (job_data['job_id'],))
                cursor.execute('''
                    INSERT INTO job_batch_results (
                        job_id, pairs_detected, index_report, batch_results_json
                    ) VALUES (?, ?, ?, ?)
                ''', (
                    job_data['job_id'],
                    pairs_detected,
                    index_report,
                    json.dumps(batch_results)
                ))

            conn.commit()

    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get a single job by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Get main job record
            cursor.execute('SELECT * FROM jobs WHERE job_id = ?', (job_id,))
            row = cursor.fetchone()

            if not row:
                return None

            job = dict(row)

            # Get metadata
            cursor.execute('SELECT * FROM job_metadata WHERE job_id = ?', (job_id,))
            metadata_row = cursor.fetchone()
            if metadata_row:
                job['metadata'] = {
                    'category': metadata_row['category'],
                    'dev_cycle': metadata_row['dev_cycle'],
                    'developer': metadata_row['developer'],
                    'qa': metadata_row['qa'],
                    'business_user': metadata_row['business_user']
                }
            else:
                job['metadata'] = {}

            # Get results
            cursor.execute('SELECT results_json FROM job_results WHERE job_id = ?', (job_id,))
            results_row = cursor.fetchone()
            if results_row and results_row['results_json']:
                job['results'] = json.loads(results_row['results_json'])

            # Get batch results
            cursor.execute('SELECT * FROM job_batch_results WHERE job_id = ?', (job_id,))
            batch_row = cursor.fetchone()
            if batch_row:
                job['pairs_detected'] = batch_row['pairs_detected']
                job['index_report'] = batch_row['index_report']
                if batch_row['batch_results_json']:
                    job['batch_results'] = json.loads(batch_row['batch_results_json'])

            return job

    def get_all_jobs(self) -> List[Dict[str, Any]]:
        """Get all jobs"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT job_id FROM jobs ORDER BY created_at DESC')
            job_ids = [row['job_id'] for row in cursor.fetchall()]

        # Get full details for each job
        jobs = []
        for job_id in job_ids:
            job = self.get_job(job_id)
            if job:
                jobs.append(job)

        return jobs

    def get_jobs_by_date_range(self, start_date: datetime, end_date: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Get jobs within a date range"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            if end_date:
                cursor.execute('''
                    SELECT job_id FROM jobs
                    WHERE created_at >= ? AND created_at <= ?
                    ORDER BY created_at DESC
                ''', (start_date, end_date))
            else:
                cursor.execute('''
                    SELECT job_id FROM jobs
                    WHERE created_at >= ?
                    ORDER BY created_at DESC
                ''', (start_date,))

            job_ids = [row['job_id'] for row in cursor.fetchall()]

        jobs = []
        for job_id in job_ids:
            job = self.get_job(job_id)
            if job:
                jobs.append(job)

        return jobs

    def get_jobs_by_type(self, job_type: str) -> List[Dict[str, Any]]:
        """Get all jobs of a specific type"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT job_id FROM jobs
                WHERE type = ?
                ORDER BY created_at DESC
            ''', (job_type,))
            job_ids = [row['job_id'] for row in cursor.fetchall()]

        jobs = []
        for job_id in job_ids:
            job = self.get_job(job_id)
            if job:
                jobs.append(job)

        return jobs

    def delete_job(self, job_id: str):
        """Delete a job (cascades to metadata, results, batch_results)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM jobs WHERE job_id = ?', (job_id,))
            conn.commit()

    def delete_old_jobs(self, days: int = 90):
        """Delete jobs older than specified days"""
        cutoff_date = datetime.now() - timedelta(days=days)

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                DELETE FROM jobs WHERE created_at < ?
            ''', (cutoff_date,))
            deleted_count = cursor.rowcount
            conn.commit()

        return deleted_count

    def get_statistics(self):
        """Get aggregate statistics"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Total jobs
            cursor.execute('SELECT COUNT(*) as count FROM jobs')
            total_jobs = cursor.fetchone()['count']

            # Jobs by status
            cursor.execute('''
                SELECT status, COUNT(*) as count
                FROM jobs
                GROUP BY status
            ''')
            status_counts = {row['status']: row['count'] for row in cursor.fetchall()}

            # Jobs by type
            cursor.execute('''
                SELECT type, COUNT(*) as count
                FROM jobs
                GROUP BY type
            ''')
            type_counts = {row['type']: row['count'] for row in cursor.fetchall()}

            return {
                'total_jobs': total_jobs,
                'by_status': status_counts,
                'by_type': type_counts
            }

    def compact_database(self):
        """Reclaim unused space (VACUUM)"""
        with self.get_connection() as conn:
            conn.execute('VACUUM')
        print("[OK] Database compacted")


# Singleton instance
_db_instance = None

def get_database() -> Database:
    """Get or create database singleton"""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance
