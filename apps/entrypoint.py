import json
from http import HTTPStatus

from fastapi import APIRouter
from pydantic import BaseModel
from starlette.responses import Response
from agent import process

router = APIRouter()


class InputSchema(BaseModel):
    """define the input schema for Agent"""
    id: str
    query: str


@router.post("/", dependencies=[])
async def handleQuery(data: InputSchema) -> Response:
    print(f"received query :{ data}")
    content = await process(data.query)
    print(f"response from agent {content}")
    return Response(
        content=json.dumps(content),
        status_code=HTTPStatus.ACCEPTED,
    )
