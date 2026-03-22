"""从 MicroplasticRecord 聚合占比，写入 source=aggregated。"""

from __future__ import annotations

from collections import Counter
from typing import List

from sqlalchemy.orm import Session

from ..models import Dataset, MicroplasticRecord, SiteStatisticRow


def _size_bin(size_um: float) -> str:
    if size_um < 100:
        return "<100_um"
    if size_um < 500:
        return "100_500_um"
    if size_um < 1000:
        return "500_1000_um"
    return ">=1000_um"


def aggregate_statistics_for_dataset(
    db: Session,
    dataset: Dataset,
    *,
    force: bool = False,
) -> tuple[int, str]:
    """
    删除该数据集下已有 aggregated 行（若 force），按颗粒记录重算聚合物/形貌/粒径分箱占比。
    返回 (写入行数, 说明)。
    """
    site_id = dataset.site_id

    existing = (
        db.query(SiteStatisticRow)
        .filter(
            SiteStatisticRow.dataset_id == dataset.id,
            SiteStatisticRow.source == "aggregated",
        )
        .all()
    )
    if existing and not force:
        return 0, "已存在聚合统计，请使用 force=true 覆盖"

    if existing:
        for r in existing:
            db.delete(r)
        db.flush()

    records = db.query(MicroplasticRecord).filter(MicroplasticRecord.site_id == site_id).all()
    n = len(records)
    if n == 0:
        db.commit()
        return 0, "无微塑料原始记录，未写入聚合统计"

    poly = Counter(r.polymer_type for r in records)
    shape = Counter(r.shape for r in records)
    bins = Counter(_size_bin(r.size_um) for r in records)

    rows: List[SiteStatisticRow] = []
    for cat, cnt in poly.items():
        rows.append(
            SiteStatisticRow(
                dataset_id=dataset.id,
                metric_group="polymer_share",
                category=str(cat),
                value=cnt / n,
                unit="ratio",
                source="aggregated",
            )
        )
    for cat, cnt in shape.items():
        rows.append(
            SiteStatisticRow(
                dataset_id=dataset.id,
                metric_group="shape_share",
                category=str(cat),
                value=cnt / n,
                unit="ratio",
                source="aggregated",
            )
        )
    for cat, cnt in bins.items():
        rows.append(
            SiteStatisticRow(
                dataset_id=dataset.id,
                metric_group="size_bin_share",
                category=cat,
                value=cnt / n,
                unit="ratio",
                source="aggregated",
            )
        )

    for r in rows:
        db.add(r)
    db.commit()
    return len(rows), "ok"
