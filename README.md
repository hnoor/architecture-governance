## Backend API

The backend provides deterministic Architecture-as-Code governance validation for Structurizr DSL architectures. It parses submitted architecture definitions, evaluates the configured governance rules, and returns a standardized `GovernanceReport v1.0`.

The backend currently includes:

- Structurizr DSL parsing
- YAML-driven architecture governance rules
- deterministic governance evaluation
- `GovernanceReport v1.0`
- JSON-based architecture validation
- `.dsl` file upload validation
- optional single-rule validation
- FastAPI/OpenAPI documentation
- automated pytest coverage

### Governance CLI

The CLI and both API endpoints share the same parser, governance engine, and
`GovernanceReport v1.0` serialization. No API server is needed.

From the repository root in PowerShell:

```powershell
$env:PYTHONPATH = "backend"
python -m app.cli validate architecture/workspace0.dsl
python -m app.cli validate architecture/workspace5.dsl --rule-id ARCH-005 --output governance-report.json
```

On Linux/macOS:

```sh
PYTHONPATH=backend python -m app.cli validate architecture/workspace0.dsl --output governance-report.json
```

JSON goes to stdout unless `--output` is supplied. Reports identify the input by its filename, matching file uploads; generation timestamps reflect each run.
Exit codes are `0` for PASS, `1` for governance FAIL, and `2` for invalid input,
unknown rules, or execution errors. Errors go to stderr. Missing parent directories are created automatically when --output is supplied. GitHub Actions runs the CLI directly and uploads its report. GitHub Actions runs the CLI directly and uploads its report.

### Start the application

From the repository root:

```powershell
.\start.ps1
```

### Starting the API

From the project root, activate the Python virtual environment.

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Start the FastAPI application with:

```powershell
python -m uvicorn app.main:app --app-dir backend --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

The health endpoint can be used to confirm that the backend is running:

```text
GET http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

Interactive OpenAPI/Swagger documentation is available at:

```text
http://127.0.0.1:8000/docs
```

### API Endpoints

#### Validate Structurizr DSL from JSON

```text
POST /api/governance/validate
```

This endpoint accepts Structurizr DSL as a JSON string.

Example request:

```json
{
  "architecture_file": "workspace5.dsl",
  "dsl": "workspace \"Example Architecture\" \"Example\" {\n  model {\n    ...\n  }\n}"
}
```

By default, all enabled governance rules are evaluated.

A specific rule can be evaluated using the optional `rule_id` query parameter:

```text
POST /api/governance/validate?rule_id=ARCH-005
```

For example:

```text
http://127.0.0.1:8000/api/governance/validate?rule_id=ARCH-005
```

When `rule_id` is omitted, all enabled rules are evaluated.

#### Validate an Uploaded DSL File

```text
POST /api/governance/validate-file
```

This endpoint accepts a Structurizr `.dsl` file using `multipart/form-data`.

In Postman or Insomnia:

```text
Body → form-data

Key: file
Type: File
Value: workspace5.dsl
```

A specific governance rule can also be selected:

```text
POST /api/governance/validate-file?rule_id=ARCH-005
```

Only `.dsl` files are accepted.

### Governance Response

Successful validation returns HTTP `200`, regardless of whether the architecture passes or fails governance.

A governance failure is a valid validation result and is therefore represented in the response body rather than as an HTTP error.

Example:

```json
{
  "schema_version": "1.0",
  "architecture_file": "workspace5.dsl",
  "status": "FAIL",
  "compliant": false,
  "generated_at": "2026-09-14T09:14:59.912883+00:00",
  "summary": {
    "rules_evaluated": 10,
    "rules_passed": 9,
    "rules_failed": 1,
    "violation_count": 1
  },
  "rule_results": [
    {
      "rule_id": "ARCH-005",
      "status": "FAIL",
      "severity": "HIGH",
      "violation_count": 1,
      "violations": [
        {
          "rule_id": "ARCH-005",
          "name": "API to Database Dependency Prohibited",
          "severity": "HIGH",
          "source": {
            "id": "api",
            "name": "API",
            "tags": ["api", "api layer"]
          },
          "target": {
            "id": "database",
            "name": "Database",
            "tags": ["database", "persistence layer"]
          },
          "message": "API component 'API' must not directly depend on database 'Database'. Database access must occur through an application or service layer."
        }
      ]
    }
  ]
}
```

The response contains:

- `schema_version` — current governance-report contract version
- `architecture_file` — name of the submitted architecture
- `status` — overall `PASS` or `FAIL`
- `compliant` — boolean compliance result
- `generated_at` — UTC report generation timestamp
- `summary` — aggregate rule and violation counts
- `rule_results` — result for every evaluated governance rule
- `violations` — deterministic violation details including source, target, severity, rule name and message

### HTTP Status Codes

The main API responses are:

```text
200  Architecture successfully evaluated
400  Invalid DSL, invalid file, invalid rule ID, or parsing failure
422  Invalid or missing request fields
```

A governance `FAIL` still returns HTTP `200` because the validation operation completed successfully.

### Governance Rules

The MVP currently contains ten deterministic architecture governance rules:

```text
ARCH-001  Direct UI → Database Dependency
ARCH-002  Circular Dependency
ARCH-003  Maximum Outgoing Dependencies
ARCH-004  Layering Violation
ARCH-005  API → Database Dependency
ARCH-006  Orphan Component
ARCH-007  External Boundary Violation
ARCH-008  Maximum Dependency Depth
ARCH-009  Shared Database Dependency
ARCH-010  Forbidden Direct Service-to-Service Dependency
```

Rule metadata and configuration are stored as YAML files under:

```text
architecture/rules/
```

The YAML files define rule metadata such as:

- rule ID
- rule name
- severity
- rule type
- thresholds
- governed tags
- relationship configuration
- violation message templates

The Python rule implementations contain the deterministic evaluation algorithms.

### Running Tests

Run the complete backend test suite from the project root:

```powershell
python -m pytest -v
```

Run tests for a specific governance rule:

```powershell
python -m pytest backend/tests/test_arch_005.py -v
```

Run only API tests:

```powershell
python -m pytest backend/tests/test_governance_api.py -v
```

Run governance report serialization tests:

```powershell
python -m pytest backend/tests/test_governance_serialization.py -v
```

Run rule-registry tests:

```powershell
python -m pytest backend/tests/test_rule_registry.py -v
```

Run YAML rule-loader tests:

```powershell
python -m pytest backend/tests/test_rule_loader.py -v
```

The complete test suite should remain green before changes are merged or used by downstream frontend, CI/CD, or AI components.

### Backend Architecture

The validation flow is:

```text
API Request / DSL File
        ↓
StructurizrParser
        ↓
Architecture Model
        ↓
GovernanceEngine
        ↓
YAML Rule Registry
        ↓
ARCH-001 ... ARCH-010
        ↓
GovernanceReport v1.0
        ↓
Pydantic Response Model
        ↓
JSON API Response
```

The governance engine is deterministic and authoritative. Future AI components may explain violations or recommend remediation, but they must not modify deterministic fields such as rule status, severity, source, target, or compliance outcome.
