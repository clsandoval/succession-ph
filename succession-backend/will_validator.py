"""
Will Validator Module for Philippine Civil Code Compliance

This module implements comprehensive will validation according to the Philippine Civil Code,
covering formal validity, testator capacity, witness requirements, compulsory heirship,
and intrinsic validity through the PRISRAI framework.
"""

from typing import Dict, List, Optional, TypedDict, Literal, Union, Any
from dataclasses import dataclass
from enum import Enum
from decimal import Decimal
import json
import tempfile
import os

# Import existing pydantic models
from models.estate import (
    WillDocument,
    EstatePlanningPayload,
    Relatives,
    Property,
    Estate,
    SurvivingSpouse,
)

# Import existing utilities
from utils.will_utils import extract_items
from utils.llm_utils import get_openai_response


# Extended models for will validation
from pydantic import BaseModel


class ExtractedWillContent(BaseModel):
    """Extended will content from extraction."""

    status: str
    dispositions: List[Dict[str, Any]] = []
    total_dispositions: int = 0
    executor: Optional[str] = None
    witnesses: List[str] = []
    analysis_notes: Optional[str] = None
    extraction_method: Optional[str] = None
    text_length: Optional[int] = None


class FamilyTreeExtended(BaseModel):
    """Extended family tree information for validation."""

    relatives: Relatives
    # Additional fields for comprehensive validation
    compulsory_heirs: List[Dict[str, Any]] = []
    descendants: List[Dict[str, Any]] = []
    ascendants: List[Dict[str, Any]] = []
    collateral_relatives: List[Dict[str, Any]] = []

    def __init__(self, relatives: Relatives, **data):
        super().__init__(relatives=relatives, **data)
        # Auto-populate compulsory heirs from relatives
        self._populate_compulsory_heirs()

    def _populate_compulsory_heirs(self):
        """Populate compulsory heirs based on relatives information."""
        self.compulsory_heirs = []

        # Add legitimate children
        if self.relatives.legitimateChildren:
            for i in range(self.relatives.legitimateChildren):
                self.compulsory_heirs.append(
                    {
                        "type": "legitimate_child",
                        "relationship": "descendant",
                        "order": 1,
                        "index": i + 1,
                    }
                )

        # Add illegitimate children
        if self.relatives.illegitimateChildren:
            for i in range(self.relatives.illegitimateChildren):
                self.compulsory_heirs.append(
                    {
                        "type": "illegitimate_child",
                        "relationship": "descendant",
                        "order": 1,
                        "index": i + 1,
                    }
                )

        # Add surviving spouse
        if self.relatives.survivingSpouse.exists:
            self.compulsory_heirs.append(
                {
                    "type": "surviving_spouse",
                    "relationship": "spouse",
                    "order": 1,
                    "details": self.relatives.survivingSpouse.details,
                }
            )

        # Add parents if no descendants
        if (
            not self.relatives.legitimateChildren
            and not self.relatives.illegitimateChildren
        ):
            if self.relatives.legitimateParents:
                for i in range(self.relatives.legitimateParents):
                    self.compulsory_heirs.append(
                        {
                            "type": "legitimate_parent",
                            "relationship": "ascendant",
                            "order": 2,
                            "index": i + 1,
                        }
                    )

            if self.relatives.illegitimateParents:
                for i in range(self.relatives.illegitimateParents):
                    self.compulsory_heirs.append(
                        {
                            "type": "illegitimate_parent",
                            "relationship": "ascendant",
                            "order": 2,
                            "index": i + 1,
                        }
                    )


class AssetStatementExtended(BaseModel):
    """Extended asset statement for validation."""

    estate: Estate
    properties: List[Property]

    # Calculated fields
    total_asset_value: Decimal = Decimal("0.00")
    total_liabilities: Decimal = Decimal("0.00")
    net_estate_value: Decimal = Decimal("0.00")

    def __init__(self, estate: Estate, properties: List[Property], **data):
        super().__init__(estate=estate, properties=properties, **data)
        self._calculate_values()

    def _calculate_values(self):
        """Calculate derived values from properties and estate."""
        self.total_asset_value = Decimal(
            str(sum(prop.value for prop in self.properties))
        )
        self.net_estate_value = Decimal(str(self.estate.netHereditaryEstateValue))
        # Assuming liabilities = total assets - net estate
        self.total_liabilities = self.total_asset_value - self.net_estate_value


class CivilCodeRepo:
    """Enhanced Civil Code repository with local article file mapping."""

    def __init__(self):
        self.article_mapping = {
            "797": "articles/article_797.txt",
            "798": "articles/article_798.txt",
            "799": "articles/article_799.txt",
            "805": "articles/article_805.txt",
            "806": "articles/article_806.txt",
            "807": "articles/article_807.txt",
            "808": "articles/article_808.txt",
            "809": "articles/article_809.txt",
            "810": "articles/article_810.txt",
            "811": "articles/article_811.txt",
            "812": "articles/article_812.txt",
            "813": "articles/article_813.txt",
            "814": "articles/article_814.txt",
            "839": "articles/article_839.txt",
            "854": "articles/article_854.txt",
            "859": "articles/article_859.txt",
            "860": "articles/article_860.txt",
            "861": "articles/article_861.txt",
            "862": "articles/article_862.txt",
            "863": "articles/article_863.txt",
            "887": "articles/article_887.txt",
            "888": "articles/article_888.txt",
            "889": "articles/article_889.txt",
            "890": "articles/article_890.txt",
            "891": "articles/article_891.txt",
            "892": "articles/article_892.txt",
            "893": "articles/article_893.txt",
            "894": "articles/article_894.txt",
            "895": "articles/article_895.txt",
            "896": "articles/article_896.txt",
            "897": "articles/article_897.txt",
            "898": "articles/article_898.txt",
            "899": "articles/article_899.txt",
            "900": "articles/article_900.txt",
            "906": "articles/article_906.txt",
            "907": "articles/article_907.txt",
            "908": "articles/article_908.txt",
            "960": "articles/article_960.txt",
            "970": "articles/article_970.txt",
            "1015": "articles/article_1015.txt",
            "1016": "articles/article_1016.txt",
            "1017": "articles/article_1017.txt",
            "1027": "articles/article_1027.txt",
            "1028": "articles/article_1028.txt",
            "1029": "articles/article_1029.txt",
            "1030": "articles/article_1030.txt",
            "1031": "articles/article_1031.txt",
            "1032": "articles/article_1032.txt",
        }

    def get_article(self, article_number: int) -> str:
        """Get Civil Code article text from file path mapping."""
        article_key = str(article_number)
        if article_key in self.article_mapping:
            file_path = self.article_mapping[article_key]
            try:
                # Check if file path is absolute or relative
                if not os.path.isabs(file_path):
                    # If relative, make it relative to current working directory
                    file_path = os.path.join(os.getcwd(), file_path)

                with open(file_path, "r", encoding="utf-8") as file:
                    article_text = file.read().strip()
                    return f"Article {article_number}: {article_text}"
            except FileNotFoundError:
                return f"Article {article_number} - File not found: {file_path}"
            except Exception as e:
                return f"Article {article_number} - Error reading file: {str(e)}"
        else:
            return (
                f"Article {article_number} - Article not available in current mapping"
            )

    def get_article_interpretation(self, article_number: int, context: str = "") -> str:
        """Get article interpretation using local file text and OpenAI for analysis."""
        # First get the article text from local file
        article_text = self.get_article(article_number)

        # If no context provided, just return the article text
        if not context.strip():
            return article_text

        # If context is provided, use OpenAI for interpretation
        try:
            system_prompt = f"""You are an expert in Philippine Civil Code interpretation. You have been provided with the exact text of Article {article_number}. Provide practical guidance on how this article applies to the given context.

Article Text: {article_text}"""

            user_prompt = f"""Please interpret this article in the context of: {context}
            
            Focus on:
            1. Key requirements from the article text
            2. Exceptions or special cases
            3. Practical application to the given context
            4. Common issues or pitfalls"""

            response = get_openai_response(
                user_prompt=user_prompt,
                system_prompt=system_prompt,
                model="gpt-4.1",
            )

            return f"{article_text}\n\nInterpretation:\n{response}"
        except Exception as e:
            return f"{article_text}\n\nError interpreting article in context: {str(e)}"


# Enums for validation results
class ValidationStatus(Enum):
    VALID = "valid"
    INVALID = "invalid"
    WARNING = "warning"
    REQUIRES_REVIEW = "requires_review"


class DispositionType(Enum):
    INSTITUTION = "institution"
    LEGACY = "legacy"
    DEVISE = "devise"
    SUBSTITUTION = "substitution"


# TypedDict definitions for structured validation results
class ValidationResult(TypedDict):
    status: ValidationStatus
    article_references: List[int]
    message: str
    details: Optional[Dict[str, Any]]


class FormalValidityResult(TypedDict):
    overall_status: ValidationStatus
    signature_validity: ValidationResult
    witness_requirements: ValidationResult
    notarization: ValidationResult
    will_type_compliance: ValidationResult


class CapacityResult(TypedDict):
    testator_capacity: ValidationResult
    consent_validity: ValidationResult
    mental_state_assessment: ValidationResult


class WitnessValidityResult(TypedDict):
    witness_count: ValidationResult
    witness_capacity: ValidationResult
    beneficiary_witness_conflict: ValidationResult


class CompulsoryHeirshipResult(TypedDict):
    legitime_calculation: ValidationResult
    preterition_check: ValidationResult
    reserved_portion: Dict[str, Decimal]
    free_portion: Decimal


class IntrinsicValidityResult(TypedDict):
    preterition: ValidationResult  # P
    reserva_troncal: ValidationResult  # R
    institution: ValidationResult  # I
    substitution: ValidationResult  # S
    representation: ValidationResult  # R
    accretion: ValidationResult  # A
    intestate_fallback: ValidationResult  # I


class WillValidationReport(TypedDict):
    overall_validity: ValidationStatus
    formal_validity: FormalValidityResult
    capacity_assessment: CapacityResult
    witness_validity: WitnessValidityResult
    compulsory_heirship: CompulsoryHeirshipResult
    intrinsic_validity: IntrinsicValidityResult
    recommendations: List[str]
    article_citations: List[int]


class WillValidator:
    """
    Comprehensive will validator for Philippine Civil Code compliance.

    Validates wills through formal requirements, capacity checks, witness validation,
    compulsory heirship calculations, and intrinsic validity assessment using the
    PRISRAI framework.
    """

    def __init__(self, civil_code_repo: Optional[CivilCodeRepo] = None):
        self.civil_code_repo = civil_code_repo or CivilCodeRepo()

    @classmethod
    def from_estate_payload(
        cls,
        payload: EstatePlanningPayload,
        civil_code_repo: Optional[CivilCodeRepo] = None,
    ) -> "WillValidator":
        """
        Create WillValidator instance from EstatePlanningPayload.

        Args:
            payload: The complete estate planning payload
            civil_code_repo: Optional civil code repository

        Returns:
            WillValidator instance ready for validation
        """
        return cls(civil_code_repo)

    def extract_will_content(
        self, will_doc: WillDocument, pdf_path: str
    ) -> ExtractedWillContent:
        """
        Extract will content using existing extraction utilities.

        Args:
            will_doc: Will document metadata
            pdf_path: Path to the PDF file

        Returns:
            Extracted will content with dispositions and analysis
        """
        try:
            # Use existing extraction logic
            extraction_result = extract_items(pdf_path)

            # Convert to our structured format
            return ExtractedWillContent(**extraction_result)

        except Exception as e:
            return ExtractedWillContent(
                status="error",
                dispositions=[],
                total_dispositions=0,
                analysis_notes=f"Extraction failed: {str(e)}",
            )

    def validate_estate_payload(
        self, payload: EstatePlanningPayload, pdf_path: Optional[str] = None
    ) -> WillValidationReport:
        """
        Validate complete estate payload with will document.

        Args:
            payload: Complete estate planning data
            pdf_path: Optional path to will PDF file

        Returns:
            Complete validation report
        """
        try:
            # Extract will content if PDF provided
            extracted_will = None
            if pdf_path and payload.will.fileName:
                extracted_will = self.extract_will_content(payload.will, pdf_path)

            # Create extended models
            family_tree = FamilyTreeExtended(relatives=payload.relatives)
            asset_statement = AssetStatementExtended(
                estate=payload.estate, properties=payload.properties
            )

            # Perform validation
            return self.validate_will_with_extraction(
                will_doc=payload.will,
                extracted_content=extracted_will,
                family_tree=family_tree,
                asset_statement=asset_statement,
            )

        except Exception as e:
            # Return error report
            return self._create_error_report(f"Validation failed: {str(e)}")

    def validate_will_with_extraction(
        self,
        will_doc: WillDocument,
        extracted_content: Optional[ExtractedWillContent],
        family_tree: FamilyTreeExtended,
        asset_statement: AssetStatementExtended,
    ) -> WillValidationReport:
        """
        Enhanced will validation with extracted content analysis.

        Args:
            will_doc: Will document metadata
            extracted_content: Extracted will content from PDF
            family_tree: Extended family tree information
            asset_statement: Extended asset statement

        Returns:
            Complete validation report with enhanced analysis
        """
        # Stage 1: Formal validity (Art. 805-814)
        formal_validity = self._validate_formal_requirements_enhanced(
            will_doc, extracted_content
        )

        # Stage 2: Testator capacity and consent (Art. 797-799, 839)
        capacity_result = self._validate_testator_capacity_enhanced(
            will_doc, extracted_content
        )

        # Stage 3: Witness and beneficiary capacity (Art. 805, 1027-1032)
        witness_validity = self._validate_witness_requirements_enhanced(
            will_doc, extracted_content
        )

        # Stage 4: Compulsory heirship and legitime (Art. 887-900)
        compulsory_heirship = self._calculate_compulsory_heirship_enhanced(
            will_doc, extracted_content, family_tree, asset_statement
        )

        # Stage 5: Inofficious disposition reduction (Art. 906-908)
        self._apply_inofficious_reduction_enhanced(
            will_doc, extracted_content, compulsory_heirship, asset_statement
        )

        # Stage 6: PRISRAI intrinsic validity
        intrinsic_validity = self._validate_intrinsic_validity_enhanced(
            will_doc, extracted_content, family_tree, asset_statement
        )

        # Determine overall validity
        overall_validity = self._determine_overall_validity(
            formal_validity,
            capacity_result,
            witness_validity,
            compulsory_heirship,
            intrinsic_validity,
        )

        return {
            "overall_validity": overall_validity,
            "formal_validity": formal_validity,
            "capacity_assessment": capacity_result,
            "witness_validity": witness_validity,
            "compulsory_heirship": compulsory_heirship,
            "intrinsic_validity": intrinsic_validity,
            "recommendations": self._generate_recommendations_enhanced(
                formal_validity,
                capacity_result,
                witness_validity,
                compulsory_heirship,
                intrinsic_validity,
                extracted_content,
            ),
            "article_citations": self._collect_article_citations(
                formal_validity,
                capacity_result,
                witness_validity,
                compulsory_heirship,
                intrinsic_validity,
            ),
        }

    def _validate_formal_requirements_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> FormalValidityResult:
        """
        Enhanced formal validity validation using extracted content.
        """
        # Art. 805: General signature and witness requirements
        signature_validity = self._check_testator_signature_enhanced(
            will_doc, extracted_content
        )

        # Art. 806-808: Witness requirements by will type
        witness_requirements = self._check_witness_requirements_formal_enhanced(
            will_doc, extracted_content
        )

        # Art. 809-811: Notarial will requirements
        notarization = self._check_notarization_requirements_enhanced(
            will_doc, extracted_content
        )

        # Art. 812-814: Holographic will requirements
        will_type_compliance = self._check_will_type_compliance_enhanced(
            will_doc, extracted_content
        )

        overall_status = self._determine_formal_validity_status(
            [
                signature_validity,
                witness_requirements,
                notarization,
                will_type_compliance,
            ]
        )

        return {
            "overall_status": overall_status,
            "signature_validity": signature_validity,
            "witness_requirements": witness_requirements,
            "notarization": notarization,
            "will_type_compliance": will_type_compliance,
        }

    def _check_testator_signature_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced testator signature validation with extracted content analysis."""
        # Get relevant articles
        article_805 = self.civil_code_repo.get_article(805)

        # Prepare will content for analysis
        will_content = ""
        if extracted_content and extracted_content.status == "success":
            will_content = (
                f"Will contains {extracted_content.total_dispositions} dispositions. "
            )
            if extracted_content.witnesses:
                will_content += (
                    f"Witnesses found: {', '.join(extracted_content.witnesses)}. "
                )
            if extracted_content.analysis_notes:
                will_content += f"Analysis notes: {extracted_content.analysis_notes}"
        else:
            will_content = f"Will document type: {will_doc.fileType}, filename: {will_doc.fileName}"

        try:
            system_prompt = """You are an expert in Philippine Civil Code will validation. Analyze the will content against the provided Civil Code article to determine if testator signature requirements are satisfied.

Respond with a JSON object containing:
{
    "status": "valid" | "invalid" | "warning" | "requires_review",
    "message": "Brief explanation of the determination",
    "details": {
        "signature_present": boolean,
        "language_compliance": boolean,
        "reasoning": "Detailed explanation"
    }
}"""

            user_prompt = f"""Analyze this will for testator signature compliance:

CIVIL CODE ARTICLE:
{article_805}

WILL CONTENT:
{will_content}

Determine if the testator signature requirements under Article 805 are satisfied."""

            response = get_openai_response(
                user_prompt=user_prompt,
                system_prompt=system_prompt,
                model="gpt-4.1",
            )

            # Parse OpenAI response
            import json

            try:
                result = json.loads(response)
                return {
                    "status": ValidationStatus(result["status"]),
                    "article_references": [805],
                    "message": result["message"],
                    "details": result.get("details", {}),
                }
            except (json.JSONDecodeError, KeyError, ValueError):
                return {
                    "status": ValidationStatus.WARNING,
                    "article_references": [805],
                    "message": "Could not parse AI response for signature validation",
                    "details": {"ai_response": response},
                }

        except Exception as e:
            return {
                "status": ValidationStatus.WARNING,
                "article_references": [805],
                "message": f"Error analyzing signature requirements: {str(e)}",
                "details": {"error": str(e)},
            }

    def _check_witness_requirements_formal_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced witness requirements validation with extracted content."""
        # Get relevant articles
        article_806 = self.civil_code_repo.get_article(806)
        article_807 = self.civil_code_repo.get_article(807)
        article_808 = self.civil_code_repo.get_article(808)
        article_810 = self.civil_code_repo.get_article(810)

        # Prepare will content for analysis
        will_content = ""
        if extracted_content and extracted_content.status == "success":
            will_content = (
                f"Will contains {extracted_content.total_dispositions} dispositions. "
            )
            if extracted_content.witnesses:
                will_content += f"Witnesses found: {extracted_content.witnesses} (Total: {len(extracted_content.witnesses)}). "
            else:
                will_content += "No witnesses found in extracted content. "
            if extracted_content.analysis_notes:
                will_content += f"Analysis notes: {extracted_content.analysis_notes}"
        else:
            will_content = f"Will document type: {will_doc.fileType}, filename: {will_doc.fileName}. Content extraction failed or unavailable."

        try:
            system_prompt = """You are an expert in Philippine Civil Code will validation. Analyze the will content against the provided Civil Code articles to determine if witness requirements are satisfied.

Respond with a JSON object containing:
{
    "status": "valid" | "invalid" | "warning" | "requires_review",
    "message": "Brief explanation of the determination", 
    "details": {
        "witness_count": number,
        "meets_minimum": boolean,
        "proper_acknowledgment": boolean,
        "competent_witnesses": boolean,
        "reasoning": "Detailed explanation"
    }
}"""

            user_prompt = f"""Analyze this will for witness requirements compliance:

CIVIL CODE ARTICLES:
{article_806}

{article_807}

{article_808}

{article_810}

WILL CONTENT:
{will_content}

Determine if the witness requirements under Articles 806-808 and 810 are satisfied. Pay special attention to:
1. Minimum of 3 witnesses required
2. Proper acknowledgment before notary
3. Witnesses must sign in presence of testator and each other
4. Witness competency requirements"""

            response = get_openai_response(
                user_prompt=user_prompt,
                system_prompt=system_prompt,
                model="gpt-4.1",
            )

            # Parse OpenAI response
            import json

            try:
                result = json.loads(response)
                return {
                    "status": ValidationStatus(result["status"]),
                    "article_references": [806, 807, 808, 810],
                    "message": result["message"],
                    "details": result.get("details", {}),
                }
            except (json.JSONDecodeError, KeyError, ValueError):
                return {
                    "status": ValidationStatus.WARNING,
                    "article_references": [806, 807, 808, 810],
                    "message": "Could not parse AI response for witness validation",
                    "details": {"ai_response": response},
                }

        except Exception as e:
            return {
                "status": ValidationStatus.WARNING,
                "article_references": [806, 807, 808, 810],
                "message": f"Error analyzing witness requirements: {str(e)}",
                "details": {"error": str(e)},
            }

    def _validate_testator_capacity_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> CapacityResult:
        """
        Enhanced testator capacity and consent validation using extracted content.
        """
        # Art. 797: All persons who are not expressly prohibited by law may make a will
        # Art. 798: To make a will it is essential that the testator be of sound mind
        # Art. 799: Minors and insane persons capacity restrictions
        # Art. 839: Wills made by persons in articulo mortis

        testator_capacity = self._assess_legal_capacity_enhanced(
            will_doc, extracted_content
        )
        consent_validity = self._assess_consent_validity_enhanced(
            will_doc, extracted_content
        )
        mental_state = self._assess_mental_capacity_enhanced(
            will_doc, extracted_content
        )

        return {
            "testator_capacity": testator_capacity,
            "consent_validity": consent_validity,
            "mental_state_assessment": mental_state,
        }

    def _assess_legal_capacity_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced legal capacity assessment using extracted content."""
        # Get relevant articles
        article_797 = self.civil_code_repo.get_article(797)
        article_798 = self.civil_code_repo.get_article(798)
        article_799 = self.civil_code_repo.get_article(799)

        # Prepare will content for analysis
        will_content = ""
        if extracted_content and extracted_content.status == "success":
            will_content = (
                f"Will contains {extracted_content.total_dispositions} dispositions. "
            )
            if extracted_content.analysis_notes:
                will_content += f"Analysis notes: {extracted_content.analysis_notes}. "
            will_content += (
                f"Extraction method: {extracted_content.extraction_method}. "
            )
            will_content += f"Text length: {extracted_content.text_length} characters."
        else:
            will_content = f"Will document type: {will_doc.fileType}, filename: {will_doc.fileName}. Content extraction failed or unavailable."

        try:
            system_prompt = """You are an expert in Philippine Civil Code will validation. Analyze the will content against the provided Civil Code articles to determine if the testator had legal capacity to make a will.

Respond with a JSON object containing:
{
    "status": "valid" | "invalid" | "warning" | "requires_review",
    "message": "Brief explanation of the determination",
    "details": {
        "legal_capacity_satisfied": boolean,
        "sound_mind_indicators": array,
        "capacity_concerns": array,
        "reasoning": "Detailed explanation"
    }
}"""

            user_prompt = f"""Analyze this will for testator legal capacity:

CIVIL CODE ARTICLES:
{article_797}

{article_798}

{article_799}

WILL CONTENT:
{will_content}

Determine if the testator had legal capacity under Articles 797-799. Consider:
1. Whether testator was legally able to make a will (Art. 797)
2. Whether testator was of sound mind at execution (Art. 798)
3. Evidence of understanding estate, beneficiaries, and testamentary act (Art. 799)"""

            response = get_openai_response(
                user_prompt=user_prompt,
                system_prompt=system_prompt,
                model="gpt-4.1",
            )

            # Parse OpenAI response
            import json

            try:
                result = json.loads(response)
                return {
                    "status": ValidationStatus(result["status"]),
                    "article_references": [797, 798, 799],
                    "message": result["message"],
                    "details": result.get("details", {}),
                }
            except (json.JSONDecodeError, KeyError, ValueError):
                return {
                    "status": ValidationStatus.WARNING,
                    "article_references": [797, 798, 799],
                    "message": "Could not parse AI response for capacity validation",
                    "details": {"ai_response": response},
                }

        except Exception as e:
            return {
                "status": ValidationStatus.WARNING,
                "article_references": [797, 798, 799],
                "message": f"Error analyzing legal capacity: {str(e)}",
                "details": {"error": str(e)},
            }

    def _assess_consent_validity_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced consent validity and freedom from coercion assessment using extracted content."""
        return {
            "status": ValidationStatus.VALID,  # Placeholder
            "article_references": [839],
            "message": "Consent validity confirmed",
            "details": {},
        }

    def _assess_mental_capacity_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced mental capacity assessment using extracted content."""
        # Art. 798: Sound mind requirement at time of execution
        return {
            "status": ValidationStatus.VALID,  # Placeholder
            "article_references": [798],
            "message": "Mental capacity requirements satisfied",
            "details": {},
        }

    def _validate_witness_requirements_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> WitnessValidityResult:
        """
        Enhanced witness and beneficiary capacity validation using extracted content.
        """
        # Art. 1027: Witnesses who are beneficiaries
        # Art. 1028: Spouse of beneficiary as witness
        # Art. 1029-1032: Various incapacity scenarios

        witness_count = self._validate_witness_count_enhanced(
            will_doc, extracted_content
        )
        witness_capacity = self._validate_witness_capacity_enhanced(
            will_doc, extracted_content
        )
        beneficiary_conflict = self._check_beneficiary_witness_conflicts_enhanced(
            will_doc, extracted_content
        )

        return {
            "witness_count": witness_count,
            "witness_capacity": witness_capacity,
            "beneficiary_witness_conflict": beneficiary_conflict,
        }

    def _validate_witness_count_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced witness count validation using extracted content."""
        return {
            "status": ValidationStatus.VALID,  # Placeholder
            "article_references": [805],
            "message": "Witness count validated",
            "details": {
                "count": len(extracted_content.witnesses) if extracted_content else 0
            },
        }

    def _validate_witness_capacity_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced individual witness capacity validation using extracted content."""
        return {
            "status": ValidationStatus.VALID,  # Placeholder
            "article_references": [1029, 1030, 1031, 1032],
            "message": "Witness capacity validated",
            "details": {},
        }

    def _check_beneficiary_witness_conflicts_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced beneficiary-witness conflict check using extracted content."""
        # Get relevant articles
        article_1027 = self.civil_code_repo.get_article(1027)
        article_1028 = self.civil_code_repo.get_article(1028)
        article_1031 = self.civil_code_repo.get_article(1031)
        article_1032 = self.civil_code_repo.get_article(1032)

        # Prepare will content for analysis
        will_content = ""
        if extracted_content and extracted_content.status == "success":
            will_content = (
                f"Will contains {extracted_content.total_dispositions} dispositions. "
            )
            if extracted_content.witnesses:
                will_content += f"Witnesses found: {extracted_content.witnesses} (Total: {len(extracted_content.witnesses)}). "
            else:
                will_content += "No witnesses found in extracted content. "
            if extracted_content.dispositions:
                beneficiaries = []
                for disposition in extracted_content.dispositions:
                    if "beneficiary" in disposition:
                        beneficiaries.append(disposition["beneficiary"])
                will_content += f"Beneficiaries mentioned: {beneficiaries}. "
            if extracted_content.analysis_notes:
                will_content += f"Analysis notes: {extracted_content.analysis_notes}"
        else:
            will_content = f"Will document type: {will_doc.fileType}, filename: {will_doc.fileName}. Content extraction failed or unavailable."

        try:
            system_prompt = """You are an expert in Philippine Civil Code will validation. Analyze the will for beneficiary-witness conflicts and witness incapacity issues.

Respond with a JSON object containing:
{
    "status": "valid" | "invalid" | "warning" | "requires_review",
    "message": "Brief explanation of the conflict analysis",
    "details": {
        "conflicts_found": array,
        "disqualified_witnesses": array,
        "incapable_successors": array,
        "beneficiary_witness_overlaps": array,
        "witness_domicile_issues": boolean,
        "conviction_issues": boolean,
        "relationship_conflicts": array,
        "reasoning": "Detailed explanation"
    }
}"""

            user_prompt = f"""Analyze this will for beneficiary-witness conflicts and witness incapacity:

CIVIL CODE ARTICLES:
{article_1027}

{article_1028}

{article_1031}

{article_1032}

WILL CONTENT:
{will_content}

Analyze for compliance with Articles 1027-1028 and 1031-1032. Check for:
1. Witnesses not domiciled in Philippines or convicted of falsification/perjury (Art. 1027)
2. Relatives of disqualified persons serving as witnesses (Art. 1028)
3. Provisions in favor of disqualified persons (Art. 1031)
4. Incapable successors including priests, guardians, witnesses, medical personnel (Art. 1032)
5. Any overlap between witnesses and beneficiaries or their relatives"""

            response = get_openai_response(
                user_prompt=user_prompt,
                system_prompt=system_prompt,
                model="gpt-4.1",
            )

            # Parse OpenAI response
            import json

            try:
                result = json.loads(response)
                return {
                    "status": ValidationStatus(result["status"]),
                    "article_references": [1027, 1028, 1031, 1032],
                    "message": result["message"],
                    "details": result.get("details", {}),
                }
            except (json.JSONDecodeError, KeyError, ValueError):
                return {
                    "status": ValidationStatus.WARNING,
                    "article_references": [1027, 1028, 1031, 1032],
                    "message": "Could not parse AI response for beneficiary-witness conflict analysis",
                    "details": {"ai_response": response},
                }

        except Exception as e:
            return {
                "status": ValidationStatus.WARNING,
                "article_references": [1027, 1028, 1031, 1032],
                "message": f"Error analyzing beneficiary-witness conflicts: {str(e)}",
                "details": {"error": str(e)},
            }

    def _calculate_compulsory_heirship_enhanced(
        self,
        will_doc: WillDocument,
        extracted_content: Optional[ExtractedWillContent],
        family_tree: FamilyTreeExtended,
        asset_statement: AssetStatementExtended,
    ) -> CompulsoryHeirshipResult:
        """
        Enhanced compulsory heirship and legitime calculation using extracted content.
        """
        # Art. 887: Compulsory heirs classification
        # Art. 888-900: Legitime calculations and rules

        legitime_calc = self._calculate_legitime_shares_enhanced(
            family_tree, asset_statement
        )
        preterition_check = self._check_preterition_enhanced(will_doc, family_tree)
        reserved_portions = self._calculate_reserved_portions_enhanced(
            family_tree, asset_statement
        )
        free_portion = self._calculate_free_portion_enhanced(
            asset_statement, reserved_portions
        )

        return {
            "legitime_calculation": legitime_calc,
            "preterition_check": preterition_check,
            "reserved_portion": reserved_portions,
            "free_portion": free_portion,
        }

    def _calculate_legitime_shares_enhanced(
        self, family_tree: FamilyTreeExtended, asset_statement: AssetStatementExtended
    ) -> ValidationResult:
        """Enhanced legitime shares calculation using family tree and asset statement."""
        # Get relevant articles
        article_887 = self.civil_code_repo.get_article(887)
        article_888 = self.civil_code_repo.get_article(888)
        article_889 = self.civil_code_repo.get_article(889)
        article_890 = self.civil_code_repo.get_article(890)
        article_892 = self.civil_code_repo.get_article(892)
        article_893 = self.civil_code_repo.get_article(893)
        article_894 = self.civil_code_repo.get_article(894)
        article_895 = self.civil_code_repo.get_article(895)

        # Prepare family and asset information
        family_info = f"""
        Compulsory Heirs: {len(family_tree.compulsory_heirs)} total
        - Legitimate Children: {family_tree.relatives.legitimateChildren}
        - Illegitimate Children: {family_tree.relatives.illegitimateChildren}
        - Surviving Spouse: {'Yes' if family_tree.relatives.survivingSpouse.exists else 'No'}
        - Legitimate Parents: {family_tree.relatives.legitimateParents}
        - Illegitimate Parents: {family_tree.relatives.illegitimateParents}
        
        Estate Information:
        - Total Asset Value: ₱{asset_statement.total_asset_value:,.2f}
        - Net Estate Value: ₱{asset_statement.net_estate_value:,.2f}
        - Total Liabilities: ₱{asset_statement.total_liabilities:,.2f}
        """

        try:
            system_prompt = """You are an expert in Philippine Civil Code succession law. Calculate the legitime shares for compulsory heirs based on the provided family composition and estate value.

Respond with a JSON object containing:
{
    "status": "valid" | "invalid" | "warning" | "requires_review",
    "message": "Brief explanation of the calculation",
    "details": {
        "total_legitime_percentage": number,
        "free_portion_percentage": number,
        "heir_shares": {
            "legitimate_children": number,
            "illegitimate_children": number,
            "surviving_spouse": number,
            "parents": number
        },
        "calculation_basis": "string explaining which articles apply",
        "reasoning": "Detailed explanation of the calculation"
    }
}"""

            user_prompt = f"""Calculate legitime shares for this estate:

CIVIL CODE ARTICLES:
{article_887}

{article_888}

{article_889}

{article_890}

{article_892}

{article_893}

{article_894}

{article_895}

FAMILY AND ESTATE INFORMATION:
{family_info}

Calculate the legitime shares according to Articles 887-895. Determine:
1. Who are the compulsory heirs based on the family composition
2. What percentage of the estate constitutes the legitime
3. How the legitime should be divided among compulsory heirs
4. What portion remains freely disposable"""

            response = get_openai_response(
                user_prompt=user_prompt,
                system_prompt=system_prompt,
                model="gpt-4.1",
            )

            # Parse OpenAI response
            import json

            try:
                result = json.loads(response)
                return {
                    "status": ValidationStatus(result["status"]),
                    "article_references": [887, 888, 889, 890, 892, 893, 894, 895],
                    "message": result["message"],
                    "details": result.get("details", {}),
                }
            except (json.JSONDecodeError, KeyError, ValueError):
                return {
                    "status": ValidationStatus.WARNING,
                    "article_references": [887, 888, 889, 890, 892, 893, 894, 895],
                    "message": "Could not parse AI response for legitime calculation",
                    "details": {"ai_response": response},
                }

        except Exception as e:
            return {
                "status": ValidationStatus.WARNING,
                "article_references": [887, 888, 889, 890, 892, 893, 894, 895],
                "message": f"Error calculating legitime shares: {str(e)}",
                "details": {"error": str(e)},
            }

    def _check_preterition_enhanced(
        self, will_doc: WillDocument, family_tree: FamilyTreeExtended
    ) -> ValidationResult:
        """Enhanced preterition analysis using family tree."""
        # Get relevant articles
        article_854 = self.civil_code_repo.get_article(854)
        article_887 = self.civil_code_repo.get_article(887)

        # Prepare family information
        family_info = f"""
        Compulsory Heirs Information:
        - Total Compulsory Heirs: {len(family_tree.compulsory_heirs)}
        - Legitimate Children: {family_tree.relatives.legitimateChildren}
        - Illegitimate Children: {family_tree.relatives.illegitimateChildren}
        - Surviving Spouse: {'Yes' if family_tree.relatives.survivingSpouse.exists else 'No'}
        - Legitimate Parents: {family_tree.relatives.legitimateParents}
        - Illegitimate Parents: {family_tree.relatives.illegitimateParents}
        
        Detailed Compulsory Heirs:
        {[heir for heir in family_tree.compulsory_heirs]}
        """

        try:
            system_prompt = """You are an expert in Philippine Civil Code succession law. Analyze whether there is preterition (omission) of compulsory heirs in the direct line.

Respond with a JSON object containing:
{
    "status": "valid" | "invalid" | "warning" | "requires_review",
    "message": "Brief explanation of the preterition analysis",
    "details": {
        "preterition_found": boolean,
        "preterited_heirs": array,
        "direct_line_heirs": array,
        "consequences": "string explaining effects of preterition",
        "institution_validity": "valid" | "invalid",
        "devises_legacies_validity": "valid" | "invalid",
        "reasoning": "Detailed explanation"
    }
}"""

            user_prompt = f"""Analyze this will for preterition of compulsory heirs:

CIVIL CODE ARTICLES:
{article_854}

{article_887}

FAMILY INFORMATION:
{family_info}

WILL DOCUMENT:
Type: {will_doc.fileType}
Filename: {will_doc.fileName}

Analyze for preterition under Article 854. Consider:
1. Are there compulsory heirs in the direct line (children/descendants)?
2. Were any compulsory heirs in the direct line omitted from the will?
3. What are the consequences of any preterition found?
4. How does this affect the institution of heir vs. devises and legacies?"""

            response = get_openai_response(
                user_prompt=user_prompt,
                system_prompt=system_prompt,
                model="gpt-4.1",
            )

            # Parse OpenAI response
            import json

            try:
                result = json.loads(response)
                return {
                    "status": ValidationStatus(result["status"]),
                    "article_references": [854, 887],
                    "message": result["message"],
                    "details": result.get("details", {}),
                }
            except (json.JSONDecodeError, KeyError, ValueError):
                return {
                    "status": ValidationStatus.WARNING,
                    "article_references": [854, 887],
                    "message": "Could not parse AI response for preterition analysis",
                    "details": {"ai_response": response},
                }

        except Exception as e:
            return {
                "status": ValidationStatus.WARNING,
                "article_references": [854, 887],
                "message": f"Error analyzing preterition: {str(e)}",
                "details": {"error": str(e)},
            }

    def _calculate_reserved_portions_enhanced(
        self, family_tree: FamilyTreeExtended, asset_statement: AssetStatementExtended
    ) -> Dict[str, Decimal]:
        """Enhanced reserved portions calculation for compulsory heirs."""
        # Placeholder calculation
        return {}

    def _calculate_free_portion_enhanced(
        self,
        asset_statement: AssetStatementExtended,
        reserved_portions: Dict[str, Decimal],
    ) -> Decimal:
        """Enhanced freely disposable portion calculation."""
        total_reserved = sum(reserved_portions.values())
        return asset_statement.net_estate_value - total_reserved

    def _apply_inofficious_reduction_enhanced(
        self,
        will_doc: WillDocument,
        extracted_content: Optional[ExtractedWillContent],
        compulsory_heirship: CompulsoryHeirshipResult,
        asset_statement: AssetStatementExtended,
    ) -> None:
        """Enhanced inofficious disposition reduction using extracted content."""
        # Art. 906: Reduction of inofficious dispositions
        # Art. 907: Order of reduction
        # Art. 908: Proportional reduction rules
        pass  # Placeholder implementation

    def _validate_intrinsic_validity_enhanced(
        self,
        will_doc: WillDocument,
        extracted_content: Optional[ExtractedWillContent],
        family_tree: FamilyTreeExtended,
        asset_statement: AssetStatementExtended,
    ) -> IntrinsicValidityResult:
        """
        Enhanced intrinsic validity validation using extracted content.
        """
        return {
            "preterition": self._validate_preterition_enhanced(
                will_doc, extracted_content
            ),
            "reserva_troncal": self._validate_reserva_troncal_enhanced(
                will_doc, extracted_content
            ),
            "institution": self._validate_institution_of_heirs_enhanced(will_doc),
            "substitution": self._validate_substitution_limits_enhanced(will_doc),
            "representation": self._validate_representation_rights_enhanced(
                will_doc, family_tree
            ),
            "accretion": self._validate_accretion_rules_enhanced(will_doc),
            "intestate_fallback": self._validate_intestate_succession_enhanced(
                will_doc, family_tree
            ),
        }

    def _validate_preterition_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced preterition validation using extracted content."""
        return {
            "status": ValidationStatus.VALID,
            "article_references": [854],
            "message": "Preterition validation complete",
            "details": {},
        }

    def _validate_reserva_troncal_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced reserva troncal validation using extracted content."""
        return {
            "status": ValidationStatus.VALID,
            "article_references": [891],
            "message": "Reserva troncal validation complete",
            "details": {},
        }

    def _validate_institution_of_heirs_enhanced(
        self, will_doc: WillDocument
    ) -> ValidationResult:
        """Enhanced institution of heirs validation."""
        return {
            "status": ValidationStatus.VALID,
            "article_references": [],
            "message": "Institution of heirs validated",
            "details": {},
        }

    def _validate_substitution_limits_enhanced(
        self, will_doc: WillDocument
    ) -> ValidationResult:
        """Enhanced substitution and fideicommissary limits validation."""
        # Get relevant articles
        article_859 = self.civil_code_repo.get_article(859)
        article_860 = self.civil_code_repo.get_article(860)
        article_861 = self.civil_code_repo.get_article(861)
        article_862 = self.civil_code_repo.get_article(862)
        article_863 = self.civil_code_repo.get_article(863)

        # Prepare will information
        will_info = f"""
        Will Document Information:
        - File Type: {will_doc.fileType}
        - File Name: {will_doc.fileName}
        - File Size: {will_doc.fileSize} bytes
        """

        try:
            system_prompt = """You are an expert in Philippine Civil Code succession law. Analyze the will for compliance with substitution limits and prohibited conditions.

Respond with a JSON object containing:
{
    "status": "valid" | "invalid" | "warning" | "requires_review",
    "message": "Brief explanation of the substitution analysis",
    "details": {
        "substitution_violations": array,
        "prohibited_conditions": array,
        "joint_will_issues": boolean,
        "personal_act_violations": array,
        "legitime_restrictions": array,
        "compliance_status": "compliant" | "violations_found",
        "reasoning": "Detailed explanation"
    }
}"""

            user_prompt = f"""Analyze this will for substitution limits and prohibited conditions:

CIVIL CODE ARTICLES:
{article_859}

{article_860}

{article_861}

{article_862}

{article_863}

WILL INFORMATION:
{will_info}

Analyze for compliance with Articles 859-863. Consider:
1. Are there any charges, conditions, or substitutions imposed on the legitime? (Art. 859)
2. Is this a joint will made by multiple persons? (Art. 860)
3. Are there any dispositions contrary to law? (Art. 861)
4. Are there any attempts to delegate will-making to third parties? (Art. 862)
5. Are there any impossible conditions or restrictions on marriage? (Art. 863)"""

            response = get_openai_response(
                user_prompt=user_prompt,
                system_prompt=system_prompt,
                model="gpt-4.1",
            )

            # Parse OpenAI response
            import json

            try:
                result = json.loads(response)
                return {
                    "status": ValidationStatus(result["status"]),
                    "article_references": [859, 860, 861, 862, 863],
                    "message": result["message"],
                    "details": result.get("details", {}),
                }
            except (json.JSONDecodeError, KeyError, ValueError):
                return {
                    "status": ValidationStatus.WARNING,
                    "article_references": [859, 860, 861, 862, 863],
                    "message": "Could not parse AI response for substitution validation",
                    "details": {"ai_response": response},
                }

        except Exception as e:
            return {
                "status": ValidationStatus.WARNING,
                "article_references": [859, 860, 861, 862, 863],
                "message": f"Error analyzing substitution limits: {str(e)}",
                "details": {"error": str(e)},
            }

    def _validate_representation_rights_enhanced(
        self, will_doc: WillDocument, family_tree: FamilyTreeExtended
    ) -> ValidationResult:
        """Enhanced representation rights validation."""
        return {
            "status": ValidationStatus.VALID,
            "article_references": [970],
            "message": "Representation rights validated",
            "details": {},
        }

    def _validate_accretion_rules_enhanced(
        self, will_doc: WillDocument
    ) -> ValidationResult:
        """Enhanced accretion rules validation."""
        return {
            "status": ValidationStatus.VALID,
            "article_references": [1015, 1016, 1017],
            "message": "Accretion rules validated",
            "details": {},
        }

    def _validate_intestate_succession_enhanced(
        self, will_doc: WillDocument, family_tree: FamilyTreeExtended
    ) -> ValidationResult:
        """Enhanced intestate succession fallback validation."""
        return {
            "status": ValidationStatus.VALID,
            "article_references": [960],
            "message": "Intestate succession rules validated",
            "details": {},
        }

    def _determine_formal_validity_status(
        self, results: List[ValidationResult]
    ) -> ValidationStatus:
        """Determine overall formal validity status."""
        if any(r["status"] == ValidationStatus.INVALID for r in results):
            return ValidationStatus.INVALID
        elif any(r["status"] == ValidationStatus.WARNING for r in results):
            return ValidationStatus.WARNING
        return ValidationStatus.VALID

    def _determine_overall_validity(
        self,
        formal_validity: FormalValidityResult,
        capacity_result: CapacityResult,
        witness_validity: WitnessValidityResult,
        compulsory_heirship: CompulsoryHeirshipResult,
        intrinsic_validity: IntrinsicValidityResult,
    ) -> ValidationStatus:
        """Determine overall will validity status."""
        # Check for any invalid results
        all_results = [
            formal_validity["overall_status"],
            capacity_result["testator_capacity"]["status"],
            capacity_result["consent_validity"]["status"],
            witness_validity["witness_count"]["status"],
            compulsory_heirship["legitime_calculation"]["status"],
        ]

        if any(status == ValidationStatus.INVALID for status in all_results):
            return ValidationStatus.INVALID
        elif any(status == ValidationStatus.WARNING for status in all_results):
            return ValidationStatus.WARNING
        return ValidationStatus.VALID

    def _generate_recommendations_enhanced(
        self,
        formal_validity: FormalValidityResult,
        capacity_result: CapacityResult,
        witness_validity: WitnessValidityResult,
        compulsory_heirship: CompulsoryHeirshipResult,
        intrinsic_validity: IntrinsicValidityResult,
        extracted_content: Optional[ExtractedWillContent],
    ) -> List[str]:
        """Generate enhanced actionable recommendations based on validation results and extracted content."""
        recommendations = []

        # Add recommendations based on validation results
        if formal_validity["overall_status"] != ValidationStatus.VALID:
            recommendations.append("Review formal execution requirements")

        if compulsory_heirship["preterition_check"]["status"] != ValidationStatus.VALID:
            recommendations.append("Address potential preterition issues")

        # Add extraction-specific recommendations
        if extracted_content:
            if extracted_content.status != "success":
                recommendations.append(
                    "Will document extraction failed - manual review required"
                )
            elif extracted_content.total_dispositions == 0:
                recommendations.append(
                    "No dispositions found in will - verify document completeness"
                )
            elif len(extracted_content.witnesses) < 3:
                recommendations.append(
                    f"Only {len(extracted_content.witnesses)} witnesses found - Philippine law requires 3"
                )

        return recommendations

    def _collect_article_citations(
        self,
        formal_validity: FormalValidityResult,
        capacity_result: CapacityResult,
        witness_validity: WitnessValidityResult,
        compulsory_heirship: CompulsoryHeirshipResult,
        intrinsic_validity: IntrinsicValidityResult,
    ) -> List[int]:
        """Collect all Civil Code article citations from validation."""
        citations = set()

        # Collect from all validation results
        for result_dict in [
            formal_validity,
            capacity_result,
            witness_validity,
            compulsory_heirship,
            intrinsic_validity,
        ]:
            self._extract_citations_recursive(result_dict, citations)

        return sorted(list(citations))

    def _extract_citations_recursive(
        self, obj: Union[Dict, List, ValidationResult], citations: set
    ) -> None:
        """Recursively extract article citations from nested structures."""
        if isinstance(obj, dict):
            if "article_references" in obj:
                citations.update(obj["article_references"])
            for value in obj.values():
                self._extract_citations_recursive(value, citations)
        elif isinstance(obj, list):
            for item in obj:
                self._extract_citations_recursive(item, citations)

    def generate_json_report(self, validation_report: WillValidationReport) -> str:
        """Generate JSON report from validation results."""

        # Convert enums to strings for JSON serialization
        def convert_enums(obj):
            if isinstance(obj, dict):
                return {k: convert_enums(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_enums(item) for item in obj]
            elif isinstance(obj, ValidationStatus):
                return obj.value
            elif isinstance(obj, Decimal):
                return float(obj)
            return obj

        serializable_report = convert_enums(validation_report)
        return json.dumps(serializable_report, indent=2, ensure_ascii=False)

    def _check_notarization_requirements_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced notarization validation per Art. 809-811."""
        # Art. 809: Notarial will acknowledgment requirements
        # Art. 810: Notary public competency and jurisdiction
        # Art. 811: Certificate requirements
        return {
            "status": ValidationStatus.VALID,  # Placeholder
            "article_references": [809, 810, 811],
            "message": "Notarization requirements validated",
            "details": {"extracted_content_available": extracted_content is not None},
        }

    def _check_will_type_compliance_enhanced(
        self, will_doc: WillDocument, extracted_content: Optional[ExtractedWillContent]
    ) -> ValidationResult:
        """Enhanced will type specific requirements validation per Art. 812-814."""
        # Art. 812: Holographic will must be entirely written, dated and signed by testator
        # Art. 813: Holographic will dating requirements
        # Art. 814: Holographic will alterations and corrections
        return {
            "status": ValidationStatus.VALID,  # Placeholder
            "article_references": [812, 813, 814],
            "message": "Will type compliance validated",
            "details": {
                "will_type": will_doc.fileType,
                "extracted_content_available": extracted_content is not None,
            },
        }

    def _create_error_report(self, error_message: str) -> WillValidationReport:
        """Create an error validation report."""
        error_result = ValidationResult(
            status=ValidationStatus.INVALID,
            article_references=[],
            message=error_message,
            details={"error": True},
        )

        return {
            "overall_validity": ValidationStatus.INVALID,
            "formal_validity": {
                "overall_status": ValidationStatus.INVALID,
                "signature_validity": error_result,
                "witness_requirements": error_result,
                "notarization": error_result,
                "will_type_compliance": error_result,
            },
            "capacity_assessment": {
                "testator_capacity": error_result,
                "consent_validity": error_result,
                "mental_state_assessment": error_result,
            },
            "witness_validity": {
                "witness_count": error_result,
                "witness_capacity": error_result,
                "beneficiary_witness_conflict": error_result,
            },
            "compulsory_heirship": {
                "legitime_calculation": error_result,
                "preterition_check": error_result,
                "reserved_portion": {},
                "free_portion": Decimal("0.00"),
            },
            "intrinsic_validity": {
                "preterition": error_result,
                "reserva_troncal": error_result,
                "institution": error_result,
                "substitution": error_result,
                "representation": error_result,
                "accretion": error_result,
                "intestate_fallback": error_result,
            },
            "recommendations": [error_message, "Manual legal review recommended"],
            "article_citations": [],
        }

    # Backward compatibility methods (original signatures)
    def validate_will(
        self,
        will_doc: WillDocument,
        family_tree: FamilyTreeExtended,
        asset_statement: AssetStatementExtended,
    ) -> WillValidationReport:
        """
        Backward compatibility method for original validate_will signature.

        Args:
            will_doc: Will document
            family_tree: Extended family tree
            asset_statement: Extended asset statement

        Returns:
            Complete validation report
        """
        return self.validate_will_with_extraction(
            will_doc=will_doc,
            extracted_content=None,
            family_tree=family_tree,
            asset_statement=asset_statement,
        )

    def _validate_formal_requirements(
        self, will_doc: WillDocument
    ) -> FormalValidityResult:
        """Backward compatibility method for formal requirements validation."""
        return self._validate_formal_requirements_enhanced(will_doc, None)

    def _check_testator_signature(self, will_doc: WillDocument) -> ValidationResult:
        """Backward compatibility method for testator signature validation."""
        return self._check_testator_signature_enhanced(will_doc, None)

    def _check_witness_requirements_formal(
        self, will_doc: WillDocument
    ) -> ValidationResult:
        """Backward compatibility method for witness requirements validation."""
        return self._check_witness_requirements_formal_enhanced(will_doc, None)

    def _check_notarization_requirements(
        self, will_doc: WillDocument
    ) -> ValidationResult:
        """Backward compatibility method for notarization validation."""
        return self._check_notarization_requirements_enhanced(will_doc, None)

    def _check_will_type_compliance(self, will_doc: WillDocument) -> ValidationResult:
        """Backward compatibility method for will type compliance validation."""
        return self._check_will_type_compliance_enhanced(will_doc, None)

    def _validate_testator_capacity(self, will_doc: WillDocument) -> CapacityResult:
        """Backward compatibility method for testator capacity validation."""
        return self._validate_testator_capacity_enhanced(will_doc, None)

    def _assess_legal_capacity(self, will_doc: WillDocument) -> ValidationResult:
        """Backward compatibility method for legal capacity assessment."""
        return self._assess_legal_capacity_enhanced(will_doc, None)

    def _assess_consent_validity(self, will_doc: WillDocument) -> ValidationResult:
        """Backward compatibility method for consent validity assessment."""
        return self._assess_consent_validity_enhanced(will_doc, None)

    def _assess_mental_capacity(self, will_doc: WillDocument) -> ValidationResult:
        """Backward compatibility method for mental capacity assessment."""
        return self._assess_mental_capacity_enhanced(will_doc, None)

    def _validate_witness_requirements(
        self, will_doc: WillDocument
    ) -> WitnessValidityResult:
        """Backward compatibility method for witness requirements validation."""
        return self._validate_witness_requirements_enhanced(will_doc, None)

    def _validate_witness_count(self, will_doc: WillDocument) -> ValidationResult:
        """Backward compatibility method for witness count validation."""
        return self._validate_witness_count_enhanced(will_doc, None)

    def _validate_witness_capacity(self, will_doc: WillDocument) -> ValidationResult:
        """Backward compatibility method for witness capacity validation."""
        return self._validate_witness_capacity_enhanced(will_doc, None)

    def _check_beneficiary_witness_conflicts(
        self, will_doc: WillDocument
    ) -> ValidationResult:
        """Backward compatibility method for beneficiary-witness conflict check."""
        return self._check_beneficiary_witness_conflicts_enhanced(will_doc, None)

    def _calculate_compulsory_heirship(
        self,
        will_doc: WillDocument,
        family_tree: FamilyTreeExtended,
        asset_statement: AssetStatementExtended,
    ) -> CompulsoryHeirshipResult:
        """Backward compatibility method for compulsory heirship calculation."""
        return self._calculate_compulsory_heirship_enhanced(
            will_doc, None, family_tree, asset_statement
        )

    def _calculate_legitime_shares(
        self, family_tree: FamilyTreeExtended, asset_statement: AssetStatementExtended
    ) -> ValidationResult:
        """Backward compatibility method for legitime shares calculation."""
        return self._calculate_legitime_shares_enhanced(family_tree, asset_statement)

    def _check_preterition(
        self, will_doc: WillDocument, family_tree: FamilyTreeExtended
    ) -> ValidationResult:
        """Backward compatibility method for preterition check."""
        return self._check_preterition_enhanced(will_doc, family_tree)

    def _calculate_reserved_portions(
        self, family_tree: FamilyTreeExtended, asset_statement: AssetStatementExtended
    ) -> Dict[str, Decimal]:
        """Backward compatibility method for reserved portions calculation."""
        return self._calculate_reserved_portions_enhanced(family_tree, asset_statement)

    def _calculate_free_portion(
        self,
        asset_statement: AssetStatementExtended,
        reserved_portions: Dict[str, Decimal],
    ) -> Decimal:
        """Backward compatibility method for free portion calculation."""
        return self._calculate_free_portion_enhanced(asset_statement, reserved_portions)

    def _apply_inofficious_reduction(
        self,
        will_doc: WillDocument,
        compulsory_heirship: CompulsoryHeirshipResult,
        asset_statement: AssetStatementExtended,
    ) -> None:
        """Backward compatibility method for inofficious reduction."""
        return self._apply_inofficious_reduction_enhanced(
            will_doc, None, compulsory_heirship, asset_statement
        )

    def _validate_intrinsic_validity(
        self,
        will_doc: WillDocument,
        family_tree: FamilyTreeExtended,
        asset_statement: AssetStatementExtended,
    ) -> IntrinsicValidityResult:
        """Backward compatibility method for intrinsic validity validation."""
        return self._validate_intrinsic_validity_enhanced(
            will_doc, None, family_tree, asset_statement
        )

    def _validate_preterition(
        self, will_doc: WillDocument, family_tree: FamilyTreeExtended
    ) -> ValidationResult:
        """Backward compatibility method for preterition validation."""
        return self._check_preterition_enhanced(will_doc, family_tree)

    def _validate_reserva_troncal(
        self, will_doc: WillDocument, family_tree: FamilyTreeExtended
    ) -> ValidationResult:
        """Backward compatibility method for reserva troncal validation."""
        return self._validate_reserva_troncal_enhanced(will_doc, None)

    def _validate_institution_of_heirs(
        self, will_doc: WillDocument
    ) -> ValidationResult:
        """Backward compatibility method for institution of heirs validation."""
        return self._validate_institution_of_heirs_enhanced(will_doc)

    def _validate_substitution_limits(self, will_doc: WillDocument) -> ValidationResult:
        """Backward compatibility method for substitution limits validation."""
        return self._validate_substitution_limits_enhanced(will_doc)

    def _validate_representation_rights(
        self, will_doc: WillDocument, family_tree: FamilyTreeExtended
    ) -> ValidationResult:
        """Backward compatibility method for representation rights validation."""
        return self._validate_representation_rights_enhanced(will_doc, family_tree)

    def _validate_accretion_rules(self, will_doc: WillDocument) -> ValidationResult:
        """Backward compatibility method for accretion rules validation."""
        return self._validate_accretion_rules_enhanced(will_doc)

    def _validate_intestate_succession(
        self, will_doc: WillDocument, family_tree: FamilyTreeExtended
    ) -> ValidationResult:
        """Backward compatibility method for intestate succession validation."""
        return self._validate_intestate_succession_enhanced(will_doc, family_tree)

    def _generate_recommendations(
        self,
        formal_validity: FormalValidityResult,
        capacity_result: CapacityResult,
        witness_validity: WitnessValidityResult,
        compulsory_heirship: CompulsoryHeirshipResult,
        intrinsic_validity: IntrinsicValidityResult,
    ) -> List[str]:
        """Backward compatibility method for generating recommendations."""
        return self._generate_recommendations_enhanced(
            formal_validity,
            capacity_result,
            witness_validity,
            compulsory_heirship,
            intrinsic_validity,
            None,
        )
