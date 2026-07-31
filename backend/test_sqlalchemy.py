"""
Test SQLAlchemy ORM Integration
Quick verification that SQLAlchemy works correctly
"""

from app.db.session import get_db_manager
from app.db.repository import JobRepository

def test_connection():
    """Test database connection"""
    print("\n=== Testing SQLAlchemy Connection ===\n")
    db = get_db_manager()
    print("[OK] Database manager initialized")
    print(f"[OK] Database URL: {db.engine.url}")
    return db

def test_query_jobs(db):
    """Test querying jobs"""
    print("\n=== Testing Query Operations ===\n")

    with db.session_scope() as session:
        repo = JobRepository(session)

        # Get all jobs
        all_jobs = repo.get_all_jobs()
        print(f"[OK] Found {len(all_jobs)} total jobs")

        # Get statistics
        stats = repo.get_statistics()
        print(f"[OK] Statistics:")
        print(f"    - Total jobs: {stats['total_jobs']}")
        print(f"    - By status: {stats['by_status']}")
        print(f"    - By type: {stats['by_type']}")

        # Get jobs by status
        completed = repo.get_jobs_by_status('completed')
        failed = repo.get_jobs_by_status('failed')
        print(f"[OK] Completed jobs: {len(completed)}")
        print(f"[OK] Failed jobs: {len(failed)}")

        # Display sample job
        if all_jobs:
            job = all_jobs[0]
            job_dict = repo.job_to_dict(job)
            print(f"\n[OK] Sample job:")
            print(f"    - ID: {job_dict['job_id']}")
            print(f"    - Type: {job_dict['type']}")
            print(f"    - Status: {job_dict['status']}")
            print(f"    - Created: {job_dict['created_at']}")
            if job_dict.get('metadata'):
                print(f"    - Metadata: {job_dict['metadata']}")

def test_relationships(db):
    """Test ORM relationships"""
    print("\n=== Testing ORM Relationships ===\n")

    with db.session_scope() as session:
        repo = JobRepository(session)
        jobs = repo.get_all_jobs()

        for job in jobs:
            print(f"Job {job.job_id[:8]}:")
            print(f"  - Metadata: {'Yes' if job.job_metadata else 'No'}")
            print(f"  - Results: {'Yes' if job.results else 'No'}")
            print(f"  - Batch Results: {'Yes' if job.batch_results else 'No'}")

            if job.job_metadata:
                print(f"    Developer: {job.job_metadata.developer or 'N/A'}")

        print("\n[OK] Relationships loaded correctly")

def main():
    """Run all tests"""
    try:
        print("\n" + "="*60)
        print("SQLAlchemy ORM Integration Test")
        print("="*60)

        db = test_connection()
        test_query_jobs(db)
        test_relationships(db)

        print("\n" + "="*60)
        print("[SUCCESS] All SQLAlchemy tests passed!")
        print("="*60 + "\n")

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0

if __name__ == "__main__":
    exit(main())
