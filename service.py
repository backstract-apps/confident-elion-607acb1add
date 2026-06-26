from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_documents(
    request: Request,
    db: Session,
):

    query = db.query(models.Documents)

    documents_all = query.all()
    documents_all = (
        [new_data.to_dict() for new_data in documents_all]
        if documents_all
        else documents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_all": documents_all},
    }
    return res


async def get_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Documents)
    query = query.filter(and_(models.Documents.id == id))

    documents_one = query.first()

    documents_one = (
        (
            documents_one.to_dict()
            if hasattr(documents_one, "to_dict")
            else vars(documents_one)
        )
        if documents_one
        else documents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_one": documents_one},
    }
    return res


async def post_documents(
    request: Request,
    db: Session,
    raw_data: schemas.PostDocuments,
):
    vendor_profile_id: Union[int, float] = raw_data.vendor_profile_id
    document_type: str = raw_data.document_type
    file_url: str = raw_data.file_url
    file_name: str = raw_data.file_name
    file_size: Union[int, float] = raw_data.file_size
    verification_status: str = raw_data.verification_status
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)
    verified_at_dt: str = convert_to_datetime(raw_data.verified_at_dt)

    record_to_be_added = {
        "file_url": file_url,
        "file_name": file_name,
        "file_size": file_size,
        "document_type": document_type,
        "uploaded_at_dt": uploaded_at_dt,
        "verified_at_dt": verified_at_dt,
        "vendor_profile_id": vendor_profile_id,
        "verification_status": verification_status,
    }
    new_documents = models.Documents(**record_to_be_added)
    db.add(new_documents)
    db.commit()
    db.refresh(new_documents)
    documents_inserted_record = new_documents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_inserted_record": documents_inserted_record},
    }
    return res


async def put_documents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDocumentsId,
):
    id: str = raw_data.id
    vendor_profile_id: Union[int, float] = raw_data.vendor_profile_id
    document_type: str = raw_data.document_type
    file_url: str = raw_data.file_url
    file_name: str = raw_data.file_name
    file_size: Union[int, float] = raw_data.file_size
    verification_status: str = raw_data.verification_status
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)
    verified_at_dt: str = convert_to_datetime(raw_data.verified_at_dt)

    query = db.query(models.Documents)
    query = query.filter(and_(models.Documents.id == id))
    documents_edited_record = query.first()

    if documents_edited_record:
        for key, value in {
            "id": id,
            "file_url": file_url,
            "file_name": file_name,
            "file_size": file_size,
            "document_type": document_type,
            "uploaded_at_dt": uploaded_at_dt,
            "verified_at_dt": verified_at_dt,
            "vendor_profile_id": vendor_profile_id,
            "verification_status": verification_status,
        }.items():
            setattr(documents_edited_record, key, value)

        db.commit()

        db.refresh(documents_edited_record)

        documents_edited_record = (
            documents_edited_record.to_dict()
            if hasattr(documents_edited_record, "to_dict")
            else vars(documents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_edited_record": documents_edited_record},
    }
    return res


async def delete_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Documents)
    query = query.filter(and_(models.Documents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        documents_deleted = record_to_delete.to_dict()
    else:
        documents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"documents_deleted": documents_deleted},
    }
    return res


async def get_subscriptions(
    request: Request,
    db: Session,
):

    query = db.query(models.Subscriptions)

    subscriptions_all = query.all()
    subscriptions_all = (
        [new_data.to_dict() for new_data in subscriptions_all]
        if subscriptions_all
        else subscriptions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_all": subscriptions_all},
    }
    return res


async def get_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    subscriptions_one = query.first()

    subscriptions_one = (
        (
            subscriptions_one.to_dict()
            if hasattr(subscriptions_one, "to_dict")
            else vars(subscriptions_one)
        )
        if subscriptions_one
        else subscriptions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_one": subscriptions_one},
    }
    return res


async def post_subscriptions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSubscriptions,
):
    user_id: Union[int, float] = raw_data.user_id
    tier: str = raw_data.tier
    status: str = raw_data.status
    billing_cycle: str = raw_data.billing_cycle
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    renewal_date_dt: str = convert_to_datetime(raw_data.renewal_date_dt)
    amount: float = raw_data.amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tier": tier,
        "amount": amount,
        "status": status,
        "user_id": user_id,
        "billing_cycle": billing_cycle,
        "created_at_dt": created_at_dt,
        "start_date_dt": start_date_dt,
        "updated_at_dt": updated_at_dt,
        "renewal_date_dt": renewal_date_dt,
    }
    new_subscriptions = models.Subscriptions(**record_to_be_added)
    db.add(new_subscriptions)
    db.commit()
    db.refresh(new_subscriptions)
    subscriptions_inserted_record = new_subscriptions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_inserted_record": subscriptions_inserted_record},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_subscriptions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSubscriptionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    tier: str = raw_data.tier
    status: str = raw_data.status
    billing_cycle: str = raw_data.billing_cycle
    start_date_dt: str = convert_to_datetime(raw_data.start_date_dt)
    renewal_date_dt: str = convert_to_datetime(raw_data.renewal_date_dt)
    amount: float = raw_data.amount
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))
    subscriptions_edited_record = query.first()

    if subscriptions_edited_record:
        for key, value in {
            "id": id,
            "tier": tier,
            "amount": amount,
            "status": status,
            "user_id": user_id,
            "billing_cycle": billing_cycle,
            "created_at_dt": created_at_dt,
            "start_date_dt": start_date_dt,
            "updated_at_dt": updated_at_dt,
            "renewal_date_dt": renewal_date_dt,
        }.items():
            setattr(subscriptions_edited_record, key, value)

        db.commit()

        db.refresh(subscriptions_edited_record)

        subscriptions_edited_record = (
            subscriptions_edited_record.to_dict()
            if hasattr(subscriptions_edited_record, "to_dict")
            else vars(subscriptions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_edited_record": subscriptions_edited_record},
    }
    return res


async def delete_subscriptions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Subscriptions)
    query = query.filter(and_(models.Subscriptions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        subscriptions_deleted = record_to_delete.to_dict()
    else:
        subscriptions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"subscriptions_deleted": subscriptions_deleted},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_products(
    request: Request,
    db: Session,
):

    query = db.query(models.Products)

    products_all = query.all()
    products_all = (
        [new_data.to_dict() for new_data in products_all]
        if products_all
        else products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_all": products_all},
    }
    return res


async def get_sales_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.SalesOrders)

    sales_orders_all = query.all()
    sales_orders_all = (
        [new_data.to_dict() for new_data in sales_orders_all]
        if sales_orders_all
        else sales_orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_orders_all": sales_orders_all},
    }
    return res


async def get_sales_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SalesOrders)
    query = query.filter(and_(models.SalesOrders.id == id))

    sales_orders_one = query.first()

    sales_orders_one = (
        (
            sales_orders_one.to_dict()
            if hasattr(sales_orders_one, "to_dict")
            else vars(sales_orders_one)
        )
        if sales_orders_one
        else sales_orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_orders_one": sales_orders_one},
    }
    return res


async def get_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    products_one = query.first()

    products_one = (
        (
            products_one.to_dict()
            if hasattr(products_one, "to_dict")
            else vars(products_one)
        )
        if products_one
        else products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_one": products_one},
    }
    return res


async def post_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostProducts,
):
    store_id: Union[int, float] = raw_data.store_id
    product_name: str = raw_data.product_name
    description: str = raw_data.description
    price_cents: Union[int, float] = raw_data.price_cents
    inventory_count: Union[int, float] = raw_data.inventory_count
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "store_id": store_id,
        "is_active": is_active,
        "description": description,
        "price_cents": price_cents,
        "product_name": product_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "inventory_count": inventory_count,
    }
    new_products = models.Products(**record_to_be_added)
    db.add(new_products)
    db.commit()
    db.refresh(new_products)
    products_inserted_record = new_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_inserted_record": products_inserted_record},
    }
    return res


async def put_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductsId,
):
    id: str = raw_data.id
    store_id: Union[int, float] = raw_data.store_id
    product_name: str = raw_data.product_name
    description: str = raw_data.description
    price_cents: Union[int, float] = raw_data.price_cents
    inventory_count: Union[int, float] = raw_data.inventory_count
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))
    products_edited_record = query.first()

    if products_edited_record:
        for key, value in {
            "id": id,
            "store_id": store_id,
            "is_active": is_active,
            "description": description,
            "price_cents": price_cents,
            "product_name": product_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "inventory_count": inventory_count,
        }.items():
            setattr(products_edited_record, key, value)

        db.commit()

        db.refresh(products_edited_record)

        products_edited_record = (
            products_edited_record.to_dict()
            if hasattr(products_edited_record, "to_dict")
            else vars(products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_edited_record": products_edited_record},
    }
    return res


async def delete_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Products)
    query = query.filter(and_(models.Products.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        products_deleted = record_to_delete.to_dict()
    else:
        products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"products_deleted": products_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJrYXVyOTcwNTJAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiZmJjZDgyOTU3NjVmNDI4Yjk5NTNmZTU3YjYxZTNjYzIiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiU2ltcmFuS2F1ciIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MzA3NjIzMywgImV4cGlyeV90aW1lIjogMTc4MzA3NjIzM30yT5VhxFqCDp-6HE4mq2AbNOCUBJK23-qYZOLOE37_Frn0P9a5sdU1Jbn0ft1i7yoah1NDTGMXwzc5sZec9T4D",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_549d2c812eeb49b3bc5fe63bd9ba9d99",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_sales_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostSalesOrders,
):
    store_id: Union[int, float] = raw_data.store_id
    customer_email: str = raw_data.customer_email
    total_cents: Union[int, float] = raw_data.total_cents
    order_status: str = raw_data.order_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "store_id": store_id,
        "total_cents": total_cents,
        "order_status": order_status,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "customer_email": customer_email,
    }
    new_sales_orders = models.SalesOrders(**record_to_be_added)
    db.add(new_sales_orders)
    db.commit()
    db.refresh(new_sales_orders)
    sales_orders_inserted_record = new_sales_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_orders_inserted_record": sales_orders_inserted_record},
    }
    return res


async def put_sales_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSalesOrdersId,
):
    id: str = raw_data.id
    store_id: Union[int, float] = raw_data.store_id
    customer_email: str = raw_data.customer_email
    total_cents: Union[int, float] = raw_data.total_cents
    order_status: str = raw_data.order_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SalesOrders)
    query = query.filter(and_(models.SalesOrders.id == id))
    sales_orders_edited_record = query.first()

    if sales_orders_edited_record:
        for key, value in {
            "id": id,
            "store_id": store_id,
            "total_cents": total_cents,
            "order_status": order_status,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "customer_email": customer_email,
        }.items():
            setattr(sales_orders_edited_record, key, value)

        db.commit()

        db.refresh(sales_orders_edited_record)

        sales_orders_edited_record = (
            sales_orders_edited_record.to_dict()
            if hasattr(sales_orders_edited_record, "to_dict")
            else vars(sales_orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_orders_edited_record": sales_orders_edited_record},
    }
    return res


async def delete_sales_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SalesOrders)
    query = query.filter(and_(models.SalesOrders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sales_orders_deleted = record_to_delete.to_dict()
    else:
        sales_orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sales_orders_deleted": sales_orders_deleted},
    }
    return res


async def get_stores(
    request: Request,
    db: Session,
):

    query = db.query(models.Stores)

    stores_all = query.all()
    stores_all = (
        [new_data.to_dict() for new_data in stores_all] if stores_all else stores_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stores_all": stores_all},
    }
    return res


async def get_vendor_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.VendorProfiles)

    vendor_profiles_all = query.all()
    vendor_profiles_all = (
        [new_data.to_dict() for new_data in vendor_profiles_all]
        if vendor_profiles_all
        else vendor_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vendor_profiles_all": vendor_profiles_all},
    }
    return res


async def get_vendor_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VendorProfiles)
    query = query.filter(and_(models.VendorProfiles.id == id))

    vendor_profiles_one = query.first()

    vendor_profiles_one = (
        (
            vendor_profiles_one.to_dict()
            if hasattr(vendor_profiles_one, "to_dict")
            else vars(vendor_profiles_one)
        )
        if vendor_profiles_one
        else vendor_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vendor_profiles_one": vendor_profiles_one},
    }
    return res


async def post_vendor_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostVendorProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    business_name: str = raw_data.business_name
    business_type: str = raw_data.business_type
    tax_id: str = raw_data.tax_id
    business_address: str = raw_data.business_address
    contact_name: str = raw_data.contact_name
    phone_number: str = raw_data.phone_number
    approval_status: str = raw_data.approval_status
    rejection_reason: str = raw_data.rejection_reason
    registration_step: Union[int, float] = raw_data.registration_step
    registration_complete: Union[int, float] = raw_data.registration_complete
    approved_at_dt: str = convert_to_datetime(raw_data.approved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "tax_id": tax_id,
        "user_id": user_id,
        "contact_name": contact_name,
        "phone_number": phone_number,
        "business_name": business_name,
        "business_type": business_type,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "approved_at_dt": approved_at_dt,
        "approval_status": approval_status,
        "business_address": business_address,
        "rejection_reason": rejection_reason,
        "registration_step": registration_step,
        "registration_complete": registration_complete,
    }
    new_vendor_profiles = models.VendorProfiles(**record_to_be_added)
    db.add(new_vendor_profiles)
    db.commit()
    db.refresh(new_vendor_profiles)
    vendor_profiles_inserted_record = new_vendor_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vendor_profiles_inserted_record": vendor_profiles_inserted_record},
    }
    return res


async def put_vendor_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVendorProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    business_name: str = raw_data.business_name
    business_type: str = raw_data.business_type
    tax_id: str = raw_data.tax_id
    business_address: str = raw_data.business_address
    contact_name: str = raw_data.contact_name
    phone_number: str = raw_data.phone_number
    approval_status: str = raw_data.approval_status
    rejection_reason: str = raw_data.rejection_reason
    registration_step: Union[int, float] = raw_data.registration_step
    registration_complete: Union[int, float] = raw_data.registration_complete
    approved_at_dt: str = convert_to_datetime(raw_data.approved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.VendorProfiles)
    query = query.filter(and_(models.VendorProfiles.id == id))
    vendor_profiles_edited_record = query.first()

    if vendor_profiles_edited_record:
        for key, value in {
            "id": id,
            "tax_id": tax_id,
            "user_id": user_id,
            "contact_name": contact_name,
            "phone_number": phone_number,
            "business_name": business_name,
            "business_type": business_type,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "approved_at_dt": approved_at_dt,
            "approval_status": approval_status,
            "business_address": business_address,
            "rejection_reason": rejection_reason,
            "registration_step": registration_step,
            "registration_complete": registration_complete,
        }.items():
            setattr(vendor_profiles_edited_record, key, value)

        db.commit()

        db.refresh(vendor_profiles_edited_record)

        vendor_profiles_edited_record = (
            vendor_profiles_edited_record.to_dict()
            if hasattr(vendor_profiles_edited_record, "to_dict")
            else vars(vendor_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vendor_profiles_edited_record": vendor_profiles_edited_record},
    }
    return res


async def delete_vendor_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VendorProfiles)
    query = query.filter(and_(models.VendorProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        vendor_profiles_deleted = record_to_delete.to_dict()
    else:
        vendor_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vendor_profiles_deleted": vendor_profiles_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """N3xXZlxRCE2yBugArTSwfdD3Jk5zGpvM1E1z66F-wvU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_stores_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Stores)
    query = query.filter(and_(models.Stores.id == id))

    stores_one = query.first()

    stores_one = (
        (stores_one.to_dict() if hasattr(stores_one, "to_dict") else vars(stores_one))
        if stores_one
        else stores_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stores_one": stores_one},
    }
    return res


async def post_stores(
    request: Request,
    db: Session,
    raw_data: schemas.PostStores,
):
    user_id: Union[int, float] = raw_data.user_id
    store_name: str = raw_data.store_name
    subdomain: str = raw_data.subdomain
    category: str = raw_data.category
    logo_url: str = raw_data.logo_url
    banner_color: str = raw_data.banner_color
    is_live: Union[int, float] = raw_data.is_live
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "is_live": is_live,
        "user_id": user_id,
        "category": category,
        "logo_url": logo_url,
        "subdomain": subdomain,
        "store_name": store_name,
        "banner_color": banner_color,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_stores = models.Stores(**record_to_be_added)
    db.add(new_stores)
    db.commit()
    db.refresh(new_stores)
    stores_inserted_record = new_stores.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stores_inserted_record": stores_inserted_record},
    }
    return res


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def put_stores_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStoresId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    store_name: str = raw_data.store_name
    subdomain: str = raw_data.subdomain
    category: str = raw_data.category
    logo_url: str = raw_data.logo_url
    banner_color: str = raw_data.banner_color
    is_live: Union[int, float] = raw_data.is_live
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Stores)
    query = query.filter(and_(models.Stores.id == id))
    stores_edited_record = query.first()

    if stores_edited_record:
        for key, value in {
            "id": id,
            "is_live": is_live,
            "user_id": user_id,
            "category": category,
            "logo_url": logo_url,
            "subdomain": subdomain,
            "store_name": store_name,
            "banner_color": banner_color,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(stores_edited_record, key, value)

        db.commit()

        db.refresh(stores_edited_record)

        stores_edited_record = (
            stores_edited_record.to_dict()
            if hasattr(stores_edited_record, "to_dict")
            else vars(stores_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stores_edited_record": stores_edited_record},
    }
    return res


async def get_admin_accounts(
    request: Request,
    db: Session,
):

    query = db.query(models.AdminAccounts)

    admin_accounts_all = query.all()
    admin_accounts_all = (
        [new_data.to_dict() for new_data in admin_accounts_all]
        if admin_accounts_all
        else admin_accounts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_accounts_all": admin_accounts_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    message: str = raw_data.message
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    message: str = raw_data.message
    notification_type: str = raw_data.notification_type
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_admin_accounts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminAccounts)
    query = query.filter(and_(models.AdminAccounts.id == id))

    admin_accounts_one = query.first()

    admin_accounts_one = (
        (
            admin_accounts_one.to_dict()
            if hasattr(admin_accounts_one, "to_dict")
            else vars(admin_accounts_one)
        )
        if admin_accounts_one
        else admin_accounts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_accounts_one": admin_accounts_one},
    }
    return res


async def post_admin_accounts(
    request: Request,
    db: Session,
    raw_data: schemas.PostAdminAccounts,
):
    email: str = raw_data.email
    password: str = raw_data.password
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "role": role,
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_admin_accounts = models.AdminAccounts(**record_to_be_added)
    db.add(new_admin_accounts)
    db.commit()
    db.refresh(new_admin_accounts)
    admin_accounts_inserted_record = new_admin_accounts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_accounts_inserted_record": admin_accounts_inserted_record},
    }
    return res


async def put_admin_accounts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAdminAccountsId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.AdminAccounts)
    query = query.filter(and_(models.AdminAccounts.id == id))
    admin_accounts_edited_record = query.first()

    if admin_accounts_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(admin_accounts_edited_record, key, value)

        db.commit()

        db.refresh(admin_accounts_edited_record)

        admin_accounts_edited_record = (
            admin_accounts_edited_record.to_dict()
            if hasattr(admin_accounts_edited_record, "to_dict")
            else vars(admin_accounts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_accounts_edited_record": admin_accounts_edited_record},
    }
    return res


async def delete_admin_accounts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AdminAccounts)
    query = query.filter(and_(models.AdminAccounts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        admin_accounts_deleted = record_to_delete.to_dict()
    else:
        admin_accounts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"admin_accounts_deleted": admin_accounts_deleted},
    }
    return res


async def delete_stores_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Stores)
    query = query.filter(and_(models.Stores.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stores_deleted = record_to_delete.to_dict()
    else:
        stores_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stores_deleted": stores_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """N3xXZlxRCE2yBugArTSwfdD3Jk5zGpvM1E1z66F-wvU="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """N3xXZlxRCE2yBugArTSwfdD3Jk5zGpvM1E1z66F-wvU=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
