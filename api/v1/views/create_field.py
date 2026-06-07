"""
create field view
"""
import logging

from api.messages import SUCCESS_MESSAGE
from core.schemas.field import FieldCreate
from core.services.field_service import create_field
from core.utils.constants import SUCCESSFUL_RESPONSE
from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/fields/")
async def create_field_view(field_data: FieldCreate):
    field = create_field(field_data)
    return {
        "code": SUCCESSFUL_RESPONSE,
        "detail": SUCCESS_MESSAGE["field-created"],
        "data": jsonable_encoder(field),
    }
