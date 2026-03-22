from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import SiteStatisticRow
from ..schemas import (
    AggregateStatisticsResponse,
    StatisticFact,
    StatisticsQueryResponse,
    StatisticsUploadResponseError,
    StatisticsUploadResponseSuccess,
    StatisticSource,
)
from ..services.aggregation_service import aggregate_statistics_for_dataset
from ..services.dataset_helpers import require_dataset
from ..services.statistics_service import (
    facts_from_rows,
    parse_statistics_csv,
    statistics_template_csv_content,
)

router = APIRouter(prefix="/api", tags=["statistics"])


@router.get(
    "/templates/statistics",
    summary="下载统计数据 CSV 模板 v1",
)
def download_statistics_template() -> PlainTextResponse:
    return PlainTextResponse(
        content=statistics_template_csv_content(),
        headers={
            "Content-Disposition": 'attachment; filename="statistics_template_v1.csv"',
        },
    )


@router.post(
    "/datasets/{accession}/upload-statistics",
    response_model=StatisticsUploadResponseSuccess | StatisticsUploadResponseError,
)
async def upload_statistics(
    accession: str,
    statistics_file: UploadFile = File(...),
    version: Optional[int] = Form(default=None),
    db: Session = Depends(get_db),
):
    if not statistics_file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="statistics_file 必须为 .csv 文件")

    ds, err = require_dataset(db, accession, version)
    if err:
        raise HTTPException(status_code=404, detail=err)

    site_name = ds.site.site_name
    content = await statistics_file.read()
    rows, perrors = parse_statistics_csv(content, ds, site_name)
    if perrors:
        return StatisticsUploadResponseError(status="error", errors=perrors)

    db.query(SiteStatisticRow).filter(
        SiteStatisticRow.dataset_id == ds.id,
        SiteStatisticRow.source == "uploaded",
    ).delete()
    db.commit()

    for r in rows:
        db.add(r)
    db.commit()

    return StatisticsUploadResponseSuccess(
        status="success",
        dataset_accession=ds.dataset_accession,
        version=ds.version,
        imported_rows=1,
        imported_facts=len(rows),
    )


@router.get(
    "/datasets/{accession}/statistics",
    response_model=StatisticsQueryResponse,
)
def get_statistics(
    accession: str,
    version: Optional[int] = Query(None),
    source: StatisticSource = Query(default=StatisticSource.all),
    db: Session = Depends(get_db),
):
    ds, err = require_dataset(db, accession, version)
    if err:
        raise HTTPException(status_code=404, detail=err)

    q = db.query(SiteStatisticRow).filter(SiteStatisticRow.dataset_id == ds.id)
    if source == StatisticSource.uploaded:
        q = q.filter(SiteStatisticRow.source == "uploaded")
    elif source == StatisticSource.aggregated:
        q = q.filter(SiteStatisticRow.source == "aggregated")

    rows: List[SiteStatisticRow] = q.order_by(
        SiteStatisticRow.metric_group,
        SiteStatisticRow.category,
    ).all()
    facts = facts_from_rows(rows)
    return StatisticsQueryResponse(
        dataset_accession=ds.dataset_accession,
        version=ds.version,
        site_name=ds.site.site_name,
        facts=facts,
        total_facts=len(facts),
    )


@router.post(
    "/datasets/{accession}/aggregate-statistics",
    response_model=AggregateStatisticsResponse,
)
def post_aggregate(
    accession: str,
    version: Optional[int] = Query(None),
    force: bool = Query(False),
    db: Session = Depends(get_db),
):
    ds, err = require_dataset(db, accession, version)
    if err:
        raise HTTPException(status_code=404, detail=err)

    n, msg = aggregate_statistics_for_dataset(db, ds, force=force)
    return AggregateStatisticsResponse(
        status="success",
        dataset_accession=ds.dataset_accession,
        version=ds.version,
        facts_written=n,
        message=msg,
    )
