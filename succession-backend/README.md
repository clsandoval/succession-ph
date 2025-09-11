# Philippine Civil Code Will Validation System

## 📋 Table of Contents

1. [System Overview](#system-overview)
2. [Architecture & Components](#architecture--components)
3. [Philippine Civil Code Integration](#philippine-civil-code-integration)
4. [Installation & Setup](#installation--setup)
5. [System Workflow](#system-workflow)
6. [Will Validation Process](#will-validation-process)
7. [Testing Framework](#testing-framework)
8. [File Structure](#file-structure)
9. [API Reference](#api-reference)
10. [Legal Context](#legal-context)
11. [Usage Examples](#usage-examples)
12. [Troubleshooting](#troubleshooting)

---

## 🎯 System Overview

The Philippine Civil Code Will Validation System is a comprehensive legal document analysis tool that validates wills according to Philippine Civil Code requirements. The system combines PDF extraction, AI-powered analysis, and legal rule validation to provide detailed assessments of will validity.

### Key Features

- **📄 PDF Processing**: Automated extraction of will content from PDF documents
- **⚖️ Legal Validation**: Compliance checking against Philippine Civil Code Articles
- **👥 Witness Analysis**: Verification of witness requirements and conflicts
- **💰 Compulsory Heirship**: Calculation of legitime shares and free portions
- **🧠 AI-Powered Analysis**: OpenAI integration for complex legal reasoning
- **🔍 Comprehensive Testing**: Extensive test suite with real example wills
- **📊 Detailed Reporting**: Verbose explanations and legal recommendations

### System Capabilities

```
┌─────────────────────────────────────────────────────────────────┐
│                    WILL VALIDATION SYSTEM                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  INPUT: PDF Will Document + Family Data + Estate Information    │
│                                ↓                                │
│  PROCESS: Legal Analysis + AI Reasoning + Code Compliance       │
│                                ↓                                │
│  OUTPUT: Validity Assessment + Recommendations + Legal Basis    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🏗️ Architecture & Components

### System Architecture Diagram

```
┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐
│   PDF Documents  │    │   Family Tree    │    │  Estate Assets   │
│                  │    │   Information    │    │   Information    │
└─────────┬────────┘    └─────────┬────────┘    └─────────┬────────┘
          │                       │                       │
          ▼                       ▼                       ▼
┌─────────────────────────────────────────────────────────────────┐
│                    WILL VALIDATOR CORE                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │ PDF Extraction  │  │ Content Parser  │  │ Legal Analyzer  │ │
│  │   Utilities     │  │                 │  │                 │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │ Civil Code      │  │ AI Integration  │  │ Validation      │ │
│  │ Repository      │  │ (OpenAI)        │  │ Engine          │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    VALIDATION RESULTS                           │
├─────────────────────────────────────────────────────────────────┤
│  • Overall Validity Status                                     │
│  • Formal Validity Assessment                                  │
│  • Witness Requirements Compliance                             │
│  • Testator Capacity Analysis                                  │
│  • Compulsory Heirship Calculations                           │
│  • Legal Recommendations                                       │
│  • Article Citations                                           │
└─────────────────────────────────────────────────────────────────┘
```

### Core Components

#### 1. **WillValidator** (`will_validator.py`)
The central orchestrator that coordinates all validation processes.

```python
class WillValidator:
    """
    Main validation engine that processes wills according to Philippine Civil Code
    """
    def __init__(self):
        self.civil_code_repo = CivilCodeRepo()
        self.openai_client = OpenAI()
    
    def validate_will_with_extraction(self, will_doc, extracted_content, 
                                    family_tree, asset_statement):
        """Complete will validation with extracted content"""
```

#### 2. **CivilCodeRepo** (`will_validator.py`)
Local repository of Philippine Civil Code articles with file-based storage.

```python
class CivilCodeRepo:
    """
    Repository for Philippine Civil Code articles
    Articles stored as individual text files for efficient retrieval
    """
    article_mapping = {
        "797": "articles/article_797.txt",  # Testator capacity
        "805": "articles/article_805.txt",  # Signature requirements
        # ... 47 total articles
    }
```

#### 3. **PDF Extraction System** (`utils/will_utils.py`)
Handles PDF content extraction and parsing.

#### 4. **Family Tree System** (`models/`)
Manages family relationships and compulsory heir calculations.

#### 5. **Testing Framework** (`tests/`)
Comprehensive test suite with real example wills.

---

## ⚖️ Philippine Civil Code Integration

### Legal Framework Implementation

The system implements specific Philippine Civil Code provisions:

#### **Formal Validity (Articles 804-810)**
```
Article 805: Testator Signature Requirements
├── Must be signed by testator
├── Signature in presence of witnesses
└── Proper acknowledgment

Article 806: Witness Requirements  
├── Exactly 3 witnesses required
├── Witnesses must be competent
└── Present during execution

Articles 807-808: Witness Qualifications
├── Age requirement (18+)
├── Mental capacity
└── No conflicts of interest
```

#### **Compulsory Heirship (Articles 887-900)**
```
Article 887: Compulsory Heir Classes
├── Descendants (1st class)
├── Ascendants (2nd class)
└── Surviving Spouse

Articles 888-889: Succession Rules
├── Descendants exclude ascendants
├── Spouse always inherits
└── Legitime calculations

Articles 894-895: Legitime Percentages
├── With spouse + children: 75% total
├── Children only: 50% of estate  
└── Parents + spouse: 75% total
```

#### **Article Storage System**

Articles are stored as individual text files:

```
articles/
├── article_797.txt  # "Persons of either sex over eighteen years..."
├── article_805.txt  # "Every will must be acknowledged before..."
├── article_806.txt  # "Every will must be acknowledged before..."
└── ... (47 total articles)
```

### Legal Validation Flow

```
┌─────────────────┐
│ Input Document  │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Extract Content │ ──── PDF Processing
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Formal Validity │ ──── Articles 804-810
├─────────────────┤
│ • Signature     │
│ • Witnesses     │
│ • Execution     │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Capacity Check  │ ──── Articles 797-799
├─────────────────┤
│ • Age (18+)     │
│ • Sound Mind    │
│ • Legal Status  │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Witness Valid.  │ ──── Articles 1027-1032
├─────────────────┤
│ • Count (3)     │
│ • Competency    │
│ • Conflicts     │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Compulsory Heir │ ──── Articles 887-900
├─────────────────┤
│ • Heir Identity │
│ • Legitime Calc │
│ • Preterition   │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Final Report    │
└─────────────────┘
```

---

## 🔧 Installation & Setup

### Prerequisites

```bash
# Python 3.8 or higher
python --version

# Required packages
pip install openai python-dotenv pathlib decimal typing
```

### Environment Configuration

1. **Create `.env` file:**
```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4

# System Configuration  
DEBUG_MODE=true
LOG_LEVEL=INFO
```

2. **Directory Structure Setup:**
```bash
succession-tool/
├── .env
├── will_validator.py
├── articles/           # Civil Code articles (47 files)
├── examples/          # Example PDF wills
├── tests/            # Test suite
├── utils/            # Utility functions
└── models/           # Data models
```

3. **Initialize Article Files:**
```bash
# Articles are already created with full Civil Code text
ls articles/
# Should show: article_797.txt, article_805.txt, etc. (47 files)
```

### Verification

```python
# Test basic functionality
from will_validator import WillValidator

validator = WillValidator()
print("System initialized successfully!")
```

---

## 🔄 System Workflow

### Complete Will Validation Process

```
START
  │
  ▼
┌─────────────────────────────────────────────────────────────┐
│                    INPUT VALIDATION                         │
├─────────────────────────────────────────────────────────────┤
│ 1. PDF Will Document                                        │
│ 2. Family Tree Information                                  │  
│ 3. Estate Asset Statement                                   │
│ 4. Environmental Configuration                              │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                   PDF PROCESSING                            │
├─────────────────────────────────────────────────────────────┤
│ extract_items(pdf_path) →                                   │
│ ├── Text extraction                                         │
│ ├── Witness identification                                  │
│ ├── Disposition parsing                                     │
│ ├── Executor detection                                      │
│ └── Content analysis                                        │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                 LEGAL VALIDATION                            │
├─────────────────────────────────────────────────────────────┤
│ PHASE 1: Formal Validity                                   │
│ ├── _check_testator_signature_enhanced()                   │
│ │   ├── Article 805 compliance                            │
│ │   ├── Signature presence verification                   │
│ │   └── AI analysis of execution                          │
│ │                                                         │
│ ├── _check_witness_requirements_formal_enhanced()          │
│ │   ├── Articles 806-808 compliance                       │
│ │   ├── Witness count verification (3 required)           │
│ │   ├── Competency assessment                             │
│ │   └── Presence during execution                         │
│ │                                                         │
│ └── Overall formal validity determination                   │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                CAPACITY ASSESSMENT                          │
├─────────────────────────────────────────────────────────────┤
│ _assess_legal_capacity_enhanced() →                        │
│ ├── Articles 797-799 analysis                              │
│ ├── Age verification (18+ years)                           │
│ ├── Sound mind indicators                                  │
│ ├── Legal status confirmation                              │
│ └── Capacity concerns identification                       │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                WITNESS VALIDATION                           │
├─────────────────────────────────────────────────────────────┤
│ _check_beneficiary_witness_conflicts_enhanced() →          │
│ ├── Articles 1027-1028, 1031-1032 analysis                │
│ ├── Beneficiary-witness conflict detection                 │  
│ ├── Witness disqualification assessment                    │
│ ├── Competency verification                                │
│ └── Conflict resolution recommendations                    │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│              COMPULSORY HEIRSHIP                            │
├─────────────────────────────────────────────────────────────┤
│ _calculate_compulsory_heirship_enhanced() →                │
│ │                                                         │
│ ├── LEGITIME CALCULATION                                   │
│ │   ├── Articles 887-895 analysis                         │
│ │   ├── Family composition assessment                     │
│ │   ├── Heir classification (descendants/ascendants)      │
│ │   ├── Percentage calculations by scenario               │
│ │   └── Individual heir share distribution                │
│ │                                                         │
│ ├── PRETERITION CHECK                                      │
│ │   ├── Article 854 compliance                            │
│ │   ├── Omitted compulsory heir detection                 │
│ │   ├── Legal consequences assessment                     │
│ │   └── Remedial actions identification                   │
│ │                                                         │
│ └── FREE PORTION CALCULATION                               │
│     ├── Available disposable portion                      │
│     ├── Testamentary freedom limits                       │
│     └── Inofficious disposition detection                 │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│               SUBSTITUTION ANALYSIS                         │
├─────────────────────────────────────────────────────────────┤
│ _validate_substitution_limits_enhanced() →                 │
│ ├── Articles 859-863 compliance                            │
│ ├── Prohibited conditions identification                   │
│ ├── Substitution validity assessment                       │
│ └── Legal restrictions verification                        │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                 RESULT COMPILATION                          │
├─────────────────────────────────────────────────────────────┤
│ compile_validation_report() →                               │
│ │                                                         │
│ ├── OVERALL VALIDITY STATUS                                │
│ │   ├── VALID / WARNING / INVALID                         │
│ │   └── Primary determination factors                     │
│ │                                                         │
│ ├── DETAILED COMPONENT RESULTS                             │
│ │   ├── Formal validity breakdown                         │
│ │   ├── Capacity assessment details                       │
│ │   ├── Witness validation results                        │
│ │   ├── Compulsory heirship calculations                  │
│ │   └── Legal compliance scores                           │
│ │                                                         │
│ ├── ARTICLE CITATIONS                                      │
│ │   ├── Referenced Civil Code provisions                  │
│ │   ├── Legal basis for each determination                │
│ │   └── Regulatory compliance mapping                     │
│ │                                                         │
│ └── RECOMMENDATIONS & GUIDANCE                             │
│     ├── Specific corrective actions                       │
│     ├── Legal consultation suggestions                    │
│     ├── Alternative validation paths                      │
│     └── Risk mitigation strategies                        │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                 OUTPUT GENERATION                           │
├─────────────────────────────────────────────────────────────┤
│ ValidationReport {                                          │
│   overall_validity: ValidationStatus                       │
│   formal_validity: { ... }                                 │
│   capacity_assessment: { ... }                             │
│   witness_validity: { ... }                                │
│   compulsory_heirship: { ... }                            │
│   recommendations: List[str]                               │
│   article_citations: List[str]                             │
│   confidence_score: float                                  │
│   processing_notes: str                                    │
│ }                                                           │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
                END
```

### AI Integration Points

The system uses OpenAI for complex legal reasoning at specific points:

```
┌─────────────────────────────────────────────────────────────┐
│                    AI INTEGRATION FLOW                      │
├─────────────────────────────────────────────────────────────┤    
│                                                             │
│ 1. SIGNATURE ANALYSIS                                       │
│    ├── Input: Will content + Article 805 text              │
│    ├── Prompt: Analyze signature compliance                │
│    └── Output: Compliance status + reasoning               │
│                                                             │
│ 2. WITNESS EVALUATION                                       │
│    ├── Input: Witness list + Articles 806-808              │
│    ├── Prompt: Evaluate witness requirements               │
│    └── Output: Validity assessment + issues                │
│                                                             │
│ 3. CAPACITY ASSESSMENT                                      │
│    ├── Input: Will content + Articles 797-799              │
│    ├── Prompt: Analyze testator capacity                   │
│    └── Output: Capacity determination + concerns           │
│                                                             │
│ 4. COMPULSORY HEIR CALCULATION                              │
│    ├── Input: Family tree + Articles 887-895               │
│    ├── Prompt: Calculate legitime shares                   │
│    └── Output: Percentage breakdown + heir shares          │
│                                                             │
│ 5. PRETERITION ANALYSIS                                     │
│    ├── Input: Will dispositions + Article 854              │
│    ├── Prompt: Identify omitted compulsory heirs           │
│    └── Output: Preterition status + consequences           │
│                                                             │
│ 6. CONFLICT DETECTION                                       │
│    ├── Input: Witnesses + beneficiaries + Arts 1027-1032   │
│    ├── Prompt: Identify witness-beneficiary conflicts      │
│    └── Output: Conflict status + disqualifications         │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🧪 Testing Framework

### Test Suite Architecture

The testing framework provides comprehensive validation across multiple scenarios:

```
tests/
├── test_will_verification_v2.py    # Main comprehensive test suite
├── results_*.json                  # Generated test results
└── example_outputs/               # Sample validation reports
```

### Test Categories

#### 1. **Extraction Integration Tests**
```python
def test_will_extraction_integration():
    """
    Tests PDF extraction and content analysis integration
    
    Coverage:
    - PDF content extraction from examples/ directory
    - Will content parsing and structuring
    - Integration with validation engine
    - Error handling for extraction failures
    """
```

#### 2. **Witness Validation Tests**
```python
def test_witness_validation():
    """
    Tests witness requirement compliance
    
    Coverage:
    - Philippine Civil Code Articles 805-808
    - 3-witness minimum requirement
    - Witness competency assessment  
    - Beneficiary-witness conflict detection
    - Disqualification scenarios
    """
```

#### 3. **Family Scenario Tests**
```python
def test_family_scenarios():
    """
    Tests compulsory heirship calculations
    
    Scenarios:
    - Spouse + legitimate children
    - Children only (no spouse)
    - Spouse + parents (no children)
    - Mixed legitimate/illegitimate children
    - Parents only (no spouse, no children)
    """
```

#### 4. **PDF Integration Tests**
```python
def test_example_will_with_pdf():
    """
    Tests complete PDF processing workflow
    
    Coverage:
    - PDF file discovery and processing
    - Content extraction pipeline
    - Validation with extracted content
    - Comparison with/without PDF analysis
    """
```

### Test Execution Flow

```
┌─────────────────────────────────────────────────────────────┐
│                 COMPREHENSIVE TEST SUITE                    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ PHASE 1: EXTRACTION INTEGRATION                            │
│ ├── Discover PDF files in examples/ directory              │
│ ├── Extract content from each PDF                          │
│ ├── Validate extraction success/failure                    │
│ ├── Run validation on extracted content                    │
│ └── Generate detailed analysis report                      │
│                                                             │
│ PHASE 2: WITNESS VALIDATION                                │
│ ├── Test witness count requirements (3 minimum)            │
│ ├── Analyze witness competency criteria                    │
│ ├── Check beneficiary-witness conflicts                    │
│ ├── Validate disqualification scenarios                    │
│ └── Assess Philippine Civil Code compliance                │
│                                                             │
│ PHASE 3: FAMILY SCENARIOS                                  │
│ ├── Test 5 different family compositions                   │
│ ├── Calculate compulsory heir identification               │
│ ├── Verify legitime percentage calculations                │
│ ├── Check preterition detection                            │
│ └── Validate free portion computations                     │
│                                                             │
│ PHASE 4: PDF INTEGRATION                                   │
│ ├── End-to-end PDF processing workflow                     │
│ ├── Complete validation pipeline testing                   │
│ ├── Error handling and recovery testing                    │
│ └── Performance and reliability assessment                 │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Running Tests

```bash
# Run comprehensive test suite
python tests/test_will_verification_v2.py

# Expected output includes:
# - Detailed validation explanations
# - Legal reasoning for each recommendation
# - Civil Code article citations
# - Success/failure analysis with suggestions
# - Comprehensive JSON result files
```

### Test Result Analysis

The test suite generates detailed JSON reports:

```json
{
  "extraction_integration": {
    "will_1": {
      "status": "success",
      "overall_validity": "warning",
      "witnesses_count": 2,
      "recommendations": [
        "Add one additional witness to meet 3-witness requirement",
        "Verify witness competency and capacity"
      ],
      "article_citations": ["805", "806", "887"]
    }
  },
  "witness_validation": { ... },
  "family_scenarios": { ... },
  "pdf_integration": { ... }
}
```

---

## 📁 File Structure

### Complete Project Layout

```
succession-tool/
│
├── 📄 README.md                    # This comprehensive documentation
├── 🔧 .env                        # Environment configuration
├── ⚖️  will_validator.py           # Main validation engine
│
├── 📚 articles/                   # Philippine Civil Code articles (local storage)
│   ├── article_797.txt           # Testator capacity requirements
│   ├── article_805.txt           # Signature and acknowledgment
│   ├── article_806.txt           # Witness requirements
│   ├── article_807.txt           # Witness qualifications
│   ├── article_808.txt           # Witness presence requirements
│   ├── article_854.txt           # Preterition of compulsory heirs
│   ├── article_887.txt           # Compulsory heirs definition
│   ├── article_888.txt           # Descendants vs ascendants
│   ├── article_889.txt           # Ascendant inheritance rights
│   ├── article_892.txt           # Surviving spouse rights
│   ├── article_894.txt           # Legitime with spouse and children
│   ├── article_895.txt           # Legitime percentages
│   └── ... (47 total articles)
│
├── 📄 examples/                   # Example will documents for testing
│   ├── Will 1.pdf                # Test will document
│   ├── Will 2.pdf                # Test will document
│   ├── ... (11 total PDFs)
│   └── extraction_summary.json   # Summary of available examples
│
├── 🧪 tests/                      # Comprehensive testing framework
│   ├── test_will_verification_v2.py          # Main test suite
│   ├── results_extraction_integration.json  # Extraction test results
│   ├── results_witness_validation.json      # Witness validation results
│   ├── results_family_scenarios.json        # Family scenario results
│   ├── results_pdf_integration.json         # PDF integration results
│   └── results_comprehensive_suite.json     # Complete test results
│
├── 🛠️  utils/                     # Utility functions and helpers
│   ├── will_utils.py             # PDF extraction and parsing utilities
│   ├── text_processing.py        # Text analysis and cleaning
│   └── validation_helpers.py     # Validation support functions
│
├── 📊 models/                     # Data models and structures
│   ├── __init__.py
│   ├── estate.py                 # Estate-related models
│   │   ├── WillDocument          # Will document representation
│   │   ├── Relatives             # Family relationship data
│   │   ├── SurvivingSpouse       # Spouse information
│   │   ├── Property              # Asset representation
│   │   ├── Estate                # Estate valuation
│   │   ├── EstatePlanningPayload # Complete estate data
│   │   └── Metadata              # Processing metadata
│   │
│   ├── validation.py             # Validation result models
│   │   ├── ValidationStatus      # VALID/WARNING/INVALID enum
│   │   ├── ValidationResult      # Individual validation result
│   │   ├── ExtractedWillContent  # Parsed will content
│   │   ├── FamilyTreeExtended    # Enhanced family tree
│   │   └── AssetStatementExtended # Enhanced asset statement
│   │
│   └── legal.py                  # Legal-specific models
│       ├── CompulsoryHeir        # Heir representation
│       ├── LegitimeCalculation   # Inheritance calculations
│       └── LegalRecommendation   # Validation recommendations
│
└── 📋 logs/                       # System logs and debugging
    ├── validation.log            # Validation process logs
    ├── extraction.log            # PDF extraction logs
    └── ai_interactions.log       # OpenAI API interaction logs
```

### Key File Descriptions

#### **Core System Files**

- **`will_validator.py`**: Main validation engine containing all legal analysis logic
- **`articles/*.txt`**: Local storage of 47 Philippine Civil Code articles
- **`.env`**: Environment configuration including OpenAI API keys

#### **Testing Infrastructure**

- **`test_will_verification_v2.py`**: Comprehensive test suite with verbose output
- **`examples/*.pdf`**: Real will documents for testing (11 PDF files)
- **`results_*.json`**: Generated test results with detailed analysis

#### **Data Models**

- **`models/estate.py`**: Estate planning data structures
- **`models/validation.py`**: Validation result representations
- **`models/legal.py`**: Legal-specific data models

#### **Utilities**

- **`utils/will_utils.py`**: PDF extraction and content parsing
- **`utils/text_processing.py`**: Text analysis utilities
- **`utils/validation_helpers.py`**: Validation support functions

---

## 🔌 API Reference

### Core Classes

#### **WillValidator**

```python
class WillValidator:
    """Main will validation engine"""
    
    def __init__(self):
        """Initialize validator with Civil Code repository and AI client"""
        
    def validate_will_with_extraction(
        self, 
        will_doc: WillDocument,
        extracted_content: ExtractedWillContent,
        family_tree: FamilyTreeExtended,
        asset_statement: AssetStatementExtended
    ) -> Dict:
        """
        Complete will validation with extracted content
        
        Returns:
            ValidationReport with detailed analysis
        """
        
    @classmethod
    def from_estate_payload(cls, payload: EstatePlanningPayload) -> 'WillValidator':
        """Create validator from estate planning payload"""
        
    def validate_estate_payload(
        self, 
        payload: EstatePlanningPayload, 
        pdf_path: Optional[str] = None
    ) -> Dict:
        """Validate complete estate planning scenario"""
```

#### **CivilCodeRepo**

```python
class CivilCodeRepo:
    """Repository for Philippine Civil Code articles"""
    
    def __init__(self):
        """Initialize with article file mappings"""
        
    def get_article(self, article_number: str) -> str:
        """
        Retrieve Civil Code article text from local files
        
        Args:
            article_number: Civil Code article number (e.g., "805")
            
        Returns:
            Full text of the article
            
        Raises:
            FileNotFoundError: If article file doesn't exist
        """
```

### Validation Methods

#### **Formal Validity**

```python
def _check_testator_signature_enhanced(
    self, 
    will_doc: WillDocument, 
    extracted_content: ExtractedWillContent
) -> ValidationResult:
    """
    Validate testator signature requirements (Article 805)
    
    Returns:
        ValidationResult with signature compliance analysis
    """

def _check_witness_requirements_formal_enhanced(
    self, 
    will_doc: WillDocument, 
    extracted_content: ExtractedWillContent
) -> ValidationResult:
    """
    Validate witness requirements (Articles 806-808)
    
    Checks:
    - 3-witness minimum requirement
    - Witness competency
    - Proper execution process
    
    Returns:
        ValidationResult with witness compliance analysis
    """
```

#### **Capacity Assessment**

```python
def _assess_legal_capacity_enhanced(
    self, 
    will_doc: WillDocument, 
    extracted_content: ExtractedWillContent
) -> ValidationResult:
    """
    Assess testator legal capacity (Articles 797-799)
    
    Evaluates:
    - Age requirement (18+ years)
    - Sound mind indicators
    - Legal status confirmation
    
    Returns:
        ValidationResult with capacity assessment
    """
```

#### **Compulsory Heirship**

```python
def _calculate_compulsory_heirship_enhanced(
    self,
    will_doc: WillDocument,
    extracted_content: ExtractedWillContent,
    family_tree: FamilyTreeExtended,
    asset_statement: AssetStatementExtended
) -> Dict:
    """
    Calculate compulsory heirship and legitime (Articles 887-900)
    
    Performs:
    - Compulsory heir identification
    - Legitime percentage calculations
    - Free portion determination
    - Preterition analysis
    
    Returns:
        Dict with detailed compulsory heirship analysis
    """

def _check_preterition_enhanced(
    self,
    will_doc: WillDocument,
    extracted_content: ExtractedWillContent,
    family_tree: FamilyTreeExtended
) -> ValidationResult:
    """
    Check for preterition of compulsory heirs (Article 854)
    
    Returns:
        ValidationResult with preterition analysis
    """
```

#### **Witness Conflicts**

```python
def _check_beneficiary_witness_conflicts_enhanced(
    self,
    will_doc: WillDocument,
    extracted_content: ExtractedWillContent
) -> ValidationResult:
    """
    Check for beneficiary-witness conflicts (Articles 1027-1032)
    
    Analyzes:
    - Witness-beneficiary relationships
    - Disqualification scenarios
    - Conflict resolution options
    
    Returns:
        ValidationResult with conflict analysis
    """
```

### Data Models

#### **ValidationResult**

```python
@dataclass
class ValidationResult:
    status: ValidationStatus          # VALID, WARNING, or INVALID
    message: str                     # Human-readable explanation
    details: Dict[str, Any]          # Detailed analysis data
    article_references: List[str]    # Relevant Civil Code articles
    recommendations: List[str]       # Specific recommendations
    confidence_score: float          # AI confidence level
```

#### **ExtractedWillContent**

```python
@dataclass
class ExtractedWillContent:
    status: str                      # Extraction status
    dispositions: List[Dict]         # Will dispositions/bequests
    total_dispositions: int          # Number of dispositions
    executor: Optional[str]          # Named executor
    witnesses: List[str]             # Witness names
    analysis_notes: str              # Extraction analysis
    extraction_method: str           # Method used for extraction
    text_length: int                 # Length of extracted text
```

#### **FamilyTreeExtended**

```python
@dataclass
class FamilyTreeExtended:
    relatives: Relatives             # Family relationship data
    compulsory_heirs: List[Dict]     # Identified compulsory heirs
    total_asset_value: Decimal       # Total estate value
    net_estate_value: Decimal        # Net estate after liabilities
    
    def calculate_legitime_shares(self) -> Dict[str, float]:
        """Calculate individual heir legitime shares"""
        
    def identify_compulsory_heirs(self) -> List[Dict]:
        """Identify and classify compulsory heirs"""
```

### Usage Examples

#### **Basic Will Validation**

```python
from will_validator import WillValidator
from models.estate import WillDocument, Relatives, SurvivingSpouse

# Initialize validator
validator = WillValidator()

# Create will document
will_doc = WillDocument(
    fileName="example_will.pdf",
    fileType="application/pdf",
    fileSize=150000
)

# Define family structure
relatives = Relatives(
    legitimateChildren=2,
    illegitimateChildren=0,
    legitimateParents=0,
    survivingSpouse=SurvivingSpouse(exists=True, details="married 25 years")
)

# Create family tree
family_tree = FamilyTreeExtended(relatives=relatives)

# Create asset statement
asset_statement = AssetStatementExtended(
    estate=Estate(netHereditaryEstateValue=2000000.0),
    properties=[
        Property(id=1, title="Family Home", value=1500000.0),
        Property(id=2, title="Investments", value=500000.0)
    ]
)

# Extract content from PDF (if available)
extracted_content = extract_will_content_from_pdf("path/to/will.pdf")

# Perform validation
validation_report = validator.validate_will_with_extraction(
    will_doc=will_doc,
    extracted_content=extracted_content,
    family_tree=family_tree,
    asset_statement=asset_statement
)

# Access results
print(f"Overall Validity: {validation_report['overall_validity'].value}")
print(f"Recommendations: {validation_report['recommendations']}")
print(f"Article Citations: {validation_report['article_citations']}")
```

#### **Estate Payload Validation**

```python
from models.estate import EstatePlanningPayload, Metadata

# Create complete estate payload
payload = EstatePlanningPayload(
    will=will_doc,
    relatives=relatives,
    properties=properties,
    estate=estate,
    computedScenario="family_with_spouse_and_children",
    metadata=Metadata(
        submittedAt="2024-01-01T00:00:00Z",
        formVersion="1.0"
    )
)

# Initialize validator from payload
validator = WillValidator.from_estate_payload(payload)

# Validate with optional PDF
validation_report = validator.validate_estate_payload(
    payload, 
    pdf_path="path/to/will.pdf"  # Optional
)
```

#### **Testing Integration**

```python
# Run comprehensive test suite
from tests.test_will_verification_v2 import run_comprehensive_test_suite

# Execute all tests
results = run_comprehensive_test_suite()

# Access specific test results
extraction_results = results["extraction_integration"]
witness_results = results["witness_validation"]
family_results = results["family_scenarios"]
```

This completes the comprehensive documentation of the Philippine Civil Code Will Validation System. The system provides detailed legal analysis, AI-powered reasoning, and extensive testing capabilities for validating wills according to Philippine legal requirements.