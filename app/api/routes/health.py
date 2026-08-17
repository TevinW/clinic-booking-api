from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["meta"])


@router.get("")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
