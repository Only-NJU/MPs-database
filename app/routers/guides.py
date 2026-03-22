"""指南文件元数据（文件置于 app/assets/guides/）。"""

from pathlib import Path

from fastapi import APIRouter

from ..config import BASE_DIR
from ..schemas import GuideItem, GuidesListResponse

router = APIRouter(prefix="/api", tags=["guides"])

GUIDES_DIR = Path(__file__).resolve().parent.parent / "assets" / "guides"


def _guide_items() -> list[GuideItem]:
    if not GUIDES_DIR.is_dir():
        return []
    items: list[GuideItem] = []
    for path in sorted(GUIDES_DIR.iterdir()):
        if not path.is_file():
            continue
        suf = path.suffix.lower()
        if suf == ".md":
            gtype = "markdown"
        elif suf == ".pdf":
            gtype = "pdf"
        else:
            continue
        gid = path.stem
        title = path.stem.replace("_", " ")
        items.append(
            GuideItem(
                id=gid,
                title=title,
                filename=path.name,
                type=gtype,
                url=f"/static/guides/{path.name}",
            )
        )
    return items


@router.get("/guides", response_model=GuidesListResponse)
def list_guides() -> GuidesListResponse:
    return GuidesListResponse(items=_guide_items())
