"""
list fields views — flat list and nested tree
"""
import logging

from api.messages import SUCCESS_MESSAGE
from core.schemas.field import FieldResponse, FieldTree
from core.services.field_service import get_all_fields_flat, get_fields_tree
from core.utils.constants import SUCCESSFUL_RESPONSE
from fastapi import APIRouter
from fastapi.encoders import jsonable_encoder

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/fields/tree")
async def get_fields_tree_view():
    tree = get_fields_tree()
    return {
        "code": SUCCESSFUL_RESPONSE,
        "detail": SUCCESS_MESSAGE["tree-fetched"],
        "data": jsonable_encoder(tree),
    }


@router.get("/fields/")
async def list_fields_view():
    fields = get_all_fields_flat()
    data = [FieldResponse.model_validate(f).model_dump() for f in fields]
    return {
        "code": SUCCESSFUL_RESPONSE,
        "detail": SUCCESS_MESSAGE["fields-fetched"],
        "data": data,
    }
