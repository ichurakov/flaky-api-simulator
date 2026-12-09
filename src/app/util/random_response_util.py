from starlette.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from app.schema.random_result import RandomResult


class RandomResponseUtil:

    @staticmethod
    def create_json_response(random_result: RandomResult, api_version: int) -> JSONResponse:
        body = dict(random_result.model_dump() or {})
        body["API version"] = api_version
        return JSONResponse(
            status_code=random_result.status_code,
            content=jsonable_encoder(body),
        )
