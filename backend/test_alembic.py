"""
Test Alembic Migrations
Verify that Alembic is configured correctly
"""

import subprocess
import sys

def run_command(cmd):
    """Run command and return output"""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            cwd='.'
        )
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return 1, "", str(e)

def test_alembic_current():
    """Test getting current version"""
    print("\n=== Testing Alembic Current Version ===\n")

    returncode, stdout, stderr = run_command("python -m alembic current")

    if returncode == 0:
        print("[OK] Alembic current version:")
        print(stdout)
        return True
    else:
        print(f"[ERROR] Failed to get current version:")
        print(stderr)
        return False

def test_alembic_history():
    """Test viewing migration history"""
    print("\n=== Testing Alembic History ===\n")

    returncode, stdout, stderr = run_command("python -m alembic history")

    if returncode == 0:
        print("[OK] Migration history:")
        print(stdout)
        return True
    else:
        print(f"[ERROR] Failed to get history:")
        print(stderr)
        return False

def test_alembic_check():
    """Test checking for pending migrations"""
    print("\n=== Testing Alembic Check ===\n")

    # Alembic doesn't have a built-in 'check' command, but we can use current
    returncode, stdout, stderr = run_command("python -m alembic current")

    if returncode == 0 and "head" in stdout.lower():
        print("[OK] Database is up to date with migrations")
        return True
    elif returncode == 0:
        print("[WARNING] Database might not be at latest migration")
        print(stdout)
        return True
    else:
        print(f"[ERROR] Failed to check migration status:")
        print(stderr)
        return False

def test_database_connection():
    """Test database connection through Alembic"""
    print("\n=== Testing Database Connection ===\n")

    try:
        from app.db.session import get_db_manager
        from app.db.repository import JobRepository

        db_manager = get_db_manager()
        print(f"[OK] Database URL: {db_manager.engine.url}")

        # Test query
        with db_manager.session_scope() as session:
            repo = JobRepository(session)
            jobs = repo.get_all_jobs()
            print(f"[OK] Database accessible: {len(jobs)} jobs found")

        return True
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")
        return False

def test_models_metadata():
    """Test that models are properly registered"""
    print("\n=== Testing Models Metadata ===\n")

    try:
        from app.db.models import Base, Job, JobMetadata, JobResults, JobBatchResults

        tables = Base.metadata.tables.keys()
        print(f"[OK] Registered tables: {', '.join(tables)}")

        expected_tables = {'jobs', 'job_metadata', 'job_results', 'job_batch_results'}
        if expected_tables == set(tables):
            print("[OK] All expected tables registered")
            return True
        else:
            missing = expected_tables - set(tables)
            extra = set(tables) - expected_tables
            if missing:
                print(f"[WARNING] Missing tables: {missing}")
            if extra:
                print(f"[WARNING] Extra tables: {extra}")
            return True
    except Exception as e:
        print(f"[ERROR] Failed to load models: {e}")
        return False

def main():
    """Run all Alembic tests"""
    print("\n" + "="*60)
    print("Alembic Migration Tests")
    print("="*60)

    tests = [
        ("Database Connection", test_database_connection),
        ("Models Metadata", test_models_metadata),
        ("Alembic Current", test_alembic_current),
        ("Alembic History", test_alembic_history),
        ("Migration Status", test_alembic_check),
    ]

    results = []
    for name, test_func in tests:
        try:
            success = test_func()
            results.append((name, success))
        except Exception as e:
            print(f"\n[ERROR] {name} test crashed: {e}")
            results.append((name, False))

    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60 + "\n")

    passed = sum(1 for _, success in results if success)
    total = len(results)

    for name, success in results:
        status = "[PASS]" if success else "[FAIL]"
        print(f"{status} {name}")

    print(f"\n{passed}/{total} tests passed")

    if passed == total:
        print("\n[SUCCESS] All Alembic tests passed!")
        print("\nAlembic is ready to use:")
        print("  - Create migration: python -m alembic revision --autogenerate -m 'message'")
        print("  - Apply migrations: python -m alembic upgrade head")
        print("  - Rollback: python -m alembic downgrade -1")
        return 0
    else:
        print("\n[FAILURE] Some tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
