"""
delete field view
"""
import logging

from api.messages import SUCCESS_MESSAGE
from core.services.field_service import delete_field
from core.utils.constants import SUCCESSFUL_RESPONSE
from fastapi import APIRouter

router = APIRouter()
logger = logging.getLogger(__name__)


@router.delete("/fields/{field_id}")
async def delete_field_view(field_id: int):
    field_name = delete_field(field_id)
    return {
        "code": SUCCESSFUL_RESPONSE,
        "detail": SUCCESS_MESSAGE["field-deleted"],
        "data": {"name": field_name},
    }
