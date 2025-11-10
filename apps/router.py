from fastapi import APIRouter
import apps.entrypoint as entrypoint

router = APIRouter()

router.include_router(entrypoint.router, prefix="/query", tags=["querys"])
