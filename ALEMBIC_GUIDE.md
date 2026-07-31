# Alembic Database Migrations - Guide

**Database migration management with Alembic for SQLAlchemy models**

---

## ✅ Setup Complete

Alembic has been initialized and configured for the project.

### **Files Created:**
- `backend/alembic/` - Migration directory
- `backend/alembic/versions/` - Migration scripts
- `backend/alembic.ini` - Alembic configuration
- `backend/alembic/env.py` - Migration environment (configured)
- `backend/alembic/versions/3fef2ab46502_initial_migration_existing_schema.py` - Initial migration

### **Configuration:**
- Database URL: Automatically loaded from `app.db.session.get_db_manager()`
- Target metadata: `app.db.models.Base.metadata`
- All models imported and tracked

---

## 📋 Common Commands

### **Check Current Version**
```bash
cd backend
python -m alembic current
```

Output:
```
3fef2ab46502 (head)
```

### **Create New Migration (Auto-generate)**
```bash
# After modifying models in app/db/models.py
python -m alembic revision --autogenerate -m "Add new field to Job table"
```

This will:
1. Compare models with database schema
2. Generate migration script in `alembic/versions/`
3. Show detected changes

### **Apply Migrations (Upgrade)**
```bash
# Upgrade to latest version
python -m alembic upgrade head

# Upgrade one version
python -m alembic upgrade +1

# Upgrade to specific version
python -m alembic upgrade 3fef2ab46502
```

### **Rollback Migrations (Downgrade)**
```bash
# Downgrade one version
python -m alembic downgrade -1

# Downgrade to specific version
python -m alembic downgrade 3fef2ab46502

# Downgrade all (back to empty database)
python -m alembic downgrade base
```

### **View Migration History**
```bash
python -m alembic history
```

Output shows all migrations with revision IDs.

### **View SQL Without Running**
```bash
# See SQL that would be executed
python -m alembic upgrade head --sql

# For offline mode (no database connection needed)
python -m alembic upgrade head --sql > migration.sql
```

---

## 🔄 Typical Workflow

### **1. Add New Field to Model**

Edit `backend/app/db/models.py`:

```python
class Job(Base):
    __tablename__ = 'jobs'
    
    job_id = Column(String(36), primary_key=True)
    type = Column(String(50), nullable=False)
    status = Column(String(20), nullable=False)
    
    # NEW FIELD
    priority = Column(String(20), default='normal')  # Add this
    
    ...
```

### **2. Generate Migration**

```bash
python -m alembic revision --autogenerate -m "Add priority field to jobs"
```

This creates: `alembic/versions/xxxx_add_priority_field_to_jobs.py`

### **3. Review Migration**

Open the generated file and verify the changes:

```python
def upgrade() -> None:
    op.add_column('jobs', sa.Column('priority', sa.String(length=20), nullable=True))

def downgrade() -> None:
    op.drop_column('jobs', 'priority')
```

### **4. Apply Migration**

```bash
python -m alembic upgrade head
```

Output:
```
INFO  [alembic.runtime.migration] Running upgrade 3fef2ab46502 -> xxxx, Add priority field to jobs
```

### **5. Verify in Database**

```bash
sqlite3 backend/validations.db "PRAGMA table_info(jobs);"
```

Should show new `priority` column.

---

## 📝 Manual Migrations

Sometimes you need to write custom migration logic:

```bash
# Create empty migration (no autogenerate)
python -m alembic revision -m "Custom data migration"
```

Edit the generated file:

```python
def upgrade() -> None:
    """Custom upgrade logic"""
    # Get connection
    conn = op.get_bind()
    
    # Update existing data
    conn.execute(
        sa.text("UPDATE jobs SET priority = 'high' WHERE status = 'failed'")
    )
    
    # Or use SQLAlchemy
    from app.db.models import Job
    session = Session(bind=conn)
    for job in session.query(Job).filter_by(status='completed'):
        job.priority = 'normal'
    session.commit()

def downgrade() -> None:
    """Reverse the changes"""
    pass  # No way to reverse data changes
```

---

## 🎯 Example Migrations

### **Add New Table**

```python
# In models.py
class ValidationRule(Base):
    __tablename__ = 'validation_rules'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    rule_type = Column(String(50))
    config_json = Column(Text)
```

Generate migration:
```bash
python -m alembic revision --autogenerate -m "Add validation_rules table"
```

### **Add Foreign Key**

```python
# In Job model
validation_rule_id = Column(Integer, ForeignKey('validation_rules.id'))
validation_rule = relationship("ValidationRule")
```

Generate migration:
```bash
python -m alembic revision --autogenerate -m "Add validation rule relationship"
```

### **Rename Column**

```python
def upgrade() -> None:
    op.alter_column('jobs', 'output_name', new_column_name='report_name')

def downgrade() -> None:
    op.alter_column('jobs', 'report_name', new_column_name='output_name')
```

### **Add Index**

```python
def upgrade() -> None:
    op.create_index('idx_jobs_priority', 'jobs', ['priority'])

def downgrade() -> None:
    op.drop_index('idx_jobs_priority', table_name='jobs')
```

### **Change Column Type**

```python
def upgrade() -> None:
    # SQLite requires special handling
    op.alter_column('jobs', 'progress',
        type_=sa.Float(),
        existing_type=sa.Integer()
    )

def downgrade() -> None:
    op.alter_column('jobs', 'progress',
        type_=sa.Integer(),
        existing_type=sa.Float()
    )
```

---

## 🔍 Migration Best Practices

### **1. Always Review Auto-generated Migrations**

Alembic's autogenerate is smart but not perfect:
- Check for unintended changes
- Verify column renames (detected as drop + add)
- Ensure data safety

### **2. Test Migrations**

```bash
# Test upgrade
python -m alembic upgrade head

# Test downgrade
python -m alembic downgrade -1

# Test upgrade again
python -m alembic upgrade head
```

### **3. Backup Before Production**

```bash
# Backup database
copy backend\validations.db backend\validations.db.backup

# Apply migration
python -m alembic upgrade head

# If problems, restore
copy backend\validations.db.backup backend\validations.db
```

### **4. Use Descriptive Messages**

```bash
# GOOD
python -m alembic revision -m "Add user_id foreign key to jobs"

# BAD
python -m alembic revision -m "Update database"
```

### **5. One Logical Change Per Migration**

Don't mix unrelated changes:
- ✅ One migration: Add priority field
- ✅ Another migration: Add validation_rules table
- ❌ One migration: Add priority + validation_rules + rename columns

---

## ⚠️ SQLite Limitations

SQLite has limited ALTER TABLE support:
- ❌ Cannot rename columns directly
- ❌ Cannot modify column types directly
- ❌ Cannot drop columns directly

**Workaround:** Use batch operations:

```python
def upgrade() -> None:
    with op.batch_alter_table('jobs') as batch_op:
        batch_op.alter_column('status',
            type_=sa.String(length=50),
            existing_type=sa.String(length=20)
        )
```

Or manually:

```python
def upgrade() -> None:
    # Create new table
    op.create_table('jobs_new',
        sa.Column('job_id', sa.String(36), primary_key=True),
        sa.Column('status', sa.String(50), nullable=False),  # New type
        ...
    )
    
    # Copy data
    op.execute("INSERT INTO jobs_new SELECT * FROM jobs")
    
    # Drop old table
    op.drop_table('jobs')
    
    # Rename new table
    op.rename_table('jobs_new', 'jobs')
```

---

## 🛠️ Troubleshooting

### **Migration Out of Sync**

If Alembic version doesn't match database:

```bash
# Check current version
python -m alembic current

# Check history
python -m alembic history

# Stamp database to specific version (no SQL executed)
python -m alembic stamp <revision_id>

# Or stamp to latest
python -m alembic stamp head
```

### **Conflict Between Models and Database**

If you changed models without creating migration:

```bash
# Generate migration for all differences
python -m alembic revision --autogenerate -m "Sync models with database"

# Review and apply
python -m alembic upgrade head
```

### **Reset Alembic History**

To start fresh (destructive):

```bash
# Delete all migration files
rm -rf backend/alembic/versions/*.py

# Delete alembic_version table
sqlite3 backend/validations.db "DROP TABLE IF EXISTS alembic_version;"

# Generate new initial migration
python -m alembic revision --autogenerate -m "Initial schema"

# Stamp as current
python -m alembic stamp head
```

### **Can't Import Models**

If Alembic can't find models:

Check `alembic/env.py`:
```python
# Make sure this is present
sys.path.insert(0, str(Path(__file__).parent.parent))

# And models are imported
from app.db.models import Job, JobMetadata, JobResults, JobBatchResults
target_metadata = Base.metadata
```

---

## 📊 Current State

### **Database:** `backend/validations.db`
- Version: `3fef2ab46502` (stamped)
- Tables: jobs, job_metadata, job_results, job_batch_results
- Alembic version table: `alembic_version`

### **Migrations:**
- `alembic/versions/3fef2ab46502_initial_migration_existing_schema.py`
  - Captures current schema
  - Stamped (not applied, database already has schema)

### **Verify:**

```bash
# Check Alembic version
python -m alembic current

# Check database tables
sqlite3 backend/validations.db ".tables"

# Check alembic_version table
sqlite3 backend/validations.db "SELECT * FROM alembic_version;"
```

Output:
```
3fef2ab46502
```

---

## 🚀 Team Workflow

### **Developer A: Makes Schema Change**

```bash
# 1. Modify models
vim app/db/models.py

# 2. Generate migration
python -m alembic revision --autogenerate -m "Add description field"

# 3. Review migration
cat alembic/versions/xxxx_add_description_field.py

# 4. Apply locally
python -m alembic upgrade head

# 5. Commit migration file
git add alembic/versions/xxxx_add_description_field.py
git commit -m "Add description field migration"
git push
```

### **Developer B: Pulls Changes**

```bash
# 1. Pull latest code
git pull

# 2. Apply migrations
python -m alembic upgrade head

# 3. Continue working with updated schema
```

### **Production Deployment**

```bash
# 1. Backup database
copy validations.db validations.db.backup.$(date +%Y%m%d)

# 2. Pull latest code
git pull

# 3. Apply migrations
python -m alembic upgrade head

# 4. Restart application
# (handled by deployment script)
```

---

## 📚 Additional Resources

### **Alembic Documentation**
- Official docs: https://alembic.sqlalchemy.org/
- Autogenerate: https://alembic.sqlalchemy.org/en/latest/autogenerate.html
- Cookbook: https://alembic.sqlalchemy.org/en/latest/cookbook.html

### **Common Operations**
- https://alembic.sqlalchemy.org/en/latest/ops.html

### **SQLite Batch Operations**
- https://alembic.sqlalchemy.org/en/latest/batch.html

---

## ✅ Summary

**Alembic is now configured for your project! 🎯**

**What you can do:**
- ✅ Track schema changes with version control
- ✅ Auto-generate migrations from model changes
- ✅ Apply/rollback migrations safely
- ✅ View migration history
- ✅ Team-friendly database evolution

**Next time you change models:**
1. Edit `app/db/models.py`
2. Run `python -m alembic revision --autogenerate -m "Description"`
3. Review generated migration
4. Run `python -m alembic upgrade head`
5. Commit migration file to git

**Your database schema is now version-controlled! 🗄️✨**
