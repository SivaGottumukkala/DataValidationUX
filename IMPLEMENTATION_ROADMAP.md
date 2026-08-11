# CPKC Automation Framework - Implementation Roadmap
## Detailed Task Breakdown & Timeline

---

## PHASE 1: Framework Enhancement (Weeks 1-4)

### Week 1: Core Infrastructure Setup

#### Task 1.1: Folder Structure Creation
**Duration**: 1 day  
**Owner**: DevOps/Tech Lead  
**Deliverables**:
```bash
# Create directory structure
mkdir -p backend/automation_framework/{config,orchestrator,metadata}
mkdir -p backend/validation_modules
mkdir -p backend/connectors
mkdir -p backend/evidence_generation/templates
mkdir -p backend/cicd/scripts
mkdir -p metadata/{reports/{regulatory,financial,operational,self_service},validation_definitions}
mkdir -p evidence/{execution_logs,mismatch_reports,reconciliation_reports,html_dashboards,excel_packs}
mkdir -p pipelines/scripts
mkdir -p docs
```

**Acceptance Criteria**:
- [ ] All folders created and committed to Git
- [ ] README.md in each major folder
- [ ] .gitignore updated for evidence/ folder

---

#### Task 1.2: Metadata Registry Implementation
**Duration**: 2 days  
**Owner**: Backend Developer  
**Files to Create**:
- `backend/automation_framework/metadata_registry.py`
- `backend/automation_framework/config/report_catalog.json`
- `backend/automation_framework/config/validation_rules.json`
- `backend/automation_framework/config/coverage_targets.json`

**Code Skeleton**:
```python
# metadata_registry.py
class MetadataRegistry:
    def __init__(self, config_path: str):
        self.report_catalog = self.load_report_catalog()
        self.validation_rules = self.load_validation_rules()
        self.coverage_targets = self.load_coverage_targets()
    
    def get_report_metadata(self, report_id: str) -> dict:
        """Retrieve report metadata by ID"""
        pass
    
    def get_validation_rules(self, report_id: str, layer: str) -> list:
        """Get validation rules for specific report and layer"""
        pass
    
    def get_reports_by_classification(self, classification: str) -> list:
        """Filter reports by classification (REGULATORY, FINANCIAL, etc)"""
        pass
    
    def calculate_coverage(self) -> dict:
        """Calculate automation coverage metrics"""
        pass
```

**Acceptance Criteria**:
- [ ] JSON schema validation for metadata files
- [ ] CRUD operations for report catalog
- [ ] Unit tests with >80% coverage
- [ ] API endpoints for metadata access

---

#### Task 1.3: Orchestrator Engine
**Duration**: 3 days  
**Owner**: Senior Backend Developer  
**Files to Create**:
- `backend/automation_framework/orchestrator.py`
- `backend/automation_framework/execution_context.py`

**Code Skeleton**:
```python
# orchestrator.py
class AutomationOrchestrator:
    def __init__(self, metadata_registry: MetadataRegistry):
        self.registry = metadata_registry
        self.validators = self.load_validators()
        self.evidence_generators = self.load_evidence_generators()
    
    async def execute_validation(
        self, 
        report_id: str, 
        layers: list = None,
        modules: list = None
    ) -> ExecutionResult:
        """
        Execute validation for a report
        
        Args:
            report_id: Report identifier from catalog
            layers: List of layers to validate (default: all)
            modules: List of modules to execute (default: all)
        
        Returns:
            ExecutionResult with pass/fail status and evidence
        """
        # 1. Load report metadata
        # 2. Create execution context
        # 3. Execute validation modules
        # 4. Collect results
        # 5. Generate evidence
        # 6. Update coverage tracker
        pass
    
    async def execute_batch_validation(
        self, 
        report_ids: list
    ) -> BatchExecutionResult:
        """Execute validation for multiple reports"""
        pass
    
    async def execute_regression_suite(
        self,
        classification: str = None
    ) -> RegressionResult:
        """Execute full regression suite"""
        pass
```

**Acceptance Criteria**:
- [ ] Execute single report validation
- [ ] Execute batch validations (parallel execution)
- [ ] Execute full regression suite
- [ ] Execution logging and error handling
- [ ] Result persistence to database

---

#### Task 1.4: Coverage Tracker
**Duration**: 2 days  
**Owner**: Backend Developer  
**Files to Create**:
- `backend/automation_framework/coverage_tracker.py`
- `backend/app/services/coverage_service.py`
- `backend/app/api/coverage_routes.py`

**Code Skeleton**:
```python
# coverage_tracker.py
class CoverageTracker:
    def __init__(self, db_session):
        self.db = db_session
    
    def calculate_overall_coverage(self) -> float:
        """Total reports automated / Total reports"""
        pass
    
    def calculate_regulatory_coverage(self) -> float:
        """Regulatory reports automated / Total regulatory"""
        pass
    
    def calculate_layer_coverage(self, report_id: str) -> dict:
        """Per-layer coverage for a report"""
        pass
    
    def get_coverage_trends(self, days: int = 30) -> list:
        """Historical coverage trends"""
        pass
    
    def check_coverage_targets(self) -> dict:
        """Compare current vs target coverage"""
        pass
```

**Acceptance Criteria**:
- [ ] Calculate all coverage metrics
- [ ] Store coverage history
- [ ] API endpoints for coverage data
- [ ] Real-time coverage dashboard integration

---

### Week 2: Validation Modules - Part 1

#### Task 2.1: Base Validator Class
**Duration**: 1 day  
**Owner**: Backend Developer  
**Files to Create**:
- `backend/validation_modules/base_validator.py`
- `backend/validation_modules/__init__.py`

**Code**:
```python
from abc import ABC, abstractmethod
from typing import Dict, Any, List
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ValidationContext:
    """Context passed to all validators"""
    report_id: str
    report_name: str
    classification: str
    layer: str
    source_connection: Any
    target_connection: Any
    metadata: dict
    execution_id: str
    timestamp: datetime

@dataclass
class ValidationResult:
    """Standard validation result"""
    module_name: str
    layer: str
    status: str  # PASS, FAIL, WARNING
    total_checks: int
    passed_checks: int
    failed_checks: int
    warnings: int
    execution_time: float
    evidence: dict
    errors: List[str]
    metrics: dict

class BaseValidator(ABC):
    def __init__(self, config: dict):
        self.config = config
        self.name = self.__class__.__name__
        self.results = []
    
    @abstractmethod
    async def validate(self, context: ValidationContext) -> ValidationResult:
        """Execute validation logic - MUST be implemented by subclasses"""
        pass
    
    def generate_evidence(self, result: ValidationResult) -> dict:
        """Generate audit evidence from validation result"""
        return {
            "module": self.name,
            "layer": result.layer,
            "status": result.status,
            "checks": {
                "total": result.total_checks,
                "passed": result.passed_checks,
                "failed": result.failed_checks
            },
            "evidence": result.evidence,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_metrics(self, result: ValidationResult) -> dict:
        """Extract metrics for dashboard"""
        return {
            "module": self.name,
            "success_rate": result.passed_checks / result.total_checks if result.total_checks > 0 else 0,
            "execution_time": result.execution_time,
            "status": result.status
        }
    
    def log_error(self, error: str):
        """Log validation error"""
        self.results.append({"type": "ERROR", "message": error})
    
    def log_warning(self, warning: str):
        """Log validation warning"""
        self.results.append({"type": "WARNING", "message": warning})
```

---

#### Task 2.2: Row Count Validator
**Duration**: 1 day  
**Owner**: Backend Developer  
**Files to Create**:
- `backend/validation_modules/row_count_validator.py`

**Code**:
```python
from .base_validator import BaseValidator, ValidationContext, ValidationResult
import time

class RowCountValidator(BaseValidator):
    """
    Validates row counts between source and target
    
    Checks:
    - Source table row count
    - Target dataset/table row count
    - Match percentage
    - Row count variance threshold
    """
    
    async def validate(self, context: ValidationContext) -> ValidationResult:
        start_time = time.time()
        errors = []
        evidence = {}
        
        try:
            # Get source row count
            source_count = await self._get_source_row_count(context)
            evidence["source_row_count"] = source_count
            
            # Get target row count
            target_count = await self._get_target_row_count(context)
            evidence["target_row_count"] = target_count
            
            # Calculate variance
            variance = abs(source_count - target_count)
            variance_pct = (variance / source_count * 100) if source_count > 0 else 0
            evidence["variance"] = variance
            evidence["variance_percentage"] = variance_pct
            
            # Check threshold
            threshold = self.config.get("variance_threshold_percent", 1.0)
            passed = variance_pct <= threshold
            
            status = "PASS" if passed else "FAIL"
            
            return ValidationResult(
                module_name=self.name,
                layer=context.layer,
                status=status,
                total_checks=1,
                passed_checks=1 if passed else 0,
                failed_checks=0 if passed else 1,
                warnings=0,
                execution_time=time.time() - start_time,
                evidence=evidence,
                errors=errors,
                metrics={"variance_percentage": variance_pct}
            )
        
        except Exception as e:
            errors.append(str(e))
            return ValidationResult(
                module_name=self.name,
                layer=context.layer,
                status="ERROR",
                total_checks=1,
                passed_checks=0,
                failed_checks=1,
                warnings=0,
                execution_time=time.time() - start_time,
                evidence=evidence,
                errors=errors,
                metrics={}
            )
    
    async def _get_source_row_count(self, context: ValidationContext) -> int:
        """Query source system for row count"""
        query = context.metadata.get("source_query", "SELECT COUNT(*) FROM {table}")
        # Execute query using context.source_connection
        # Return count
        pass
    
    async def _get_target_row_count(self, context: ValidationContext) -> int:
        """Query target (Power BI) for row count"""
        # Use Power BI REST API or dataset query
        # Return count
        pass
```

---

#### Task 2.3: Column Validator
**Duration**: 1 day  
**Owner**: Backend Developer  
**Files to Create**:
- `backend/validation_modules/column_validator.py`

**Code**:
```python
from .base_validator import BaseValidator, ValidationContext, ValidationResult
import time

class ColumnValidator(BaseValidator):
    """
    Validates column presence, naming, and ordering
    
    Checks:
    - Missing columns in target
    - Extra columns in target
    - Column name mismatches
    - Column order (if configured)
    """
    
    async def validate(self, context: ValidationContext) -> ValidationResult:
        start_time = time.time()
        errors = []
        evidence = {}
        
        try:
            # Get source columns
            source_columns = await self._get_source_columns(context)
            evidence["source_columns"] = source_columns
            
            # Get target columns
            target_columns = await self._get_target_columns(context)
            evidence["target_columns"] = target_columns
            
            # Find missing columns
            missing_columns = set(source_columns) - set(target_columns)
            evidence["missing_columns"] = list(missing_columns)
            
            # Find extra columns
            extra_columns = set(target_columns) - set(source_columns)
            evidence["extra_columns"] = list(extra_columns)
            
            # Calculate checks
            total_checks = len(source_columns)
            passed_checks = total_checks - len(missing_columns)
            failed_checks = len(missing_columns)
            warnings = len(extra_columns)
            
            status = "PASS" if failed_checks == 0 else "FAIL"
            if warnings > 0 and failed_checks == 0:
                status = "WARNING"
            
            return ValidationResult(
                module_name=self.name,
                layer=context.layer,
                status=status,
                total_checks=total_checks,
                passed_checks=passed_checks,
                failed_checks=failed_checks,
                warnings=warnings,
                execution_time=time.time() - start_time,
                evidence=evidence,
                errors=errors,
                metrics={
                    "missing_count": len(missing_columns),
                    "extra_count": len(extra_columns)
                }
            )
        
        except Exception as e:
            errors.append(str(e))
            return ValidationResult(
                module_name=self.name,
                layer=context.layer,
                status="ERROR",
                total_checks=0,
                passed_checks=0,
                failed_checks=0,
                warnings=0,
                execution_time=time.time() - start_time,
                evidence=evidence,
                errors=errors,
                metrics={}
            )
    
    async def _get_source_columns(self, context: ValidationContext) -> list:
        """Get column list from source system"""
        pass
    
    async def _get_target_columns(self, context: ValidationContext) -> list:
        """Get column list from target (Power BI dataset)"""
        pass
```

---

### Week 3: Validation Modules - Part 2

*Tasks continue for remaining 6 validation modules following same pattern...*

---

### Week 4: Evidence Generation & Testing

#### Task 4.1: HTML Dashboard Generator
**Duration**: 2 days  
**Files to Create**:
- `backend/evidence_generation/html_generator.py`
- `backend/evidence_generation/templates/dashboard.html`

**Template Structure**:
```html
<!DOCTYPE html>
<html>
<head>
    <title>CPKC Validation Dashboard - {{ report_name }}</title>
    <style>
        /* Modern, audit-ready styling */
    </style>
</head>
<body>
    <header>
        <h1>CPKC BOBJ → Power BI Migration</h1>
        <h2>Validation Evidence Dashboard</h2>
    </header>
    
    <section class="executive-summary">
        <h3>Executive Summary</h3>
        <div class="metrics">
            <div class="metric">
                <span class="label">Overall Status</span>
                <span class="value {{ status_class }}">{{ overall_status }}</span>
            </div>
            <div class="metric">
                <span class="label">Total Checks</span>
                <span class="value">{{ total_checks }}</span>
            </div>
            <div class="metric">
                <span class="label">Passed</span>
                <span class="value pass">{{ passed_checks }}</span>
            </div>
            <div class="metric">
                <span class="label">Failed</span>
                <span class="value fail">{{ failed_checks }}</span>
            </div>
        </div>
    </section>
    
    <section class="layer-results">
        <h3>Layer-by-Layer Results</h3>
        {% for layer in layers %}
        <div class="layer">
            <h4>{{ layer.name }}</h4>
            <div class="modules">
                {% for module in layer.modules %}
                <div class="module {{ module.status }}">
                    <span class="module-name">{{ module.name }}</span>
                    <span class="module-status">{{ module.status }}</span>
                </div>
                {% endfor %}
            </div>
        </div>
        {% endfor %}
    </section>
    
    <section class="evidence-details">
        <!-- Detailed evidence tables -->
    </section>
</body>
</html>
```

---

## PHASE 2: Pilot Reports (Weeks 5-8)

### Week 5: Pilot Report Selection & Metadata

#### Task 5.1: Select Pilot Reports
**Duration**: 1 day  
**Owner**: Business Analyst + Tech Lead  

**Selection Criteria**:
1. **Regulatory Reports** (5 reports):
   - Mix of simple and complex
   - Different source systems
   - Various aggregation levels
   - Critical compliance reports

2. **Financial Reports** (5 reports):
   - P&L statements
   - Balance sheets
   - Cash flow reports
   - Management reports

**Deliverables**:
- [ ] List of 10 pilot reports with justification
- [ ] Stakeholder sign-off
- [ ] Priority order for automation

---

#### Task 5.2: Create Pilot Report Metadata
**Duration**: 2 days  
**Owner**: Business Analyst  

**For Each Pilot Report, Document**:
```json
{
  "report_id": "RPT-REG-001",
  "report_name": "Monthly SOX Compliance Report",
  "classification": "REGULATORY",
  "priority": "P0",
  "owner": "Compliance Team",
  "source_system": {
    "type": "Oracle",
    "schema": "COMPLIANCE",
    "tables": ["SOX_CONTROLS", "AUDIT_TRAIL"],
    "connection_string": "..."
  },
  "target_system": {
    "workspace": "Compliance",
    "dataset": "SOX_Dataset",
    "report": "Monthly_SOX_Report"
  },
  "validation_layers": [
    {
      "layer": "source",
      "modules": ["row_count", "column", "datatype"],
      "rules": {
        "row_count_threshold": 1.0,
        "required_columns": ["Control_ID", "Status", "Date"]
      }
    },
    {
      "layer": "aggregation",
      "modules": ["aggregation"],
      "rules": {
        "aggregations": [
          {"column": "Risk_Score", "function": "SUM", "tolerance": 0.01},
          {"column": "Control_Count", "function": "COUNT", "tolerance": 0}
        ]
      }
    }
  ],
  "automation_target": "100%",
  "estimated_runtime": "5 minutes"
}
```

---

### Week 6-7: Pilot Validation Execution

*Detailed tasks for executing pilot validations...*

---

### Week 8: Pilot Review & Stakeholder Demo

*Demo preparation, feedback collection, refinement...*

---

## PHASE 3: Cycle 6 Readiness (Weeks 9-12)

*Scale to full regulatory coverage and overall 85% target...*

---

## PHASE 4: Production Rollout (Weeks 13-16)

*CI/CD integration, documentation, training, go-live...*

---

## TRACKING & REPORTING

### Weekly Status Report Template
```markdown
# CPKC Automation Framework - Week X Status

## Accomplishments
- [x] Task completed
- [x] Another task completed

## In Progress
- [ ] Ongoing task

## Blockers
- Issue description and mitigation plan

## Metrics
- Code Coverage: X%
- Tests Passing: Y/Z
- Reports Automated: N/Total
- Overall Coverage: X%
- Regulatory Coverage: Y%

## Next Week Focus
- Priority 1 task
- Priority 2 task
```

---

**Document Version**: 1.0  
**Last Updated**: 2026-08-03  
**Status**: Ready for Execution
