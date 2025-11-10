from fastapi import FastAPI, Depends, HTTPException, status
from contextlib import asynccontextmanager
from singleton_controller import SingletonController
from pydantic import BaseModel
from http import HTTPStatus
from starlette.responses import Response
import json
from langfuse.decorators import observe


@asynccontextmanager
@observe
async def lifespan(app: FastAPI):
    print("FastAPi starting...")
    await SingletonController.async_initialized()
    print("lifespan initialized")
    yield
    print("FastAPi closing...")
    await SingletonController.cleanup()

app = FastAPI(lifespan=lifespan)


class InputSchema(BaseModel):
    """define the input schema for Agent"""
    id: str
    query: str


@observe
async def get_controller():
    """获取控制器实例依赖"""
    if not SingletonController.is_initialized():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="系统未就绪，请稍后重试"
        )
    return SingletonController.get_instance()


@app.get("/")
async def root():
    return {"message": "Please check the doc to view what api you can use."}


@app.post("/query", dependencies=[])
async def handleQuery(data: InputSchema, controller=Depends(get_controller)) -> Response:
    try:
        print(f"received query :{ data}")
        content = await controller.process(data.query)
        print(f"response from agent {content}")
        return Response(
            content=json.dumps(content),
            status_code=HTTPStatus.ACCEPTED,
        )
    except Exception as e:
        print(f"Error processing query: {e}")
    finally:
        return Response(
            content=content,
            status_code=HTTPStatus.ACCEPTED,
        )
# app.include_router(router)
# print(router.routes)
