"""OpenAI 兼容 Chat Completions + JSON 结果解析。"""

from __future__ import annotations

import json
from typing import Any, Dict, List

import httpx
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL
from ..models import Dataset, LLMEvaluation, MicroplasticRecord, SamplingSite
from ..schemas import LLMStructuredResult


PROMPT_VERSION = "1"


def build_dataset_summary(db: Session, dataset: Dataset) -> Dict[str, Any]:
    site = db.query(SamplingSite).filter(SamplingSite.id == dataset.site_id).one()
    n_mp = (
        db.query(func.count(MicroplasticRecord.id))
        .filter(MicroplasticRecord.site_id == dataset.site_id)
        .scalar()
    )
    return {
        "dataset_accession": dataset.dataset_accession,
        "version": dataset.version,
        "title": dataset.title,
        "doi": dataset.doi,
        "project_id": dataset.project_id,
        "site_name": site.site_name,
        "matrix_type": site.matrix_type,
        "latitude": site.latitude,
        "longitude": site.longitude,
        "microplastic_record_count": int(n_mp or 0),
    }


def _build_user_prompt(modes: List[str], summary: Dict[str, Any]) -> str:
    return (
        "你是微塑料检测与数据合规助手。根据以下数据集摘要，完成分析。\n"
        f"分析模式: {', '.join(modes)}\n"
        "你必须只输出一个 JSON 对象，不要 markdown 代码围栏，键包括:\n"
        "- compliance_checks: 数组，每项 {rule_id, passed, detail}\n"
        "- risk_level: low|medium|high|unknown\n"
        "- risk_rationale: 字符串\n"
        "- applicability_score: 0-100 数字或 null\n"
        "- applicability_notes: 字符串\n"
        "- citations: 字符串数组（若无则空数组）\n"
        "- disclaimer: 简短免责声明\n"
        f"数据集摘要 JSON:\n{json.dumps(summary, ensure_ascii=False, indent=2)}"
    )


def run_llm_evaluation(
    db: Session,
    dataset: Dataset,
    modes: List[str],
) -> tuple[LLMEvaluation, LLMStructuredResult]:
    if not LLM_API_KEY:
        raise RuntimeError("未配置 LLM_API_KEY 或 DASHSCOPE_API_KEY")

    summary = build_dataset_summary(db, dataset)
    user_prompt = _build_user_prompt(modes, summary)

    payload = {
        "model": LLM_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "你只输出合法 JSON，不输出其他文字。",
            },
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
    }

    url = f"{LLM_BASE_URL.rstrip('/')}/chat/completions"

    with httpx.Client(timeout=120.0) as client:
        r = client.post(
            url,
            headers={
                "Authorization": f"Bearer {LLM_API_KEY}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        r.raise_for_status()
        data = r.json()

    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as exc:
        raise RuntimeError(f"LLM 响应格式异常: {data!r}") from exc

    content = content.strip()
    if content.startswith("```"):
        lines = content.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        content = "\n".join(lines)

    parsed = json.loads(content)
    result = LLMStructuredResult.model_validate(parsed)

    ev = LLMEvaluation(
        dataset_id=dataset.id,
        model=LLM_MODEL,
        prompt_version=PROMPT_VERSION,
        input_summary=json.dumps({"modes": modes, "summary": summary}, ensure_ascii=False),
        result_json=result.model_dump_json(),
    )
    db.add(ev)
    db.commit()
    db.refresh(ev)
    return ev, result
