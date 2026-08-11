# CPKC BOBJ to Power BI Migration Automation Framework
## Enterprise Architecture & Implementation Strategy

---

## 1. EXECUTIVE SUMMARY

### Framework Vision
Build a **metadata-driven, scalable automation framework** to validate BOBJ to Power BI migration with **90%+ automation coverage for regulatory reports** and **85%+ overall coverage**, ensuring audit-ready evidence generation and CI/CD readiness before Cycle 6.

### Key Capabilities
✅ **Multi-Layer Validation**: Source → Transformation → Dataset → Semantic → DAX → Reports  
✅ **Report Classification**: Regulatory, Financial, Operational, Self-Service  
✅ **Reusable Modules**: 8 core validation modules (Row Count, Column, Data Type, Aggregation, DAX, KPI, Filter, Reconciliation)  
✅ **Audit Evidence**: Automated logs, HTML dashboards, Excel evidence packs  
✅ **CI/CD Ready**: Git integration, pipeline wrappers, API-driven execution  
✅ **Coverage Dashboard**: Real-time tracking of automation progress and regulatory compliance  

---

## 2. FRAMEWORK ARCHITECTURE

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    CPKC Automation Framework                         │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │              Orchestration & Control Layer                   │   │
│  │  • Execution Engine                                          │   │
│  │  • Metadata Registry                                         │   │
│  │  • Coverage Tracker                                          │   │
│  │  • CI/CD Integration                                         │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                            │                                          │
│  ┌─────────────────────────┴─────────────────────────────────┐      │
│  │                                                             │      │
│  ▼                         ▼                         ▼        ▼      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────┐  ┌──────────┐   │
│  │  Validation  │  │   Evidence   │  │Dashboard │  │  CI/CD   │   │
│  │   Modules    │  │  Generation  │  │ & Report │  │ Wrapper  │   │
│  │              │  │              │  │          │  │          │   │
│  │ • RowCount   │  │ • HTML       │  │ • Coverage│ │ • Git    │   │
│  │ • Column     │  │ • Excel      │  │ • Trends │  │ • Pipeline│   │
│  │ • DataType   │  │ • Logs       │  │ • Status │  │ • API    │   │
│  │ • Aggregation│  │ • Reconcile  │  │          │  │          │   │
│  │ • DAX        │  │              │  │          │  │          │   │
│  │ • KPI        │  │              │  │          │  │          │   │
│  │ • Filter     │  │              │  │          │  │          │   │
│  │ • Reconcile  │  │              │  │          │  │          │   │
│  └──────────────┘  └──────────────┘  └──────────┘  └──────────┘   │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Validation Layers                                  │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  Layer 1: Source System Validation                                   │
│  ├─ Row counts, data types, business rules                          │
│  └─ SQL queries against source (Oracle, SQL Server, etc.)           │
│                                                                       │
│  Layer 2: Transformation Layer Validation                            │
│  ├─ ETL/ELT logic verification                                      │
│  └─ Data quality checks post-transformation                          │
│                                                                       │
│  Layer 3: Dataset Layer Validation                                   │
│  ├─ Power BI dataset row/column validation                          │
│  └─ Relationship & model integrity                                   │
│                                                                       │
│  Layer 4: Semantic Layer Validation                                  │
│  ├─ Measure definitions                                              │
│  └─ Calculated columns                                               │
│                                                                       │
│  Layer 5: DAX Calculations Validation                                │
│  ├─ DAX expression verification                                      │
│  └─ Aggregation accuracy                                             │
│                                                                       │
│  Layer 6: Power BI Reports Validation                                │
│  ├─ Visual-level data validation                                     │
│  └─ Filter/slicer impact validation                                  │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.2 Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend Core** | Python 3.11+ | Validation engine, orchestration |
| **Frontend** | React 19 + TypeScript | Web UI, dashboards |
| **Database** | SQLite / PostgreSQL | Metadata registry, results storage |
| **Power BI Integration** | Power BI REST API | Dataset/report metadata extraction |
| **Source Connectivity** | SQLAlchemy, pyodbc | Multi-source database connectivity |
| **Evidence Generation** | Jinja2, pandas, openpyxl | HTML/Excel report generation |
| **CI/CD** | GitHub Actions / Azure DevOps | Pipeline integration |
| **API Layer** | FastAPI | RESTful services |

---

## 3. FOLDER STRUCTURE

```
DataValidationUX/
│
├── backend/
│   ├── automation_framework/          # NEW: CPKC Framework Core
│   │   ├── __init__.py
│   │   ├── orchestrator.py           # Execution orchestrator
│   │   ├── metadata_registry.py      # Report/validation metadata
│   │   ├── coverage_tracker.py       # Coverage calculation
│   │   └── config/
│   │       ├── report_catalog.json   # Report classification
│   │       ├── validation_rules.json # Validation definitions
│   │       └── coverage_targets.json # Coverage goals
│   │
│   ├── validation_modules/            # NEW: Reusable validation modules
│   │   ├── __init__.py
│   │   ├── base_validator.py        # Abstract base class
│   │   ├── row_count_validator.py   # Layer 1: Row count checks
│   │   ├── column_validator.py      # Layer 2: Column validation
│   │   ├── datatype_validator.py    # Layer 3: Data type checks
│   │   ├── aggregation_validator.py # Layer 4: Aggregation validation
│   │   ├── dax_validator.py         # Layer 5: DAX validation
│   │   ├── kpi_validator.py         # Layer 6: KPI validation
│   │   ├── filter_validator.py      # Layer 7: Filter/slicer validation
│   │   └── reconciliation_validator.py # Layer 8: Full reconciliation
│   │
│   ├── connectors/                    # NEW: Multi-source connectors
│   │   ├── __init__.py
│   │   ├── source_connector.py      # Oracle/SQL Server connector
│   │   ├── powerbi_connector.py     # Power BI REST API connector
│   │   ├── dataset_connector.py     # Power BI dataset connector
│   │   └── report_connector.py      # Power BI report connector
│   │
│   ├── evidence_generation/           # NEW: Audit evidence
│   │   ├── __init__.py
│   │   ├── html_generator.py        # HTML dashboard generator
│   │   ├── excel_generator.py       # Excel evidence pack
│   │   ├── log_aggregator.py        # Execution log consolidation
│   │   └── templates/
│   │       ├── dashboard.html       # Dashboard template
│   │       └── evidence_pack.xlsx   # Evidence template
│   │
│   ├── cicd/                          # NEW: CI/CD integration
│   │   ├── __init__.py
│   │   ├── pipeline_wrapper.py      # Azure DevOps/GitHub wrapper
│   │   ├── git_integration.py       # Git commit/push automation
│   │   └── result_publisher.py      # Publish results to pipeline
│   │
│   ├── app/                           # EXISTING: API layer
│   │   ├── api/
│   │   │   ├── automation_routes.py  # NEW: Automation endpoints
│   │   │   └── coverage_routes.py    # NEW: Coverage endpoints
│   │   ├── models/
│   │   │   ├── automation_models.py  # NEW: Framework models
│   │   │   └── report_models.py      # NEW: Report metadata models
│   │   └── services/
│   │       ├── automation_service.py # NEW: Orchestration service
│   │       └── coverage_service.py   # NEW: Coverage tracking service
│   │
│   └── tests/                         # NEW: Unit/integration tests
│       ├── test_validators.py
│       ├── test_orchestrator.py
│       └── test_coverage.py
│
├── frontend/
│   └── src/
│       ├── pages/
│       │   ├── AutomationDashboard.tsx    # NEW: Coverage dashboard
│       │   ├── ReportCatalog.tsx          # NEW: Report management
│       │   ├── ValidationExecution.tsx    # NEW: Execute validations
│       │   └── EvidenceViewer.tsx         # NEW: View evidence
│       │
│       └── components/
│           ├── automation/
│           │   ├── CoverageChart.tsx      # NEW: Coverage visualization
│           │   ├── ReportClassification.tsx # NEW: Report categories
│           │   └── ValidationResults.tsx  # ENHANCED
│           └── evidence/
│               ├── ExecutionLog.tsx       # NEW: Log viewer
│               └── MismatchReport.tsx     # NEW: Mismatch viewer
│
├── metadata/                          # NEW: Metadata repository
│   ├── reports/
│   │   ├── regulatory/               # Regulatory reports metadata
│   │   ├── financial/                # Financial reports metadata
│   │   ├── operational/              # Operational reports metadata
│   │   └── self_service/             # Self-service reports metadata
│   │
│   └── validation_definitions/        # Validation rule definitions
│       ├── row_count_rules.json
│       ├── aggregation_rules.json
│       └── dax_rules.json
│
├── evidence/                          # NEW: Evidence storage
│   ├── execution_logs/
│   ├── mismatch_reports/
│   ├── reconciliation_reports/
│   ├── html_dashboards/
│   └── excel_packs/
│
├── pipelines/                         # NEW: CI/CD pipelines
│   ├── azure-pipelines.yml           # Azure DevOps pipeline
│   ├── github-actions.yml            # GitHub Actions workflow
│   └── scripts/
│       ├── run_validation.sh         # Validation execution script
│       └── publish_results.py        # Result publishing script
│
└── docs/                              # NEW: Framework documentation
    ├── ARCHITECTURE.md               # This document
    ├── USER_GUIDE.md                 # User documentation
    ├── DEVELOPER_GUIDE.md            # Developer documentation
    ├── METADATA_GUIDE.md             # Metadata configuration guide
    └── IMPLEMENTATION_ROADMAP.md     # Phase-wise implementation plan
```

---

## 4. REPORT CLASSIFICATION SYSTEM

### 4.1 Classification Schema

```json
{
  "report_id": "RPT-REG-001",
  "report_name": "Monthly Regulatory Report",
  "classification": "REGULATORY",
  "priority": "P0",
  "automation_target": ">=90%",
  "owner": "Compliance Team",
  "validation_layers": [
    "source",
    "transformation",
    "dataset",
    "semantic",
    "dax",
    "report"
  ],
  "validation_modules": [
    "row_count",
    "column",
    "datatype",
    "aggregation",
    "dax",
    "kpi",
    "filter",
    "reconciliation"
  ]
}
```

### 4.2 Classification Categories

| Category | Coverage Target | Priority | Example Reports |
|----------|----------------|----------|-----------------|
| **Regulatory** | ≥90% | P0 | SEC filings, SOX reports, Compliance dashboards |
| **Financial** | ≥85% | P1 | P&L statements, Balance sheets, Cash flow reports |
| **Operational** | ≥80% | P2 | KPI dashboards, Performance metrics |
| **Self-Service** | ≥70% | P3 | Ad-hoc reports, Exploratory analytics |

---

## 5. VALIDATION MODULES SPECIFICATION

### 5.1 Module Architecture

Each validation module follows a standard interface:

```python
class BaseValidator(ABC):
    def __init__(self, config: dict):
        self.config = config
        self.results = []
    
    @abstractmethod
    async def validate(self, context: ValidationContext) -> ValidationResult:
        """Execute validation logic"""
        pass
    
    def generate_evidence(self) -> dict:
        """Generate audit evidence"""
        pass
    
    def get_metrics(self) -> dict:
        """Return validation metrics"""
        pass
```

### 5.2 Module Descriptions

#### Module 1: Row Count Validator
**Purpose**: Validate row counts across source → target  
**Layers**: Source System, Dataset Layer  
**Evidence**: Row count comparison, mismatch details  

#### Module 2: Column Validator
**Purpose**: Validate column presence, order, naming  
**Layers**: Source System, Dataset Layer, Semantic Layer  
**Evidence**: Column mapping, missing/extra columns  

#### Module 3: Data Type Validator
**Purpose**: Validate data types consistency  
**Layers**: Source System, Transformation Layer, Dataset Layer  
**Evidence**: Data type mismatches, conversion issues  

#### Module 4: Aggregation Validator
**Purpose**: Validate aggregated values (SUM, AVG, COUNT)  
**Layers**: Transformation Layer, DAX Calculations  
**Evidence**: Aggregation comparison, variance analysis  

#### Module 5: DAX Validator
**Purpose**: Validate DAX measure accuracy  
**Layers**: Semantic Layer, DAX Calculations  
**Evidence**: DAX expression validation, calculation results  

#### Module 6: KPI Validator
**Purpose**: Validate KPI values and targets  
**Layers**: Report Layer  
**Evidence**: KPI comparison, target variance  

#### Module 7: Filter Validator
**Purpose**: Validate filter/slicer impact  
**Layers**: Report Layer  
**Evidence**: Filter combinations, result consistency  

#### Module 8: Reconciliation Validator
**Purpose**: End-to-end reconciliation  
**Layers**: All Layers  
**Evidence**: Complete reconciliation report, sign-off ready  

---

## 6. AUTOMATION COVERAGE TRACKING

### 6.1 Coverage Metrics

```
Coverage % = (Automated Reports / Total Reports) × 100

Regulatory Coverage % = (Automated Regulatory Reports / Total Regulatory Reports) × 100

Layer Coverage % = (Automated Layers / Total Layers per Report) × 100

Module Coverage % = (Modules Passed / Total Modules) × 100
```

### 6.2 Coverage Dashboard Components

1. **Overall Coverage**
   - Total Reports: 150
   - Automated: 128
   - Coverage: 85.3%
   - Target: 85% ✅

2. **Regulatory Coverage**
   - Total: 45
   - Automated: 42
   - Coverage: 93.3%
   - Target: 90% ✅

3. **Layer Coverage**
   - Source: 95%
   - Transformation: 90%
   - Dataset: 92%
   - Semantic: 88%
   - DAX: 85%
   - Report: 83%

4. **Execution Trends**
   - Last 7 Days: 147 executions
   - Success Rate: 94.6%
   - Avg Duration: 12.3 minutes

---

## 7. EVIDENCE GENERATION

### 7.1 Evidence Types

| Evidence Type | Format | Audience | Purpose |
|---------------|--------|----------|---------|
| **Execution Logs** | JSON/Text | Developers | Debugging, troubleshooting |
| **Mismatch Reports** | Excel | QA/Business | Data discrepancy analysis |
| **Reconciliation Reports** | Excel | Auditors | Audit sign-off |
| **HTML Dashboard** | HTML | Management | Executive summary |
| **Excel Evidence Pack** | Excel | All | Comprehensive evidence bundle |

### 7.2 Evidence Structure

```
Evidence Pack:
├── Executive_Summary.xlsx
│   ├── Overview (Pass/Fail, Coverage %)
│   ├── Report_Status (Report-level results)
│   └── Layer_Summary (Layer-level results)
│
├── Detailed_Results.xlsx
│   ├── Row_Count_Results
│   ├── Column_Validation_Results
│   ├── Aggregation_Results
│   └── DAX_Validation_Results
│
├── Mismatches.xlsx
│   ├── Data_Mismatches (Row-level differences)
│   ├── Schema_Mismatches (Column differences)
│   └── Calculation_Mismatches (DAX/KPI differences)
│
└── Execution_Logs.json
    ├── Start_Time
    ├── End_Time
    ├── Duration
    ├── Modules_Executed
    └── Errors/Warnings
```

---

## 8. CI/CD INTEGRATION

### 8.1 Pipeline Workflow

```
┌─────────────────────────────────────────────────────────────┐
│                    CI/CD Pipeline                            │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Trigger (Push/PR/Schedule)                                  │
│           │                                                   │
│           ▼                                                   │
│  ┌──────────────────────┐                                   │
│  │ Checkout Code        │                                   │
│  └──────────────────────┘                                   │
│           │                                                   │
│           ▼                                                   │
│  ┌──────────────────────┐                                   │
│  │ Setup Environment    │                                   │
│  │ • Python 3.11        │                                   │
│  │ • Install Deps       │                                   │
│  └──────────────────────┘                                   │
│           │                                                   │
│           ▼                                                   │
│  ┌──────────────────────┐                                   │
│  │ Load Metadata        │                                   │
│  │ • Report Catalog     │                                   │
│  │ • Validation Rules   │                                   │
│  └──────────────────────┘                                   │
│           │                                                   │
│           ▼                                                   │
│  ┌──────────────────────┐                                   │
│  │ Execute Validations  │                                   │
│  │ • Run Modules        │                                   │
│  │ • Collect Results    │                                   │
│  └──────────────────────┘                                   │
│           │                                                   │
│           ▼                                                   │
│  ┌──────────────────────┐                                   │
│  │ Generate Evidence    │                                   │
│  │ • HTML Dashboard     │                                   │
│  │ • Excel Pack         │                                   │
│  └──────────────────────┘                                   │
│           │                                                   │
│           ▼                                                   │
│  ┌──────────────────────┐                                   │
│  │ Publish Results      │                                   │
│  │ • Upload Artifacts   │                                   │
│  │ • Update Dashboard   │                                   │
│  │ • Send Notifications │                                   │
│  └──────────────────────┘                                   │
│           │                                                   │
│           ▼                                                   │
│  ┌──────────────────────┐                                   │
│  │ Calculate Coverage   │                                   │
│  │ • Update Metrics     │                                   │
│  │ • Check Targets      │                                   │
│  └──────────────────────┘                                   │
│           │                                                   │
│           ▼                                                   │
│      Success/Failure                                         │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### 8.2 Pipeline Configuration

**Azure DevOps Pipeline** (azure-pipelines.yml)
**GitHub Actions Workflow** (github-actions.yml)

---

## 9. IMPLEMENTATION ROADMAP

### Phase 1: Framework Enhancement (Weeks 1-4)
**Goal**: Build core automation framework

- [ ] Week 1-2: Core Infrastructure
  - [ ] Create folder structure
  - [ ] Implement orchestrator
  - [ ] Build metadata registry
  - [ ] Setup coverage tracker

- [ ] Week 3-4: Validation Modules
  - [ ] Implement 8 core validation modules
  - [ ] Build base validator class
  - [ ] Create unit tests
  - [ ] Integration testing

### Phase 2: Pilot Reports (Weeks 5-8)
**Goal**: Automate 10 pilot reports (5 regulatory + 5 financial)

- [ ] Week 5: Metadata Creation
  - [ ] Define report catalog
  - [ ] Configure validation rules
  - [ ] Setup source connections

- [ ] Week 6-7: Validation Implementation
  - [ ] Execute pilot validations
  - [ ] Generate evidence
  - [ ] Refine modules based on results

- [ ] Week 8: Evidence & Review
  - [ ] Generate HTML dashboards
  - [ ] Create Excel evidence packs
  - [ ] Stakeholder review & sign-off

### Phase 3: Cycle 6 Readiness (Weeks 9-12)
**Goal**: Achieve 90%+ regulatory coverage, 85%+ overall coverage

- [ ] Week 9-10: Scale to All Regulatory Reports
  - [ ] Automate remaining 35 regulatory reports
  - [ ] Achieve 90%+ regulatory coverage
  - [ ] Generate regulatory evidence packs

- [ ] Week 11-12: Coverage Expansion
  - [ ] Automate 80+ financial/operational reports
  - [ ] Achieve 85%+ overall coverage
  - [ ] CI/CD pipeline integration
  - [ ] Cycle 6 readiness validation

### Phase 4: Full Regression Automation (Weeks 13-16)
**Goal**: Production-ready automated regression suite

- [ ] Week 13: CI/CD Integration
  - [ ] Setup Azure DevOps pipelines
  - [ ] Configure GitHub Actions
  - [ ] Automated execution scheduling

- [ ] Week 14-15: Documentation & Training
  - [ ] Complete user guides
  - [ ] Developer documentation
  - [ ] Team training sessions

- [ ] Week 16: Production Rollout
  - [ ] Go-live automation framework
  - [ ] Monitor execution trends
  - [ ] Continuous improvement cycle

---

## 10. SUCCESS CRITERIA

### Technical Success Criteria
✅ **Coverage Targets**
- Regulatory Reports ≥90% automated
- Overall Reports ≥85% automated
- All 8 validation modules operational

✅ **Quality Metrics**
- Validation accuracy >99%
- False positive rate <1%
- Execution success rate >95%

✅ **Performance Metrics**
- Average validation time <15 minutes per report
- Evidence generation time <5 minutes
- CI/CD pipeline execution <30 minutes

### Business Success Criteria
✅ **Audit Readiness**
- 100% audit-ready evidence for regulatory reports
- Sign-off from compliance team
- External auditor approval

✅ **Stakeholder Satisfaction**
- QA team efficiency gain >60%
- Business user confidence score >90%
- Zero critical defects in production

---

## 11. RISK MITIGATION

| Risk | Impact | Mitigation Strategy |
|------|--------|---------------------|
| **Power BI API Limitations** | High | Use hybrid approach (API + file exports) |
| **Source System Connectivity** | High | Implement connection pooling & retries |
| **DAX Complexity** | Medium | Build DAX parser library, manual validation fallback |
| **Coverage Target Miss** | High | Weekly progress tracking, early escalation |
| **Resource Constraints** | Medium | Prioritize regulatory reports, parallel execution |
| **Metadata Maintenance** | Medium | Self-service metadata UI, validation on commit |

---

## 12. NEXT STEPS

1. **Immediate Actions (This Week)**
   - [ ] Review and approve architecture
   - [ ] Identify pilot reports (5 regulatory + 5 financial)
   - [ ] Setup development environment
   - [ ] Create project backlog

2. **Short-Term (Next 2 Weeks)**
   - [ ] Implement core framework (orchestrator, metadata registry)
   - [ ] Build first 3 validation modules (row count, column, datatype)
   - [ ] Execute pilot validation on 1 regulatory report

3. **Medium-Term (Next Month)**
   - [ ] Complete all 8 validation modules
   - [ ] Automate 10 pilot reports
   - [ ] Generate first HTML evidence dashboard
   - [ ] Stakeholder demo & feedback

---

**Document Version**: 1.0  
**Last Updated**: 2026-08-03  
**Owner**: CPKC Migration Team  
**Status**: Ready for Implementation
