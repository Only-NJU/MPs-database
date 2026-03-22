"""
固定模板 statistics_template_v1.csv：
- Site_Name：须与数据集中采样点名称一致
- 聚合物占比列（百分数 0–100，五列和应为 100）
- 形貌占比列（百分数 0–100，四列和应为 100）
"""

from __future__ import annotations

from typing import List, Tuple

import pandas as pd

from ..models import Dataset, SiteStatisticRow
from ..schemas import StatisticFact, StatisticsUploadError

STATISTICS_FILE_LABEL = "statistics_file"

# 表头顺序（下载模板用）
SITE_COL = "Site_Name"

POLYMER_COLUMNS = [
    ("Pct_PE", "PE"),
    ("Pct_PP", "PP"),
    ("Pct_PS", "PS"),
    ("Pct_PET", "PET"),
    ("Pct_Other", "Other"),
]

SHAPE_COLUMNS = [
    ("Pct_sphere", "sphere"),
    ("Pct_fiber", "fiber"),
    ("Pct_fragment", "fragment"),
    ("Pct_film", "film"),
]

STATISTICS_HEADER = [SITE_COL] + [c for c, _ in POLYMER_COLUMNS] + [c for c, _ in SHAPE_COLUMNS]

SUM_TOLERANCE = 1.0  # 百分数总和允许误差


def statistics_template_csv_content() -> str:
    return ",".join(STATISTICS_HEADER) + "\n"


def _read_csv(content: bytes, errors: List[StatisticsUploadError]) -> pd.DataFrame | None:
    try:
        return pd.read_csv(pd.io.common.BytesIO(content))
    except Exception as exc:
        errors.append(
            StatisticsUploadError(row=0, column="", message=f"无法读取 CSV: {exc}")
        )
        return None


def _validate_sum(values: List[float], label: str, row_excel: int, errors: List[StatisticsUploadError]) -> bool:
    s = sum(values)
    if abs(s - 100.0) > SUM_TOLERANCE:
        errors.append(
            StatisticsUploadError(
                row=row_excel,
                column=label,
                message=f"{label} 各列之和应为 100（当前为 {s:.2f}）",
            )
        )
        return False
    return True


def parse_statistics_csv(
    content: bytes,
    dataset: Dataset,
    site_name_expected: str,
) -> Tuple[List[SiteStatisticRow], List[StatisticsUploadError]]:
    errors: List[StatisticsUploadError] = []
    df = _read_csv(content, errors)
    if df is None:
        return [], errors

    missing = [c for c in STATISTICS_HEADER if c not in df.columns]
    if missing:
        errors.append(
            StatisticsUploadError(
                row=0,
                column=",".join(missing),
                message=f"缺少必需列: {missing}",
            )
        )
        return [], errors

    if df.shape[0] == 0:
        errors.append(
            StatisticsUploadError(row=0, column="", message="统计 CSV 必须至少有一行数据")
        )
        return [], errors

    if df.shape[0] > 1:
        errors.append(
            StatisticsUploadError(
                row=0,
                column="",
                message="当前版本仅支持单行统计（一个采样点）；请只保留一行数据",
            )
        )
        return [], errors

    row = df.iloc[0]
    excel_row = 2
    sn = str(row[SITE_COL]).strip()
    if not sn:
        errors.append(
            StatisticsUploadError(row=excel_row, column=SITE_COL, message="Site_Name 不能为空")
        )
    elif sn != site_name_expected:
        errors.append(
            StatisticsUploadError(
                row=excel_row,
                column=SITE_COL,
                message=f"Site_Name 必须与数据集中的采样点一致: 期望 {site_name_expected!r}，实际 {sn!r}",
            )
        )

    polymer_vals: List[float] = []
    for col, _ in POLYMER_COLUMNS:
        try:
            v = float(row[col])
            if v < 0 or v > 100:
                raise ValueError
            polymer_vals.append(v)
        except Exception:
            errors.append(
                StatisticsUploadError(
                    row=excel_row,
                    column=col,
                    message=f"{col} 必须为 0~100 的数值",
                )
            )

    shape_vals: List[float] = []
    for col, _ in SHAPE_COLUMNS:
        try:
            v = float(row[col])
            if v < 0 or v > 100:
                raise ValueError
            shape_vals.append(v)
        except Exception:
            errors.append(
                StatisticsUploadError(
                    row=excel_row,
                    column=col,
                    message=f"{col} 必须为 0~100 的数值",
                )
            )

    if len(polymer_vals) == len(POLYMER_COLUMNS):
        _validate_sum(polymer_vals, "聚合物占比", excel_row, errors)
    if len(shape_vals) == len(SHAPE_COLUMNS):
        _validate_sum(shape_vals, "形貌占比", excel_row, errors)

    if errors:
        return [], errors

    rows: List[SiteStatisticRow] = []
    for (_, cat), pv in zip(POLYMER_COLUMNS, polymer_vals):
        rows.append(
            SiteStatisticRow(
                dataset_id=dataset.id,
                metric_group="polymer_share",
                category=cat,
                value=pv / 100.0,
                unit="ratio",
                source="uploaded",
            )
        )
    for (_, cat), sv in zip(SHAPE_COLUMNS, shape_vals):
        rows.append(
            SiteStatisticRow(
                dataset_id=dataset.id,
                metric_group="shape_share",
                category=cat,
                value=sv / 100.0,
                unit="ratio",
                source="uploaded",
            )
        )

    return rows, errors


def facts_from_rows(rows: List[SiteStatisticRow]) -> List[StatisticFact]:
    out: List[StatisticFact] = []
    for r in rows:
        val = r.value
        unit = r.unit
        if unit == "ratio":
            display_val = val * 100.0
            display_unit = "percent"
        else:
            display_val = val
            display_unit = unit
        out.append(
            StatisticFact(
                metric_group=r.metric_group,
                category=r.category,
                value=display_val,
                unit=display_unit,
                source=r.source,
            )
        )
    return out
