from fastapi import APIRouter

index_router = APIRouter()

@index_router.get("/")
def root() -> dict[str, str]:
    return {"message": "Welcome to the Random FastAPI Server!"}
