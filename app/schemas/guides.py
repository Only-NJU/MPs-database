"""指南静态资源列表。"""

from typing import List, Literal, Optional

from pydantic import BaseModel


class GuideItem(BaseModel):
    id: str
    title: str
    filename: str
    type: Literal["pdf", "markdown"] = "markdown"
    url: str
    description: Optional[str] = None


class GuidesListResponse(BaseModel):
    items: List[GuideItem]
