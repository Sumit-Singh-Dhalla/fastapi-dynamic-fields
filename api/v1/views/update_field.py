"""
update field view
"""
import logging

from api.messages import SUCCESS_MESSAGE
from core.schemas.field import FieldResponse, FieldUpdate
from core.services.field_service import update_field
from core.utils.constants import SUCCESSFUL_RESPONSE
from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder

router = APIRouter()
logger = logging.getLogger(__name__)


@router.put("/fields/{field_id}")
async def update_field_view(field_id: int, field_data: FieldUpdate):
    field = update_field(field_id, field_data)
    return {
        "code": SUCCESSFUL_RESPONSE,
        "detail": SUCCESS_MESSAGE["field-updated"],
        "data": jsonable_encoder(FieldResponse.model_validate(field)),
    }
