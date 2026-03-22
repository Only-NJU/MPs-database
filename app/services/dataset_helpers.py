"""按 accession / version 解析 Dataset。"""

from typing import Optional, Tuple

from sqlalchemy.orm import Session, joinedload

from ..models import Dataset


def get_dataset(
    db: Session,
    accession: str,
    version: Optional[int] = None,
) -> Optional[Dataset]:
    """
    若 version 为 None，取该 accession 下最大 version。
    """
    q = db.query(Dataset).options(joinedload(Dataset.site)).filter(Dataset.dataset_accession == accession)
    if version is not None:
        return q.filter(Dataset.version == version).one_or_none()
    return q.order_by(Dataset.version.desc()).first()


def require_dataset(
    db: Session,
    accession: str,
    version: Optional[int] = None,
) -> Tuple[Dataset, Optional[str]]:
    """
    返回 (Dataset, None) 或 (None, error_message)。
    """
    ds = get_dataset(db, accession, version)
    if ds is None:
        return None, f"未找到数据集: {accession}" + ("" if version is None else f" v{version}")
    return ds, None
