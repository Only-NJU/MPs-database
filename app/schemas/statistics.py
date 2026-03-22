"""统计数据上传与查询 schema。"""

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class StatisticSource(str, Enum):
    uploaded = "uploaded"
    aggregated = "aggregated"
    all = "all"


class StatisticFact(BaseModel):
    """长表单行（API 输出）。"""

    metric_group: str = Field(..., description="如 polymer_share, shape_share, size_bin_share")
    category: str = Field(..., description="如 PE、fiber、<100_um")
    value: float
    unit: str = Field("ratio", description="ratio 0~1 或 percent 0~100")
    source: str


class StatisticsUploadError(BaseModel):
    file: str = "statistics_file"
    row: int
    column: str
    message: str


class StatisticsUploadResponseSuccess(BaseModel):
    status: str = "success"
    dataset_accession: str
    version: int
    imported_rows: int
    imported_facts: int


class StatisticsUploadResponseError(BaseModel):
    status: str = "error"
    errors: List[StatisticsUploadError]


class StatisticsQueryResponse(BaseModel):
    dataset_accession: str
    version: int
    site_name: str
    facts: List[StatisticFact]
    total_facts: int


class AggregateStatisticsResponse(BaseModel):
    status: str = "success"
    dataset_accession: str
    version: int
    facts_written: int
    message: str = ""
