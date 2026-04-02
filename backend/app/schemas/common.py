from pydantic import BaseModel


class ApiResponse(BaseModel):
    code: int = 0
    message: str = "ok"
    data: object | None = None


class PaginationResponse(BaseModel):
    items: list
    page: int
    page_size: int
    total: int
