from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import relationship

from .database import Base


class SamplingSite(Base):
    __tablename__ = "sampling_site"

    id = Column(Integer, primary_key=True, index=True)
    site_name = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    sampling_time = Column(DateTime, nullable=False)
    matrix_type = Column(String, nullable=False)
    sampling_volume_l = Column(Float, nullable=True)
    sampling_area_m2 = Column(Float, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    records = relationship("MicroplasticRecord", back_populates="site", cascade="all, delete-orphan")
    datasets = relationship("Dataset", back_populates="site", cascade="all, delete-orphan")


class Dataset(Base):
    """
    数据集实体，负责:
    - 提供类似 NCBI accession 的 dataset_accession (如 MPD000001)
    - 管理版本号 version (从 1 开始递增)
    - 关联具体采样点与记录
    """

    __tablename__ = "dataset"
    __table_args__ = (UniqueConstraint("dataset_accession", "version", name="uq_dataset_accession_version"),)

    id = Column(Integer, primary_key=True, index=True)
    dataset_accession = Column(String, nullable=False, index=True)
    version = Column(Integer, nullable=False, default=1)

    title = Column(String, nullable=True)
    doi = Column(String, nullable=True)
    project_id = Column(String, nullable=True)

    site_id = Column(Integer, ForeignKey("sampling_site.id"), nullable=False)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    site = relationship("SamplingSite", back_populates="datasets")
    statistic_rows = relationship("SiteStatisticRow", back_populates="dataset", cascade="all, delete-orphan")
    llm_evaluations = relationship("LLMEvaluation", back_populates="dataset", cascade="all, delete-orphan")


class MicroplasticRecord(Base):
    __tablename__ = "microplastic_record"

    id = Column(Integer, primary_key=True, index=True)
    site_id = Column(Integer, ForeignKey("sampling_site.id"), nullable=False)

    sample_id = Column(String, nullable=False)
    size_um = Column(Float, nullable=False)
    polymer_type = Column(String, nullable=False)
    color = Column(String, nullable=True)
    aspect_ratio = Column(Float, nullable=True)
    roundness = Column(Float, nullable=True)
    shape = Column(String, nullable=False)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    site = relationship("SamplingSite", back_populates="records")


class SiteStatisticRow(Base):
    """
    规范化长表：同一 dataset 下可有多行（多 metric_group/category）。
    value 统一存 0~1 ratio；展示时转 percent。
    """

    __tablename__ = "site_statistic_row"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("dataset.id"), nullable=False, index=True)

    metric_group = Column(String, nullable=False, index=True)
    category = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=False, default="ratio")
    source = Column(String, nullable=False, index=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    dataset = relationship("Dataset", back_populates="statistic_rows")


class LLMEvaluation(Base):
    """LLM 评价一次调用的结果（多模式结果打在 result_json 内）。"""

    __tablename__ = "llm_evaluation"

    id = Column(Integer, primary_key=True, index=True)
    dataset_id = Column(Integer, ForeignKey("dataset.id"), nullable=False, index=True)

    model = Column(String, nullable=False)
    prompt_version = Column(String, nullable=False, default="1")
    input_summary = Column(Text, nullable=False)
    result_json = Column(Text, nullable=False)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    dataset = relationship("Dataset", back_populates="llm_evaluations")
