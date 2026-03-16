# Personalized Marketing API Demo

This demo project implements a simple REST API based on an OpenAPI contract.

Technologies used:

- FastAPI
- Python
- Postman for integration testing

## API functionality

Customers resource:

- POST /v1/customers – create customer
- GET /v1/customers/{id} – retrieve customer
- PUT /v1/customers/{id} – update customer

Business rule:
externalId must be unique.

## How to run the API

Install dependencies:

pip install -r requirements.txt

Run the server:

uvicorn main:app --reload

API will be available at:

http://127.0.0.1:8000

Interactive docs:

http://127.0.0.1:8000/docs

## Testing

Postman collection is included in the repository.

Test scenarios cover:

- successful customer creation
- duplicate externalId conflict
- validation errors
- retrieving existing customer
- retrieving non-existing customer
- updating customer
- update conflict on duplicate externalId
