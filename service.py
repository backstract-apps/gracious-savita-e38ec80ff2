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


async def get_chat_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.ChatMessages)

    chat_messages_all = query.all()
    chat_messages_all = (
        [new_data.to_dict() for new_data in chat_messages_all]
        if chat_messages_all
        else chat_messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_all": chat_messages_all},
    }
    return res


async def get_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    chat_messages_one = query.first()

    chat_messages_one = (
        (
            chat_messages_one.to_dict()
            if hasattr(chat_messages_one, "to_dict")
            else vars(chat_messages_one)
        )
        if chat_messages_one
        else chat_messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_one": chat_messages_one},
    }
    return res


async def post_chat_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostChatMessages,
):
    request_id: Union[int, float] = raw_data.request_id
    sender_id: Union[int, float] = raw_data.sender_id
    message_content: str = raw_data.message_content
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    record_to_be_added = {
        "is_read": is_read,
        "sender_id": sender_id,
        "request_id": request_id,
        "sent_at_dt": sent_at_dt,
        "message_content": message_content,
    }
    new_chat_messages = models.ChatMessages(**record_to_be_added)
    db.add(new_chat_messages)
    db.commit()
    db.refresh(new_chat_messages)
    chat_messages_inserted_record = new_chat_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_inserted_record": chat_messages_inserted_record},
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


async def get_payments(
    request: Request,
    db: Session,
):

    query = db.query(models.Payments)

    payments_all = query.all()
    payments_all = (
        [new_data.to_dict() for new_data in payments_all]
        if payments_all
        else payments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_all": payments_all},
    }
    return res


async def get_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    payments_one = query.first()

    payments_one = (
        (
            payments_one.to_dict()
            if hasattr(payments_one, "to_dict")
            else vars(payments_one)
        )
        if payments_one
        else payments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_one": payments_one},
    }
    return res


async def put_chat_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChatMessagesId,
):
    id: str = raw_data.id
    request_id: Union[int, float] = raw_data.request_id
    sender_id: Union[int, float] = raw_data.sender_id
    message_content: str = raw_data.message_content
    is_read: Union[int, float] = raw_data.is_read
    sent_at_dt: str = convert_to_datetime(raw_data.sent_at_dt)

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))
    chat_messages_edited_record = query.first()

    if chat_messages_edited_record:
        for key, value in {
            "id": id,
            "is_read": is_read,
            "sender_id": sender_id,
            "request_id": request_id,
            "sent_at_dt": sent_at_dt,
            "message_content": message_content,
        }.items():
            setattr(chat_messages_edited_record, key, value)

        db.commit()

        db.refresh(chat_messages_edited_record)

        chat_messages_edited_record = (
            chat_messages_edited_record.to_dict()
            if hasattr(chat_messages_edited_record, "to_dict")
            else vars(chat_messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_edited_record": chat_messages_edited_record},
    }
    return res


async def delete_chat_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChatMessages)
    query = query.filter(and_(models.ChatMessages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chat_messages_deleted = record_to_delete.to_dict()
    else:
        chat_messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chat_messages_deleted": chat_messages_deleted},
    }
    return res


async def post_payments(
    request: Request,
    db: Session,
    raw_data: schemas.PostPayments,
):
    request_id: Union[int, float] = raw_data.request_id
    payer_id: Union[int, float] = raw_data.payer_id
    payee_id: Union[int, float] = raw_data.payee_id
    amount_cents: Union[int, float] = raw_data.amount_cents
    platform_commission_cents: Union[int, float] = raw_data.platform_commission_cents
    payment_method: str = raw_data.payment_method
    razorpay_order_id: str = raw_data.razorpay_order_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "payee_id": payee_id,
        "payer_id": payer_id,
        "request_id": request_id,
        "amount_cents": amount_cents,
        "created_at_dt": created_at_dt,
        "payment_method": payment_method,
        "razorpay_order_id": razorpay_order_id,
        "platform_commission_cents": platform_commission_cents,
    }
    new_payments = models.Payments(**record_to_be_added)
    db.add(new_payments)
    db.commit()
    db.refresh(new_payments)
    payments_inserted_record = new_payments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_inserted_record": payments_inserted_record},
    }
    return res


async def put_payments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentsId,
):
    id: str = raw_data.id
    request_id: Union[int, float] = raw_data.request_id
    payer_id: Union[int, float] = raw_data.payer_id
    payee_id: Union[int, float] = raw_data.payee_id
    amount_cents: Union[int, float] = raw_data.amount_cents
    platform_commission_cents: Union[int, float] = raw_data.platform_commission_cents
    payment_method: str = raw_data.payment_method
    razorpay_order_id: str = raw_data.razorpay_order_id
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))
    payments_edited_record = query.first()

    if payments_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "payee_id": payee_id,
            "payer_id": payer_id,
            "request_id": request_id,
            "amount_cents": amount_cents,
            "created_at_dt": created_at_dt,
            "payment_method": payment_method,
            "razorpay_order_id": razorpay_order_id,
            "platform_commission_cents": platform_commission_cents,
        }.items():
            setattr(payments_edited_record, key, value)

        db.commit()

        db.refresh(payments_edited_record)

        payments_edited_record = (
            payments_edited_record.to_dict()
            if hasattr(payments_edited_record, "to_dict")
            else vars(payments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_edited_record": payments_edited_record},
    }
    return res


async def delete_payments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Payments)
    query = query.filter(and_(models.Payments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payments_deleted = record_to_delete.to_dict()
    else:
        payments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payments_deleted": payments_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcnVucmFqYWs1NzIwQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjJjNTFlODg1Y2NhZjQ0YmM5NTNlYmJiODg5MDVhZGNlIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogImFydW5yYWphayIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4Mjc5MTg2NiwgImV4cGlyeV90aW1lIjogMTc4Mjc5MTg2Nn2iaU2C1OzvbNKkZYpFqd_vbooaqx_saVAO_lXMuHo4T_9Vp6eq_YfOvWF1PsvKR_nvyqJ4tzJTw2xMI46xbuoO",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_dfbf4073281d4f8d94093c153c3eb799",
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


async def get_service_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.ServiceRequests)

    service_requests_all = query.all()
    service_requests_all = (
        [new_data.to_dict() for new_data in service_requests_all]
        if service_requests_all
        else service_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_requests_all": service_requests_all},
    }
    return res


async def get_service_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceRequests)
    query = query.filter(and_(models.ServiceRequests.id == id))

    service_requests_one = query.first()

    service_requests_one = (
        (
            service_requests_one.to_dict()
            if hasattr(service_requests_one, "to_dict")
            else vars(service_requests_one)
        )
        if service_requests_one
        else service_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_requests_one": service_requests_one},
    }
    return res


async def post_service_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostServiceRequests,
):
    customer_id: Union[int, float] = raw_data.customer_id
    helper_id: Union[int, float] = raw_data.helper_id
    service_category: str = raw_data.service_category
    location_lat: float = raw_data.location_lat
    location_long: float = raw_data.location_long
    location_address: str = raw_data.location_address
    description: str = raw_data.description
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    estimated_cost_cents: Union[int, float] = raw_data.estimated_cost_cents
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    record_to_be_added = {
        "status": status,
        "helper_id": helper_id,
        "customer_id": customer_id,
        "description": description,
        "location_lat": location_lat,
        "created_at_dt": created_at_dt,
        "location_long": location_long,
        "updated_at_dt": updated_at_dt,
        "completed_at_dt": completed_at_dt,
        "duration_minutes": duration_minutes,
        "location_address": location_address,
        "service_category": service_category,
        "estimated_cost_cents": estimated_cost_cents,
    }
    new_service_requests = models.ServiceRequests(**record_to_be_added)
    db.add(new_service_requests)
    db.commit()
    db.refresh(new_service_requests)
    service_requests_inserted_record = new_service_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_requests_inserted_record": service_requests_inserted_record},
    }
    return res


async def put_service_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServiceRequestsId,
):
    id: str = raw_data.id
    customer_id: Union[int, float] = raw_data.customer_id
    helper_id: Union[int, float] = raw_data.helper_id
    service_category: str = raw_data.service_category
    location_lat: float = raw_data.location_lat
    location_long: float = raw_data.location_long
    location_address: str = raw_data.location_address
    description: str = raw_data.description
    duration_minutes: Union[int, float] = raw_data.duration_minutes
    estimated_cost_cents: Union[int, float] = raw_data.estimated_cost_cents
    status: str = raw_data.status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)

    query = db.query(models.ServiceRequests)
    query = query.filter(and_(models.ServiceRequests.id == id))
    service_requests_edited_record = query.first()

    if service_requests_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "helper_id": helper_id,
            "customer_id": customer_id,
            "description": description,
            "location_lat": location_lat,
            "created_at_dt": created_at_dt,
            "location_long": location_long,
            "updated_at_dt": updated_at_dt,
            "completed_at_dt": completed_at_dt,
            "duration_minutes": duration_minutes,
            "location_address": location_address,
            "service_category": service_category,
            "estimated_cost_cents": estimated_cost_cents,
        }.items():
            setattr(service_requests_edited_record, key, value)

        db.commit()

        db.refresh(service_requests_edited_record)

        service_requests_edited_record = (
            service_requests_edited_record.to_dict()
            if hasattr(service_requests_edited_record, "to_dict")
            else vars(service_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_requests_edited_record": service_requests_edited_record},
    }
    return res


async def get_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.Reviews)

    reviews_all = query.all()
    reviews_all = (
        [new_data.to_dict() for new_data in reviews_all] if reviews_all else reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_all": reviews_all},
    }
    return res


async def delete_service_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceRequests)
    query = query.filter(and_(models.ServiceRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_requests_deleted = record_to_delete.to_dict()
    else:
        service_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_requests_deleted": service_requests_deleted},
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
            """qTC1zdSjYXn25xVpA6kwLTXvp4cqlSvbCB4VqrhAnjo=""",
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


async def get_sos_incidents(
    request: Request,
    db: Session,
):

    query = db.query(models.SosIncidents)

    sos_incidents_all = query.all()
    sos_incidents_all = (
        [new_data.to_dict() for new_data in sos_incidents_all]
        if sos_incidents_all
        else sos_incidents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_incidents_all": sos_incidents_all},
    }
    return res


async def get_sos_incidents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosIncidents)
    query = query.filter(and_(models.SosIncidents.id == id))

    sos_incidents_one = query.first()

    sos_incidents_one = (
        (
            sos_incidents_one.to_dict()
            if hasattr(sos_incidents_one, "to_dict")
            else vars(sos_incidents_one)
        )
        if sos_incidents_one
        else sos_incidents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_incidents_one": sos_incidents_one},
    }
    return res


async def post_sos_incidents(
    request: Request,
    db: Session,
    raw_data: schemas.PostSosIncidents,
):
    request_id: Union[int, float] = raw_data.request_id
    triggered_by_user_id: Union[int, float] = raw_data.triggered_by_user_id
    location_lat: float = raw_data.location_lat
    location_long: float = raw_data.location_long
    status: str = raw_data.status
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)

    record_to_be_added = {
        "status": status,
        "request_id": request_id,
        "location_lat": location_lat,
        "location_long": location_long,
        "resolved_at_dt": resolved_at_dt,
        "triggered_at_dt": triggered_at_dt,
        "triggered_by_user_id": triggered_by_user_id,
    }
    new_sos_incidents = models.SosIncidents(**record_to_be_added)
    db.add(new_sos_incidents)
    db.commit()
    db.refresh(new_sos_incidents)
    sos_incidents_inserted_record = new_sos_incidents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_incidents_inserted_record": sos_incidents_inserted_record},
    }
    return res


async def put_sos_incidents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSosIncidentsId,
):
    id: str = raw_data.id
    request_id: Union[int, float] = raw_data.request_id
    triggered_by_user_id: Union[int, float] = raw_data.triggered_by_user_id
    location_lat: float = raw_data.location_lat
    location_long: float = raw_data.location_long
    status: str = raw_data.status
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    triggered_at_dt: str = convert_to_datetime(raw_data.triggered_at_dt)

    query = db.query(models.SosIncidents)
    query = query.filter(and_(models.SosIncidents.id == id))
    sos_incidents_edited_record = query.first()

    if sos_incidents_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "request_id": request_id,
            "location_lat": location_lat,
            "location_long": location_long,
            "resolved_at_dt": resolved_at_dt,
            "triggered_at_dt": triggered_at_dt,
            "triggered_by_user_id": triggered_by_user_id,
        }.items():
            setattr(sos_incidents_edited_record, key, value)

        db.commit()

        db.refresh(sos_incidents_edited_record)

        sos_incidents_edited_record = (
            sos_incidents_edited_record.to_dict()
            if hasattr(sos_incidents_edited_record, "to_dict")
            else vars(sos_incidents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_incidents_edited_record": sos_incidents_edited_record},
    }
    return res


async def delete_sos_incidents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SosIncidents)
    query = query.filter(and_(models.SosIncidents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sos_incidents_deleted = record_to_delete.to_dict()
    else:
        sos_incidents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sos_incidents_deleted": sos_incidents_deleted},
    }
    return res


async def get_verification_documents(
    request: Request,
    db: Session,
):

    query = db.query(models.VerificationDocuments)

    verification_documents_all = query.all()
    verification_documents_all = (
        [new_data.to_dict() for new_data in verification_documents_all]
        if verification_documents_all
        else verification_documents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"verification_documents_all": verification_documents_all},
    }
    return res


async def get_verification_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VerificationDocuments)
    query = query.filter(and_(models.VerificationDocuments.id == id))

    verification_documents_one = query.first()

    verification_documents_one = (
        (
            verification_documents_one.to_dict()
            if hasattr(verification_documents_one, "to_dict")
            else vars(verification_documents_one)
        )
        if verification_documents_one
        else verification_documents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"verification_documents_one": verification_documents_one},
    }
    return res


async def post_verification_documents(
    request: Request,
    db: Session,
    raw_data: schemas.PostVerificationDocuments,
):
    user_id: Union[int, float] = raw_data.user_id
    document_type: str = raw_data.document_type
    document_url: str = raw_data.document_url
    status: str = raw_data.status
    reviewed_by_admin_id: Union[int, float] = raw_data.reviewed_by_admin_id
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "document_url": document_url,
        "document_type": document_type,
        "reviewed_at_dt": reviewed_at_dt,
        "submitted_at_dt": submitted_at_dt,
        "reviewed_by_admin_id": reviewed_by_admin_id,
    }
    new_verification_documents = models.VerificationDocuments(**record_to_be_added)
    db.add(new_verification_documents)
    db.commit()
    db.refresh(new_verification_documents)
    verification_documents_inserted_record = new_verification_documents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "verification_documents_inserted_record": verification_documents_inserted_record
        },
    }
    return res


async def put_verification_documents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVerificationDocumentsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    document_type: str = raw_data.document_type
    document_url: str = raw_data.document_url
    status: str = raw_data.status
    reviewed_by_admin_id: Union[int, float] = raw_data.reviewed_by_admin_id
    submitted_at_dt: str = convert_to_datetime(raw_data.submitted_at_dt)
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)

    query = db.query(models.VerificationDocuments)
    query = query.filter(and_(models.VerificationDocuments.id == id))
    verification_documents_edited_record = query.first()

    if verification_documents_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "document_url": document_url,
            "document_type": document_type,
            "reviewed_at_dt": reviewed_at_dt,
            "submitted_at_dt": submitted_at_dt,
            "reviewed_by_admin_id": reviewed_by_admin_id,
        }.items():
            setattr(verification_documents_edited_record, key, value)

        db.commit()

        db.refresh(verification_documents_edited_record)

        verification_documents_edited_record = (
            verification_documents_edited_record.to_dict()
            if hasattr(verification_documents_edited_record, "to_dict")
            else vars(verification_documents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "verification_documents_edited_record": verification_documents_edited_record
        },
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def delete_verification_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VerificationDocuments)
    query = query.filter(and_(models.VerificationDocuments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        verification_documents_deleted = record_to_delete.to_dict()
    else:
        verification_documents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"verification_documents_deleted": verification_documents_deleted},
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

    secret_key = """qTC1zdSjYXn25xVpA6kwLTXvp4cqlSvbCB4VqrhAnjo="""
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

    secret_key = """qTC1zdSjYXn25xVpA6kwLTXvp4cqlSvbCB4VqrhAnjo="""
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


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    phone: str = raw_data.phone
    role: str = raw_data.role
    full_name: str = raw_data.full_name
    profile_photo_url: str = raw_data.profile_photo_url
    is_student_verified: Union[int, float] = raw_data.is_student_verified
    is_id_verified: Union[int, float] = raw_data.is_id_verified
    average_rating: float = raw_data.average_rating
    account_status: str = raw_data.account_status
    wallet_balance_cents: Union[int, float] = raw_data.wallet_balance_cents
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "account_status": account_status,
        "average_rating": average_rating,
        "is_id_verified": is_id_verified,
        "profile_photo_url": profile_photo_url,
        "is_student_verified": is_student_verified,
        "wallet_balance_cents": wallet_balance_cents,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    phone: str = raw_data.phone
    role: str = raw_data.role
    full_name: str = raw_data.full_name
    profile_photo_url: str = raw_data.profile_photo_url
    is_student_verified: Union[int, float] = raw_data.is_student_verified
    is_id_verified: Union[int, float] = raw_data.is_id_verified
    average_rating: float = raw_data.average_rating
    account_status: str = raw_data.account_status
    wallet_balance_cents: Union[int, float] = raw_data.wallet_balance_cents
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "account_status": account_status,
            "average_rating": average_rating,
            "is_id_verified": is_id_verified,
            "profile_photo_url": profile_photo_url,
            "is_student_verified": is_student_verified,
            "wallet_balance_cents": wallet_balance_cents,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    reviews_one = query.first()

    reviews_one = (
        (
            reviews_one.to_dict()
            if hasattr(reviews_one, "to_dict")
            else vars(reviews_one)
        )
        if reviews_one
        else reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_one": reviews_one},
    }
    return res


async def post_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostReviews,
):
    request_id: Union[int, float] = raw_data.request_id
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    reviewee_id: Union[int, float] = raw_data.reviewee_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "request_id": request_id,
        "reviewee_id": reviewee_id,
        "reviewer_id": reviewer_id,
        "created_at_dt": created_at_dt,
    }
    new_reviews = models.Reviews(**record_to_be_added)
    db.add(new_reviews)
    db.commit()
    db.refresh(new_reviews)
    reviews_inserted_record = new_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_inserted_record": reviews_inserted_record},
    }
    return res


async def put_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutReviewsId,
):
    id: str = raw_data.id
    request_id: Union[int, float] = raw_data.request_id
    reviewer_id: Union[int, float] = raw_data.reviewer_id
    reviewee_id: Union[int, float] = raw_data.reviewee_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))
    reviews_edited_record = query.first()

    if reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "request_id": request_id,
            "reviewee_id": reviewee_id,
            "reviewer_id": reviewer_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(reviews_edited_record, key, value)

        db.commit()

        db.refresh(reviews_edited_record)

        reviews_edited_record = (
            reviews_edited_record.to_dict()
            if hasattr(reviews_edited_record, "to_dict")
            else vars(reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_edited_record": reviews_edited_record},
    }
    return res


async def delete_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Reviews)
    query = query.filter(and_(models.Reviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        reviews_deleted = record_to_delete.to_dict()
    else:
        reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"reviews_deleted": reviews_deleted},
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
