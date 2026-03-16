from datetime import datetime, timezone
from typing import Any, Dict, Optional
from uuid import UUID, uuid4

from fastapi import FastAPI, Path
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, model_validator

app = FastAPI(
    title="Personalized Marketing API (Demo)",
    version="1.0.0",
)


# =========================
# Models
# =========================

class ErrorDetail(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str


class ErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error: ErrorDetail


class CreateCustomerRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    externalId: str = Field(min_length=3)
    fullName: Optional[str] = None
    attributes: Dict[str, Any] = Field(default_factory=dict)


class UpdateCustomerRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    externalId: Optional[str] = Field(default=None, min_length=3)
    fullName: Optional[str] = None
    attributes: Optional[Dict[str, Any]] = None

    @model_validator(mode="after")
    def validate_at_least_one_field(self):
        if self.externalId is None and self.fullName is None and self.attributes is None:
            raise ValueError("At least one field must be provided")
        return self


class CustomerResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: UUID
    externalId: str
    fullName: Optional[str] = None
    attributes: Dict[str, Any]
    createdAt: datetime
    updatedAt: datetime


# =========================
# In-memory storage
# =========================

customers_by_id: dict[str, dict] = {}
customers_by_external_id: dict[str, str] = {}


# =========================
# Error handlers
# =========================

@app.exception_handler(RequestValidationError)
def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "message": "Validation error"
            }
        },
    )


# =========================
# Helpers
# =========================

def error_response(status_code: int, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "message": message
            }
        },
    )


# =========================
# Endpoints
# =========================

@app.post(
    "/v1/customers",
    response_model=CustomerResponse,
    status_code=201,
    responses={
        400: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def create_customer(payload: CreateCustomerRequest):
    if payload.externalId in customers_by_external_id:
        return error_response(409, "Customer already exists")

    now = datetime.now(timezone.utc)
    customer_id = str(uuid4())

    customer = {
        "id": customer_id,
        "externalId": payload.externalId,
        "fullName": payload.fullName,
        "attributes": payload.attributes,
        "createdAt": now,
        "updatedAt": now,
    }

    customers_by_id[customer_id] = customer
    customers_by_external_id[payload.externalId] = customer_id

    return customer


@app.get(
    "/v1/customers/{id}",
    response_model=CustomerResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
def get_customer(id: UUID = Path(...)):
    customer = customers_by_id.get(str(id))

    if not customer:
        return error_response(404, "Customer not found")

    return customer


@app.put(
    "/v1/customers/{id}",
    response_model=CustomerResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        409: {"model": ErrorResponse},
    },
)
def update_customer(id: UUID, payload: UpdateCustomerRequest):
    customer_id = str(id)
    customer = customers_by_id.get(customer_id)

    if not customer:
        return error_response(404, "Customer not found")

    # externalId update with uniqueness check
    if payload.externalId is not None and payload.externalId != customer["externalId"]:
        if payload.externalId in customers_by_external_id:
            return error_response(409, "Customer already exists")

        old_external_id = customer["externalId"]
        del customers_by_external_id[old_external_id]
        customers_by_external_id[payload.externalId] = customer_id
        customer["externalId"] = payload.externalId

    if payload.fullName is not None:
        customer["fullName"] = payload.fullName

    if payload.attributes is not None:
        customer["attributes"] = payload.attributes

    customer["updatedAt"] = datetime.now(timezone.utc)

    return customer