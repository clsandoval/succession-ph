from pydantic import BaseModel
from typing import Optional, List, Union, Any


class WillDocument(BaseModel):
    file: Optional[Any] = None  # File objects will be handled separately
    fileName: Optional[str] = None
    fileSize: Optional[int] = None
    fileType: Optional[str] = None


class GrayAreaRule(BaseModel):
    ruleNumber: int
    selectedRule: Optional[str] = None  # rule1, rule2, rule3, rule4, or custom
    customRule: Optional[str] = None


class SurvivingSpouse(BaseModel):
    exists: bool
    details: Optional[str] = None  # "regular" | "articulo_mortis" | "five_years"


class Relatives(BaseModel):
    legitimateChildren: Optional[int] = None
    illegitimateChildren: Optional[int] = None
    legitimateParents: Optional[int] = None
    illegitimateParents: Optional[int] = None
    survivingSpouse: SurvivingSpouse


class Property(BaseModel):
    id: int
    title: str
    value: float
    donation: str  # "y" or "n" or custom text


class Estate(BaseModel):
    netHereditaryEstateValue: float
    legitime: Optional[float] = None


class Metadata(BaseModel):
    submittedAt: str  # ISO timestamp
    formVersion: str


class EstatePlanningPayload(BaseModel):
    will: WillDocument
    grayAreaRules: List[GrayAreaRule]
    relatives: Relatives
    properties: List[Property]
    estate: Estate
    computedScenario: str
    metadata: Metadata
