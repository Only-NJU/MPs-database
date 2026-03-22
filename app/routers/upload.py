from typing import List, Optional, Union

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from fastapi.responses import PlainTextResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Dataset, MicroplasticRecord, SamplingSite
from ..schemas import (
    DatasetSummary,
    SearchResponse,
    UploadError,
    UploadResponseError,
    UploadResponseSuccess,
)
from ..services.upload_service import (
    parse_metadata_csv,
    parse_microplastics_csv,
    save_site_and_records,
)

router = APIRouter(prefix="/api", tags=["upload"])


@router.post(
    "/upload-microplastics",
    response_model=Union[UploadResponseSuccess, UploadResponseError],
)
async def upload_microplastics(
    metadata_file: UploadFile = File(
        ...,
        description="上传 metadata_template_v1.csv（可在 /api/templates/metadata 下载）",
    ),
    microplastics_file: UploadFile = File(
        ...,
        description="上传 microplastics_template_v1.csv（可在 /api/templates/microplastics 下载）",
    ),
    title: Optional[str] = Form(
        default=None,
        description="数据集/研究标题，可留空",
        example="",
    ),
    doi: Optional[str] = Form(
        default=None,
        description="关联论文 DOI，可留空",
        example="",
    ),
    project_id: Optional[str] = Form(
        default=None,
        description="项目/课题编号，可留空",
        example="",
    ),
    existing_accession: Optional[str] = Form(
        default=None,
        description="若要在已有数据集下创建新版本，填已有 accession（如 MPD000001）；否则留空自动生成新 ID",
        example="",
    ),
    db: Session = Depends(get_db),
):
    if not metadata_file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="metadata_file 必须为 .csv 文件")
    if not microplastics_file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="microplastics_file 必须为 .csv 文件")

    meta_bytes = await metadata_file.read()
    mp_bytes = await microplastics_file.read()

    meta_data, meta_errors = parse_metadata_csv(meta_bytes)
    mp_records, mp_errors = parse_microplastics_csv(mp_bytes)

    errors: List[UploadError] = []
    errors.extend(meta_errors)
    errors.extend(mp_errors)

    if errors:
        return UploadResponseError(status="error", errors=errors)

    site_id, count, accession, version = save_site_and_records(
        db,
        meta_data,
        mp_records,
        title=title,
        doi=doi,
        project_id=project_id,
        existing_accession=existing_accession,
    )

    return UploadResponseSuccess(
        status="success",
        site_id=site_id,
        imported_records=count,
        dataset_accession=accession,
        version=version,
        warnings=[],
    )


@router.get("/search-datasets", response_model=SearchResponse)
def search_datasets(
    accession: Optional[str] = None,
    doi: Optional[str] = None,
    matrix_type: Optional[str] = None,
    polymer_type: Optional[str] = None,
    shape: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """
    简单检索接口：
    - 可按 accession、doi 精确过滤
    - 可按 matrix_type、polymer_type、shape 过滤
    返回数据集概要以及每个数据集的记录条数
    """
    q = (
        db.query(Dataset, SamplingSite, func.count(MicroplasticRecord.id).label("record_count"))
        .join(SamplingSite, Dataset.site_id == SamplingSite.id)
        .join(MicroplasticRecord, MicroplasticRecord.site_id == SamplingSite.id)
        .group_by(Dataset.id, SamplingSite.id)
    )

    if accession:
        q = q.filter(Dataset.dataset_accession == accession)
    if doi:
        q = q.filter(Dataset.doi == doi)
    if matrix_type:
        q = q.filter(SamplingSite.matrix_type == matrix_type)
    if polymer_type:
        q = q.filter(MicroplasticRecord.polymer_type == polymer_type)
    if shape:
        q = q.filter(MicroplasticRecord.shape == shape)

    results = []
    for ds, site, record_count in q.all():
        results.append(
            DatasetSummary(
                dataset_accession=ds.dataset_accession,
                version=ds.version,
                title=ds.title,
                doi=ds.doi,
                project_id=ds.project_id,
                site_name=site.site_name,
                matrix_type=site.matrix_type,
                latitude=site.latitude,
                longitude=site.longitude,
                sampling_time=site.sampling_time,
                record_count=record_count,
            )
        )

    return SearchResponse(total=len(results), results=results)


@router.get(
    "/templates/metadata",
    response_class=PlainTextResponse,
    summary="下载 Metadata CSV 模板",
)
def download_metadata_template() -> Response:
    """
    返回仅包含表头的 Metadata CSV 模板：
    Site_Name,Latitude,Longitude,Sampling_Time,Matrix_Type,Sampling_Volume_L,Sampling_Area_m2
    """
    content = "Site_Name,Latitude,Longitude,Sampling_Time,Matrix_Type,Sampling_Volume_L,Sampling_Area_m2\n"
    headers = {
        "Content-Disposition": 'attachment; filename="metadata_template_v1.csv"'
    }
    return PlainTextResponse(content=content, headers=headers)


@router.get(
    "/templates/microplastics",
    response_class=PlainTextResponse,
    summary="下载 Microplastics CSV 模板",
)
def download_microplastics_template() -> Response:
    """
    返回仅包含表头的 Microplastics CSV 模板：
    Sample_ID,Size_um,Polymer_Type,Color,Aspect_Ratio,Roundness,Shape
    """
    content = "Sample_ID,Size_um,Polymer_Type,Color,Aspect_Ratio,Roundness,Shape\n"
    headers = {
        "Content-Disposition": 'attachment; filename="microplastics_template_v1.csv"'
    }
    return PlainTextResponse(content=content, headers=headers)



