
from enum import Enum
from pydantic import BaseModel, Field


class NodeType(str, Enum):
    DISEASE = "Disease"
    SYMPTOM = "Symptom"
    RISK_FACTOR = "RiskFactor"
    TEST = "Test"
    DRUG = "Drug"
    COMPLICATION = "Complication"


class EdgeType(str, Enum):
    PRESENTS_WITH = "PRESENTS_WITH"
    RISK_FACTOR = "RISK_FACTOR"
    DIAGNOSED_BY = "DIAGNOSED_BY"
    MONITORED_BY = "MONITORED_BY"
    HAS_COMPLICATION = "HAS_COMPLICATION"
    TREATED_WITH = "TREATED_WITH"
    INTERACTS_WITH = "INTERACTS_WITH"
    CONTRAINDICATED_IN = "CONTRAINDICATED_IN"
    ASSOCIATED_WITH = "ASSOCIATED_WITH"


class MedicalNode(BaseModel):
    id: str
    name: str
    type: NodeType


class MedicalEdge(BaseModel):
    source_node: str
    target_node: str
    relationship: EdgeType
    source: str
    source_url: str
    evidence: str


class ExtractionResult(BaseModel):
    nodes: list[MedicalNode] = Field(default_factory=list)
    edges: list[MedicalEdge] = Field(default_factory=list)
