"""
url router — aggregates all view routers for api/v1
"""
import logging

from fastapi import APIRouter

from .views import (
    create_field_router,
    delete_field_router,
    get_field_router,
    list_fields_router,
    update_field_router,
)

logger = logging.getLogger(__name__)

router = APIRouter()
router.include_router(list_fields_router,   prefix="", tags=["fields"])
router.include_router(create_field_router,  prefix="", tags=["fields"])
router.include_router(get_field_router,     prefix="", tags=["fields"])
router.include_router(update_field_router,  prefix="", tags=["fields"])
router.include_router(delete_field_router,  prefix="", tags=["fields"])
