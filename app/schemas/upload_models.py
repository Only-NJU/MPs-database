"""上传与数据集检索相关 schema。"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class UploadError(BaseModel):
    file: str
    row: int
    column: str
    message: str


class UploadResponseSuccess(BaseModel):
    status: str = "success"
    site_id: int
    imported_records: int
    dataset_accession: str
    version: int
    warnings: List[str] = []


class UploadResponseError(BaseModel):
    status: str = "error"
    errors: List[UploadError]


class DatasetSummary(BaseModel):
    dataset_accession: str
    version: int
    title: Optional[str] = None
    doi: Optional[str] = None
    project_id: Optional[str] = None

    site_name: str
    matrix_type: str
    latitude: float
    longitude: float
    sampling_time: datetime

    record_count: int


class SearchResponse(BaseModel):
    total: int
    results: List[DatasetSummary]
