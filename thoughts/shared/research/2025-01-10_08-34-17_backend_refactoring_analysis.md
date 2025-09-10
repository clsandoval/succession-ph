---
date: "2025-01-10T08:34:17+0000"
researcher: "Claude"
git_commit: "not_git_repo"
branch: "not_git_repo"
repository: "succession"
topic: "Backend Refactoring: Making it Testable and Robust"
tags: [research, codebase, backend, flask, refactoring, testing, architecture]
status: complete
last_updated: "2025-01-10"
last_updated_by: "Claude"
---

# Research: Backend Refactoring - Making it Testable and Robust

**Date**: 2025-01-10T08:34:17+0000
**Researcher**: Claude
**Repository**: succession
**Topic**: Backend Refactoring Analysis

## Research Question
I want to refactor the backend, i want it to be testable and robust, where do I start

## Summary
The succession-backend is a Flask-based estate planning application that processes wills and calculates inheritance according to Philippine Civil Code. While functionally complete, it suffers from monolithic architecture, tight coupling, and limited test coverage. The refactoring should start with **extracting business logic into testable services**, **implementing comprehensive API testing**, and **establishing proper dependency injection**.

## Detailed Findings

### Current Architecture Issues

#### 1. Monolithic Structure
- **`main.py:1-465`** - Single 465-line file handling API routes, business logic orchestration, and configuration
- **`will_validator.py:1-1878`** - Massive 1,878-line module mixing validation logic, data access, and LLM integration
- **Mixed responsibilities**: HTTP handling, file processing, business rules, and error handling all intertwined

#### 2. Tight Coupling Between Components
- **Direct imports**: `main.py:153-159` directly instantiates `WillValidator` classes
- **No abstraction layers**: Business logic called directly from route handlers
- **Hard dependencies**: File system access, OpenAI API calls, and PDF processing tightly coupled

#### 3. Limited Test Coverage
- **Only 1 test file**: `tests/test_intestate_disqualifications.py` covers only business logic calculations
- **No API tests**: Zero Flask endpoint testing
- **No mocking**: External dependencies (OpenAI, PDF processing) not mocked
- **Missing fixtures**: No reusable test data or setup patterns

## Refactoring Roadmap

### Phase 1: Extract Business Logic (Start Here)

#### 1.1 Create Service Layer
**New files to create:**
- `services/will_validation_service.py`
- `services/intestate_calculation_service.py` 
- `services/payment_service.py`

**Extract from `main.py:102-223`:**
```python
# Current tightly coupled code
validator = WillValidator.from_estate_payload(validated_payload)
validation_report = validator.validate_estate_payload(
    payload=validated_payload, pdf_path=pdf_path
)

# Refactor to:
class WillValidationService:
    def __init__(self, llm_client, pdf_processor, civil_code_repo):
        self.llm_client = llm_client
        self.pdf_processor = pdf_processor
        self.civil_code_repo = civil_code_repo
    
    def validate_will(self, payload, pdf_path=None):
        # Business logic here
```

#### 1.2 Implement Repository Pattern
**New files to create:**
- `repositories/civil_code_repository.py`
- `repositories/article_file_repository.py`

**Benefits:**
- Abstract file system access
- Enable easier testing with mock repositories
- Centralize legal article management

### Phase 2: Comprehensive Testing Infrastructure

#### 2.1 API Testing Framework
**File to create: `tests/test_api_endpoints.py`**
```python
import pytest
from main import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_endpoint(client):
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json['status'] == 'healthy'

def test_validate_will_endpoint(client, mock_will_service):
    # Test API contract and error handling
```

#### 2.2 Mock External Dependencies
**File to enhance: `tests/conftest.py`**
```python
import pytest
from unittest.mock import Mock

@pytest.fixture
def mock_openai_client():
    mock = Mock()
    mock.chat.completions.create.return_value.choices[0].message.content = "Valid will"
    return mock

@pytest.fixture
def mock_pdf_processor():
    mock = Mock()
    mock.extract_text.return_value = "Sample will content"
    return mock
```

#### 2.3 Test Configuration
**Add to `pyproject.toml`:**
```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = "-v --tb=short --cov=. --cov-report=term-missing"
markers = [
    "unit: Unit tests",
    "integration: Integration tests",
    "slow: Slow running tests"
]
```

### Phase 3: Configuration and Error Handling

#### 3.1 Centralized Configuration
**File to create: `config/settings.py`**
```python
from pydantic import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    openai_api_key: str
    flask_env: str = "development"
    debug: bool = False
    cors_origins: str = "*"
    
    class Config:
        env_file = ".env"

settings = Settings()
```

#### 3.2 Structured Error Handling
**File to create: `exceptions/custom_exceptions.py`**
```python
class ValidationError(Exception):
    def __init__(self, message: str, code: str, details: dict = None):
        self.message = message
        self.code = code
        self.details = details or {}

class PDFProcessingError(Exception):
    pass

class LLMServiceError(Exception):
    pass
```

## Code References

### Critical Areas for Immediate Refactoring:
- `main.py:102-223` - Will validation endpoint mixing HTTP and business logic
- `main.py:225-319` - Intestate calculation endpoint with embedded business rules  
- `will_validator.py:154-268` - CivilCodeRepo class mixing file I/O with validation logic
- `main.py:323-388` - Payment processing mixed with API handling

### Well-Structured Components to Build Upon:
- `intestate_calculator.py:540-605` - Pure calculation functions that are easily testable
- `models/estate.py:1-56` - Clean Pydantic models with proper validation
- `tests/test_intestate_disqualifications.py:10-46` - Good test patterns with custom assertions

### Missing Test Coverage Areas:
- Flask API endpoints (0% coverage)
- PDF processing utilities (`utils/will_utils.py`)
- OpenAI integration (`utils/llm_utils.py`)
- Error handling and edge cases
- Configuration management

## Architecture Insights

### Current Strengths:
1. **Domain-driven models**: Pydantic models in `estate.py` clearly represent business concepts
2. **Functional business logic**: Intestate calculation functions are pure and testable
3. **Comprehensive legal validation**: Extensive Philippine Civil Code implementation

### Critical Weaknesses:
1. **Monolithic design**: Single files handle multiple responsibilities
2. **No dependency injection**: Hard to test due to tight coupling
3. **Mixed concerns**: HTTP, business logic, and data access intertwined
4. **Limited error handling**: Basic exception handling without structured error types

### Recommended Architecture Pattern:
```
api/              # Flask route handlers
├── routes/
├── middleware/
└── serializers/

services/         # Business logic layer
├── will_validation_service.py
├── intestate_service.py
└── payment_service.py

repositories/     # Data access layer
├── civil_code_repository.py
└── file_repository.py

models/          # Domain models (existing)
utils/           # Pure utility functions (existing)
config/          # Configuration management
exceptions/      # Custom exception types
```

## Historical Context (from thoughts/)
No thoughts/ directory found - this project doesn't maintain architectural decision records or refactoring plans. This research document establishes the baseline for future architectural decisions.

## Related Research
This is the first comprehensive architectural analysis for the succession backend project.

## Open Questions
1. **Database Migration**: Should legal articles be moved from text files to a database?
2. **Authentication**: Does the system need user authentication and authorization?
3. **Caching Strategy**: Should LLM responses be cached to reduce API costs?
4. **Performance Requirements**: What are the expected load and response time requirements?
5. **Deployment Strategy**: How should the refactored services be deployed and monitored?

## Recommended Starting Point

**Begin with Phase 1.1: Extract the Will Validation Service**
1. Create `services/will_validation_service.py`
2. Move business logic from `main.py:102-223`
3. Add dependency injection for external services
4. Write comprehensive unit tests for the service
5. Update the Flask route to use the new service

This approach provides immediate benefits:
- **Testability**: Service can be tested in isolation
- **Maintainability**: Business logic separated from HTTP concerns  
- **Flexibility**: Services can be reused in different contexts
- **Progressive refactoring**: Can be done incrementally without breaking existing functionality