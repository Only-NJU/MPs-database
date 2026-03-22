from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import LLMEvaluation
from ..schemas import (
    LLMEvaluationDetailResponse,
    LLMEvaluationHistoryResponse,
    LLMEvaluationSummary,
    LLMEvaluateRequest,
    LLMEvaluateResponse,
)
from ..services.dataset_helpers import require_dataset
from ..services.llm_service import run_llm_evaluation

router = APIRouter(prefix="/api", tags=["llm"])


@router.post(
    "/datasets/{accession}/llm/evaluate",
    response_model=LLMEvaluateResponse,
)
def evaluate_dataset(
    accession: str,
    body: LLMEvaluateRequest,
    version: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    ds, err = require_dataset(db, accession, version)
    if err:
        raise HTTPException(status_code=404, detail=err)

    try:
        ev, result = run_llm_evaluation(db, ds, body.modes)
    except RuntimeError as e:
        raise HTTPException(status_code=503, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM 调用失败: {e}") from e

    return LLMEvaluateResponse(
        status="success",
        dataset_accession=ds.dataset_accession,
        version=ds.version,
        evaluation_id=ev.id,
        model=ev.model,
        result=result.model_dump(),
    )


@router.get(
    "/datasets/{accession}/llm/history",
    response_model=LLMEvaluationHistoryResponse,
)
def llm_history(
    accession: str,
    version: Optional[int] = None,
    db: Session = Depends(get_db),
):
    ds, err = require_dataset(db, accession, version)
    if err:
        raise HTTPException(status_code=404, detail=err)

    rows = (
        db.query(LLMEvaluation)
        .filter(LLMEvaluation.dataset_id == ds.id)
        .order_by(LLMEvaluation.created_at.desc())
        .all()
    )
    items = [
        LLMEvaluationSummary(
            id=r.id,
            dataset_accession=ds.dataset_accession,
            version=ds.version,
            model=r.model,
            prompt_version=r.prompt_version,
            created_at=r.created_at,
        )
        for r in rows
    ]
    return LLMEvaluationHistoryResponse(total=len(items), items=items)


@router.get(
    "/datasets/{accession}/llm/history/{evaluation_id}",
    response_model=LLMEvaluationDetailResponse,
)
def llm_history_detail(
    accession: str,
    evaluation_id: int,
    version: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    import json

    ds, err = require_dataset(db, accession, version)
    if err:
        raise HTTPException(status_code=404, detail=err)

    r = (
        db.query(LLMEvaluation)
        .filter(LLMEvaluation.id == evaluation_id, LLMEvaluation.dataset_id == ds.id)
        .one_or_none()
    )
    if r is None:
        raise HTTPException(status_code=404, detail="未找到该评价记录")

    return LLMEvaluationDetailResponse(
        id=r.id,
        dataset_accession=ds.dataset_accession,
        version=ds.version,
        model=r.model,
        prompt_version=r.prompt_version,
        input_summary=json.loads(r.input_summary),
        result_json=json.loads(r.result_json),
        created_at=r.created_at,
    )
