"""
get single field view
"""
import logging

from api.messages import SUCCESS_MESSAGE
from core.services.field_service import get_field_with_children
from core.utils.constants import SUCCESSFUL_RESPONSE
from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/fields/{field_id}")
async def get_field_view(field_id: int):
    field_tree = get_field_with_children(field_id)
    return {
        "code": SUCCESSFUL_RESPONSE,
        "detail": SUCCESS_MESSAGE["field-fetched"],
        "data": jsonable_encoder(field_tree),
    }
