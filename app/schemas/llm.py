"""LLM 合规与评价 schema。"""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class ComplianceCheckItem(BaseModel):
    """单条合规检查项。"""

    rule_id: str
    passed: bool
    detail: str


class LLMStructuredResult(BaseModel):
    """模型输出 JSON 的校验结构（宽松字段）。"""

    compliance_checks: List[ComplianceCheckItem] = Field(default_factory=list)
    risk_level: Literal["low", "medium", "high", "unknown"] = "unknown"
    risk_rationale: str = ""
    applicability_score: Optional[float] = Field(None, ge=0, le=100)
    applicability_notes: str = ""
    citations: List[str] = Field(default_factory=list)
    disclaimer: str = "本结果由大模型生成，仅供参考，不构成法律或合规结论。"


class LLMEvaluateRequest(BaseModel):
    modes: List[Literal["compliance", "risk", "applicability"]] = Field(
        default_factory=lambda: ["compliance", "risk", "applicability"]
    )


class LLMEvaluateResponse(BaseModel):
    status: str = "success"
    dataset_accession: str
    version: int
    evaluation_id: int
    model: str
    result: Dict[str, Any]


class LLMEvaluationSummary(BaseModel):
    id: int
    dataset_accession: str
    version: int
    model: str
    prompt_version: str
    created_at: datetime


class LLMEvaluationHistoryResponse(BaseModel):
    total: int
    items: List[LLMEvaluationSummary]


class LLMEvaluationDetailResponse(BaseModel):
    id: int
    dataset_accession: str
    version: int
    model: str
    prompt_version: str
    input_summary: Dict[str, Any]
    result_json: Dict[str, Any]
    created_at: datetime
