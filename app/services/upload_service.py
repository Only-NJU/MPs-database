from datetime import datetime
from typing import List, Tuple

import pandas as pd
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..models import Dataset, MicroplasticRecord, SamplingSite
from ..schemas import UploadError
def generate_new_accession(db: Session) -> str:
    """
    生成类似 MPD000001 的 accession。

    简单实现：查询当前最大 accession 的数字部分，自增 1。
    对于首版/小规模使用已经足够，将来需要可替换为更稳健的序列方案。
    """
    last = (
        db.query(Dataset.dataset_accession)
        .order_by(Dataset.dataset_accession.desc())
        .limit(1)
        .scalar()
    )
    if not last:
        return "MPD000001"

    try:
        prefix = last[:3]
        num = int(last[3:])
    except Exception:
        # 若历史数据不符合约定格式，则回退为一个固定前缀
        prefix = "MPD"
        num = 0

    return f"{prefix}{num + 1:06d}"


def create_dataset_for_upload(
    db: Session,
    site: SamplingSite,
    title: str | None,
    doi: str | None,
    project_id: str | None,
    existing_accession: str | None,
) -> Tuple[str, int]:
    """
    创建或扩展一个数据集版本：
    - 若提供 existing_accession 且存在，则在该 accession 下创建新版本（version = max + 1）
    - 否则创建一个新的 accession，version = 1
    """
    if existing_accession:
        q = db.query(Dataset).filter(Dataset.dataset_accession == existing_accession)
        max_version = q.with_entities(func.max(Dataset.version)).scalar()
        if max_version is not None:
            accession = existing_accession
            version = max_version + 1
        else:
            # 如果用户给的 accession 不存在，就当作新建
            accession = generate_new_accession(db)
            version = 1
    else:
        accession = generate_new_accession(db)
        version = 1

    ds = Dataset(
        dataset_accession=accession,
        version=version,
        title=title,
        doi=doi,
        project_id=project_id,
        site=site,
    )
    db.add(ds)
    db.flush()

    return accession, version


METADATA_COLUMNS = [
    "Site_Name",
    "Latitude",
    "Longitude",
    "Sampling_Time",
    "Matrix_Type",
    "Sampling_Volume_L",
    "Sampling_Area_m2",
]

MP_COLUMNS = [
    "Sample_ID",
    "Size_um",
    "Polymer_Type",
    "Color",
    "Aspect_Ratio",
    "Roundness",
    "Shape",
]

MATRIX_TYPES = {"seawater", "freshwater", "sediment", "soil", "biota", "air", "other"}
SHAPES = {"sphere", "fiber", "fragment", "film"}


def _read_csv_bytes(content: bytes, file_label: str, errors: List[UploadError]) -> pd.DataFrame | None:
    try:
        return pd.read_csv(pd.io.common.BytesIO(content))
    except Exception as exc:  # pragma: no cover - 运行时错误信息
        errors.append(UploadError(file=file_label, row=0, column="", message=f"无法读取 CSV: {exc}"))
        return None


def parse_metadata_csv(content: bytes) -> Tuple[dict, List[UploadError]]:
    errors: List[UploadError] = []
    df = _read_csv_bytes(content, "metadata_file", errors)
    if df is None:
        return {}, errors

    missing = [c for c in METADATA_COLUMNS if c not in df.columns]
    if missing:
        errors.append(
            UploadError(
                file="metadata_file",
                row=0,
                column=",".join(missing),
                message=f"缺少必需列: {missing}",
            )
        )
        return {}, errors

    if df.shape[0] == 0:
        errors.append(
            UploadError(
                file="metadata_file",
                row=0,
                column="",
                message="Metadata CSV 必须至少有一行数据",
            )
        )
        return {}, errors

    row = df.iloc[0]
    excel_row = 2  # 表头 + 第一行数据

    site_name = str(row["Site_Name"]).strip()
    if not site_name:
        errors.append(UploadError(file="metadata_file", row=excel_row, column="Site_Name", message="Site_Name 不能为空"))

    # 纬度
    try:
        latitude = float(row["Latitude"])
        if not (-90 <= latitude <= 90):
            raise ValueError
    except Exception:
        errors.append(
            UploadError(
                file="metadata_file",
                row=excel_row,
                column="Latitude",
                message="Latitude 必须为 -90~90 之间的数值",
            )
        )
        latitude = None

    # 经度
    try:
        longitude = float(row["Longitude"])
        if not (-180 <= longitude <= 180):
            raise ValueError
    except Exception:
        errors.append(
            UploadError(
                file="metadata_file",
                row=excel_row,
                column="Longitude",
                message="Longitude 必须为 -180~180 之间的数值",
            )
        )
        longitude = None

    # 采样时间
    sampling_time_raw = str(row["Sampling_Time"]).strip()
    sampling_time_dt = None
    if not sampling_time_raw:
        errors.append(
            UploadError(
                file="metadata_file",
                row=excel_row,
                column="Sampling_Time",
                message="Sampling_Time 不能为空",
            )
        )
    else:
        for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M"):
            try:
                sampling_time_dt = datetime.strptime(sampling_time_raw, fmt)
                break
            except ValueError:
                continue
        if sampling_time_dt is None:
            errors.append(
                UploadError(
                    file="metadata_file",
                    row=excel_row,
                    column="Sampling_Time",
                    message="Sampling_Time 格式应为 YYYY-MM-DD 或 YYYY-MM-DD HH:MM",
                )
            )

    # 介质
    matrix_type = str(row["Matrix_Type"]).strip()
    if not matrix_type:
        errors.append(
            UploadError(
                file="metadata_file",
                row=excel_row,
                column="Matrix_Type",
                message="Matrix_Type 不能为空",
            )
        )
    elif matrix_type not in MATRIX_TYPES:
        errors.append(
            UploadError(
                file="metadata_file",
                row=excel_row,
                column="Matrix_Type",
                message=f"Matrix_Type 必须为 {sorted(MATRIX_TYPES)} 之一",
            )
        )

    # 体积
    volume = None
    if pd.notna(row["Sampling_Volume_L"]):
        try:
            volume = float(row["Sampling_Volume_L"])
            if volume < 0:
                raise ValueError
        except Exception:
            errors.append(
                UploadError(
                    file="metadata_file",
                    row=excel_row,
                    column="Sampling_Volume_L",
                    message="Sampling_Volume_L 必须为 >=0 的数值",
                )
            )

    # 面积
    area = None
    if pd.notna(row["Sampling_Area_m2"]):
        try:
            area = float(row["Sampling_Area_m2"])
            if area < 0:
                raise ValueError
        except Exception:
            errors.append(
                UploadError(
                    file="metadata_file",
                    row=excel_row,
                    column="Sampling_Area_m2",
                    message="Sampling_Area_m2 必须为 >=0 的数值",
                )
            )

    meta = {
        "site_name": site_name,
        "latitude": latitude,
        "longitude": longitude,
        "sampling_time": sampling_time_dt,
        "matrix_type": matrix_type,
        "sampling_volume_l": volume,
        "sampling_area_m2": area,
    }

    return meta, errors


def parse_microplastics_csv(content: bytes) -> Tuple[list, List[UploadError]]:
    errors: List[UploadError] = []
    df = _read_csv_bytes(content, "microplastics_file", errors)
    if df is None:
        return [], errors

    missing = [c for c in MP_COLUMNS if c not in df.columns]
    if missing:
        errors.append(
            UploadError(
                file="microplastics_file",
                row=0,
                column=",".join(missing),
                message=f"缺少必需列: {missing}",
            )
        )
        return [], errors

    records: list[dict] = []

    for idx, row in df.iterrows():
        excel_row = idx + 2  # 加上表头偏移

        sample_id = str(row["Sample_ID"]).strip()
        if not sample_id:
            errors.append(
                UploadError(
                    file="microplastics_file",
                    row=excel_row,
                    column="Sample_ID",
                    message="Sample_ID 不能为空",
                )
            )

        # Size_um
        size_um = None
        try:
            size_um = float(row["Size_um"])
            if size_um <= 0:
                raise ValueError
        except Exception:
            errors.append(
                UploadError(
                    file="microplastics_file",
                    row=excel_row,
                    column="Size_um",
                    message="Size_um 必须为 >0 的数值",
                )
            )

        # Polymer_Type
        polymer_type = str(row["Polymer_Type"]).strip()
        if not polymer_type:
            errors.append(
                UploadError(
                    file="microplastics_file",
                    row=excel_row,
                    column="Polymer_Type",
                    message="Polymer_Type 不能为空",
                )
            )

        # Color
        color = str(row["Color"]).strip() if pd.notna(row["Color"]) else None

        # Aspect_Ratio
        aspect_ratio = None
        if pd.notna(row["Aspect_Ratio"]):
            try:
                aspect_ratio = float(row["Aspect_Ratio"])
                if aspect_ratio <= 0:
                    raise ValueError
            except Exception:
                errors.append(
                    UploadError(
                        file="microplastics_file",
                        row=excel_row,
                        column="Aspect_Ratio",
                        message="Aspect_Ratio 必须为 >0 的数值（或留空）",
                    )
                )

        # Roundness
        roundness = None
        if pd.notna(row["Roundness"]):
            try:
                roundness = float(row["Roundness"])
                if not (0 <= roundness <= 1):
                    raise ValueError
            except Exception:
                errors.append(
                    UploadError(
                        file="microplastics_file",
                        row=excel_row,
                        column="Roundness",
                        message="Roundness 必须在 0~1 之间（或留空）",
                    )
                )

        # Shape
        shape = str(row["Shape"]).strip()
        if shape not in SHAPES:
            errors.append(
                UploadError(
                    file="microplastics_file",
                    row=excel_row,
                    column="Shape",
                    message=f"Shape 必须为 {sorted(SHAPES)} 之一",
                )
            )

        records.append(
            {
                "sample_id": sample_id,
                "size_um": size_um,
                "polymer_type": polymer_type,
                "color": color,
                "aspect_ratio": aspect_ratio,
                "roundness": roundness,
                "shape": shape,
            }
        )

    return records, errors


def save_site_and_records(
    db: Session,
    site_data: dict,
    records: list,
    *,
    title: str | None = None,
    doi: str | None = None,
    project_id: str | None = None,
    existing_accession: str | None = None,
) -> Tuple[int, int, str, int]:
    site = SamplingSite(**site_data)
    db.add(site)
    db.flush()

    accession, version = create_dataset_for_upload(
        db,
        site,
        title=title,
        doi=doi,
        project_id=project_id,
        existing_accession=existing_accession,
    )

    for r in records:
        rec = MicroplasticRecord(site_id=site.id, **r)
        db.add(rec)

    db.commit()
    db.refresh(site)
    return site.id, len(records), accession, version

