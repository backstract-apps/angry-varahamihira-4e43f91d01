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

    secret_key = """SRPkyjDzrwkklyuTiHfDOBp8-WWX2Yt_Tc9s1LC5CDY="""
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


async def get_chemicals(
    request: Request,
    db: Session,
):

    query = db.query(models.Chemicals)

    chemicals_all = query.all()
    chemicals_all = (
        [new_data.to_dict() for new_data in chemicals_all]
        if chemicals_all
        else chemicals_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemicals_all": chemicals_all},
    }
    return res


async def get_instruments(
    request: Request,
    db: Session,
):

    query = db.query(models.Instruments)

    instruments_all = query.all()
    instruments_all = (
        [new_data.to_dict() for new_data in instruments_all]
        if instruments_all
        else instruments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"instruments_all": instruments_all},
    }
    return res


async def get_instruments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Instruments)
    query = query.filter(and_(models.Instruments.id == id))

    instruments_one = query.first()

    instruments_one = (
        (
            instruments_one.to_dict()
            if hasattr(instruments_one, "to_dict")
            else vars(instruments_one)
        )
        if instruments_one
        else instruments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"instruments_one": instruments_one},
    }
    return res


async def post_instruments(
    request: Request,
    db: Session,
    raw_data: schemas.PostInstruments,
):
    name: str = raw_data.name
    category: str = raw_data.category
    quantity_total: Union[int, float] = raw_data.quantity_total
    quantity_available: Union[int, float] = raw_data.quantity_available
    condition_status: str = raw_data.condition_status
    location: str = raw_data.location
    last_calibration_date: str = convert_to_datetime(raw_data.last_calibration_date)
    custodian_user_id: Union[int, float] = raw_data.custodian_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "category": category,
        "location": location,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "quantity_total": quantity_total,
        "condition_status": condition_status,
        "custodian_user_id": custodian_user_id,
        "quantity_available": quantity_available,
        "last_calibration_date": last_calibration_date,
    }
    new_instruments = models.Instruments(**record_to_be_added)
    db.add(new_instruments)
    db.commit()
    db.refresh(new_instruments)
    instruments_inserted_record = new_instruments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"instruments_inserted_record": instruments_inserted_record},
    }
    return res


async def get_supply_requests(
    request: Request,
    db: Session,
):

    query = db.query(models.SupplyRequests)

    supply_requests_all = query.all()
    supply_requests_all = (
        [new_data.to_dict() for new_data in supply_requests_all]
        if supply_requests_all
        else supply_requests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"supply_requests_all": supply_requests_all},
    }
    return res


async def put_instruments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInstrumentsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    category: str = raw_data.category
    quantity_total: Union[int, float] = raw_data.quantity_total
    quantity_available: Union[int, float] = raw_data.quantity_available
    condition_status: str = raw_data.condition_status
    location: str = raw_data.location
    last_calibration_date: str = convert_to_datetime(raw_data.last_calibration_date)
    custodian_user_id: Union[int, float] = raw_data.custodian_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Instruments)
    query = query.filter(and_(models.Instruments.id == id))
    instruments_edited_record = query.first()

    if instruments_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "category": category,
            "location": location,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "quantity_total": quantity_total,
            "condition_status": condition_status,
            "custodian_user_id": custodian_user_id,
            "quantity_available": quantity_available,
            "last_calibration_date": last_calibration_date,
        }.items():
            setattr(instruments_edited_record, key, value)

        db.commit()

        db.refresh(instruments_edited_record)

        instruments_edited_record = (
            instruments_edited_record.to_dict()
            if hasattr(instruments_edited_record, "to_dict")
            else vars(instruments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"instruments_edited_record": instruments_edited_record},
    }
    return res


async def delete_instruments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Instruments)
    query = query.filter(and_(models.Instruments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        instruments_deleted = record_to_delete.to_dict()
    else:
        instruments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"instruments_deleted": instruments_deleted},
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


async def get_sds_acknowledgments(
    request: Request,
    db: Session,
):

    query = db.query(models.SdsAcknowledgments)

    sds_acknowledgments_all = query.all()
    sds_acknowledgments_all = (
        [new_data.to_dict() for new_data in sds_acknowledgments_all]
        if sds_acknowledgments_all
        else sds_acknowledgments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sds_acknowledgments_all": sds_acknowledgments_all},
    }
    return res


async def get_sds_acknowledgments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SdsAcknowledgments)
    query = query.filter(and_(models.SdsAcknowledgments.id == id))

    sds_acknowledgments_one = query.first()

    sds_acknowledgments_one = (
        (
            sds_acknowledgments_one.to_dict()
            if hasattr(sds_acknowledgments_one, "to_dict")
            else vars(sds_acknowledgments_one)
        )
        if sds_acknowledgments_one
        else sds_acknowledgments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sds_acknowledgments_one": sds_acknowledgments_one},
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
    title: str = raw_data.title
    message: str = raw_data.message
    notification_type: str = raw_data.notification_type
    reference_type: str = raw_data.reference_type
    reference_id: Union[int, float] = raw_data.reference_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "is_read": is_read,
        "message": message,
        "user_id": user_id,
        "reference_id": reference_id,
        "created_at_dt": created_at_dt,
        "reference_type": reference_type,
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
    title: str = raw_data.title
    message: str = raw_data.message
    notification_type: str = raw_data.notification_type
    reference_type: str = raw_data.reference_type
    reference_id: Union[int, float] = raw_data.reference_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "is_read": is_read,
            "message": message,
            "user_id": user_id,
            "reference_id": reference_id,
            "created_at_dt": created_at_dt,
            "reference_type": reference_type,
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


async def post_sds_acknowledgments(
    request: Request,
    db: Session,
    raw_data: schemas.PostSdsAcknowledgments,
):
    sds_document_id: Union[int, float] = raw_data.sds_document_id
    user_id: Union[int, float] = raw_data.user_id
    acknowledged_at_dt: str = convert_to_datetime(raw_data.acknowledged_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "sds_document_id": sds_document_id,
        "acknowledged_at_dt": acknowledged_at_dt,
    }
    new_sds_acknowledgments = models.SdsAcknowledgments(**record_to_be_added)
    db.add(new_sds_acknowledgments)
    db.commit()
    db.refresh(new_sds_acknowledgments)
    sds_acknowledgments_inserted_record = new_sds_acknowledgments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "sds_acknowledgments_inserted_record": sds_acknowledgments_inserted_record
        },
    }
    return res


async def put_sds_acknowledgments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSdsAcknowledgmentsId,
):
    id: str = raw_data.id
    sds_document_id: Union[int, float] = raw_data.sds_document_id
    user_id: Union[int, float] = raw_data.user_id
    acknowledged_at_dt: str = convert_to_datetime(raw_data.acknowledged_at_dt)

    query = db.query(models.SdsAcknowledgments)
    query = query.filter(and_(models.SdsAcknowledgments.id == id))
    sds_acknowledgments_edited_record = query.first()

    if sds_acknowledgments_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "sds_document_id": sds_document_id,
            "acknowledged_at_dt": acknowledged_at_dt,
        }.items():
            setattr(sds_acknowledgments_edited_record, key, value)

        db.commit()

        db.refresh(sds_acknowledgments_edited_record)

        sds_acknowledgments_edited_record = (
            sds_acknowledgments_edited_record.to_dict()
            if hasattr(sds_acknowledgments_edited_record, "to_dict")
            else vars(sds_acknowledgments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "sds_acknowledgments_edited_record": sds_acknowledgments_edited_record
        },
    }
    return res


async def delete_sds_acknowledgments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SdsAcknowledgments)
    query = query.filter(and_(models.SdsAcknowledgments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sds_acknowledgments_deleted = record_to_delete.to_dict()
    else:
        sds_acknowledgments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sds_acknowledgments_deleted": sds_acknowledgments_deleted},
    }
    return res


async def get_chemical_ghs_pictograms(
    request: Request,
    db: Session,
):

    query = db.query(models.ChemicalGhsPictograms)

    chemical_ghs_pictograms_all = query.all()
    chemical_ghs_pictograms_all = (
        [new_data.to_dict() for new_data in chemical_ghs_pictograms_all]
        if chemical_ghs_pictograms_all
        else chemical_ghs_pictograms_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemical_ghs_pictograms_all": chemical_ghs_pictograms_all},
    }
    return res


async def get_stock_alerts(
    request: Request,
    db: Session,
):

    query = db.query(models.StockAlerts)

    stock_alerts_all = query.all()
    stock_alerts_all = (
        [new_data.to_dict() for new_data in stock_alerts_all]
        if stock_alerts_all
        else stock_alerts_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_alerts_all": stock_alerts_all},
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


async def get_stock_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockAlerts)
    query = query.filter(and_(models.StockAlerts.id == id))

    stock_alerts_one = query.first()

    stock_alerts_one = (
        (
            stock_alerts_one.to_dict()
            if hasattr(stock_alerts_one, "to_dict")
            else vars(stock_alerts_one)
        )
        if stock_alerts_one
        else stock_alerts_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_alerts_one": stock_alerts_one},
    }
    return res


async def get_instrument_condition_history(
    request: Request,
    db: Session,
):

    query = db.query(models.InstrumentConditionHistory)

    instrument_condition_history_all = query.all()
    instrument_condition_history_all = (
        [new_data.to_dict() for new_data in instrument_condition_history_all]
        if instrument_condition_history_all
        else instrument_condition_history_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"instrument_condition_history_all": instrument_condition_history_all},
    }
    return res


async def get_usage_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.UsageLogs)

    usage_logs_all = query.all()
    usage_logs_all = (
        [new_data.to_dict() for new_data in usage_logs_all]
        if usage_logs_all
        else usage_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"usage_logs_all": usage_logs_all},
    }
    return res


async def get_instrument_condition_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InstrumentConditionHistory)
    query = query.filter(and_(models.InstrumentConditionHistory.id == id))

    instrument_condition_history_one = query.first()

    instrument_condition_history_one = (
        (
            instrument_condition_history_one.to_dict()
            if hasattr(instrument_condition_history_one, "to_dict")
            else vars(instrument_condition_history_one)
        )
        if instrument_condition_history_one
        else instrument_condition_history_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"instrument_condition_history_one": instrument_condition_history_one},
    }
    return res


async def post_instrument_condition_history(
    request: Request,
    db: Session,
    raw_data: schemas.PostInstrumentConditionHistory,
):
    instrument_id: Union[int, float] = raw_data.instrument_id
    previous_status: str = raw_data.previous_status
    new_status: str = raw_data.new_status
    changed_by_user_id: Union[int, float] = raw_data.changed_by_user_id
    notes: str = raw_data.notes
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    record_to_be_added = {
        "notes": notes,
        "new_status": new_status,
        "changed_at_dt": changed_at_dt,
        "instrument_id": instrument_id,
        "previous_status": previous_status,
        "changed_by_user_id": changed_by_user_id,
    }
    new_instrument_condition_history = models.InstrumentConditionHistory(
        **record_to_be_added
    )
    db.add(new_instrument_condition_history)
    db.commit()
    db.refresh(new_instrument_condition_history)
    instrument_condition_history_inserted_record = (
        new_instrument_condition_history.to_dict()
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "instrument_condition_history_inserted_record": instrument_condition_history_inserted_record
        },
    }
    return res


async def put_instrument_condition_history_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInstrumentConditionHistoryId,
):
    id: str = raw_data.id
    instrument_id: Union[int, float] = raw_data.instrument_id
    previous_status: str = raw_data.previous_status
    new_status: str = raw_data.new_status
    changed_by_user_id: Union[int, float] = raw_data.changed_by_user_id
    notes: str = raw_data.notes
    changed_at_dt: str = convert_to_datetime(raw_data.changed_at_dt)

    query = db.query(models.InstrumentConditionHistory)
    query = query.filter(and_(models.InstrumentConditionHistory.id == id))
    instrument_condition_history_edited_record = query.first()

    if instrument_condition_history_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "new_status": new_status,
            "changed_at_dt": changed_at_dt,
            "instrument_id": instrument_id,
            "previous_status": previous_status,
            "changed_by_user_id": changed_by_user_id,
        }.items():
            setattr(instrument_condition_history_edited_record, key, value)

        db.commit()

        db.refresh(instrument_condition_history_edited_record)

        instrument_condition_history_edited_record = (
            instrument_condition_history_edited_record.to_dict()
            if hasattr(instrument_condition_history_edited_record, "to_dict")
            else vars(instrument_condition_history_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "instrument_condition_history_edited_record": instrument_condition_history_edited_record
        },
    }
    return res


async def get_chemicals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Chemicals)
    query = query.filter(and_(models.Chemicals.id == id))

    chemicals_one = query.first()

    chemicals_one = (
        (
            chemicals_one.to_dict()
            if hasattr(chemicals_one, "to_dict")
            else vars(chemicals_one)
        )
        if chemicals_one
        else chemicals_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemicals_one": chemicals_one},
    }
    return res


async def post_chemicals(
    request: Request,
    db: Session,
    raw_data: schemas.PostChemicals,
):
    name: str = raw_data.name
    cas_number: str = raw_data.cas_number
    formula: str = raw_data.formula
    concentration: str = raw_data.concentration
    quantity_in_stock: float = raw_data.quantity_in_stock
    unit: str = raw_data.unit
    storage_location: str = raw_data.storage_location
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    ghs_hazard_classes: str = raw_data.ghs_hazard_classes
    sds_document_url: str = raw_data.sds_document_url
    minimum_stock_threshold: float = raw_data.minimum_stock_threshold
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "unit": unit,
        "formula": formula,
        "cas_number": cas_number,
        "concentration": concentration,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "expiry_date_dt": expiry_date_dt,
        "sds_document_url": sds_document_url,
        "storage_location": storage_location,
        "quantity_in_stock": quantity_in_stock,
        "ghs_hazard_classes": ghs_hazard_classes,
        "minimum_stock_threshold": minimum_stock_threshold,
    }
    new_chemicals = models.Chemicals(**record_to_be_added)
    db.add(new_chemicals)
    db.commit()
    db.refresh(new_chemicals)
    chemicals_inserted_record = new_chemicals.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemicals_inserted_record": chemicals_inserted_record},
    }
    return res


async def put_chemicals_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChemicalsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    cas_number: str = raw_data.cas_number
    formula: str = raw_data.formula
    concentration: str = raw_data.concentration
    quantity_in_stock: float = raw_data.quantity_in_stock
    unit: str = raw_data.unit
    storage_location: str = raw_data.storage_location
    expiry_date_dt: str = convert_to_datetime(raw_data.expiry_date_dt)
    ghs_hazard_classes: str = raw_data.ghs_hazard_classes
    sds_document_url: str = raw_data.sds_document_url
    minimum_stock_threshold: float = raw_data.minimum_stock_threshold
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Chemicals)
    query = query.filter(and_(models.Chemicals.id == id))
    chemicals_edited_record = query.first()

    if chemicals_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "unit": unit,
            "formula": formula,
            "cas_number": cas_number,
            "concentration": concentration,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "expiry_date_dt": expiry_date_dt,
            "sds_document_url": sds_document_url,
            "storage_location": storage_location,
            "quantity_in_stock": quantity_in_stock,
            "ghs_hazard_classes": ghs_hazard_classes,
            "minimum_stock_threshold": minimum_stock_threshold,
        }.items():
            setattr(chemicals_edited_record, key, value)

        db.commit()

        db.refresh(chemicals_edited_record)

        chemicals_edited_record = (
            chemicals_edited_record.to_dict()
            if hasattr(chemicals_edited_record, "to_dict")
            else vars(chemicals_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemicals_edited_record": chemicals_edited_record},
    }
    return res


async def delete_chemicals_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Chemicals)
    query = query.filter(and_(models.Chemicals.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chemicals_deleted = record_to_delete.to_dict()
    else:
        chemicals_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemicals_deleted": chemicals_deleted},
    }
    return res


async def get_supply_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SupplyRequests)
    query = query.filter(and_(models.SupplyRequests.id == id))

    supply_requests_one = query.first()

    supply_requests_one = (
        (
            supply_requests_one.to_dict()
            if hasattr(supply_requests_one, "to_dict")
            else vars(supply_requests_one)
        )
        if supply_requests_one
        else supply_requests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"supply_requests_one": supply_requests_one},
    }
    return res


async def post_supply_requests(
    request: Request,
    db: Session,
    raw_data: schemas.PostSupplyRequests,
):
    requester_user_id: Union[int, float] = raw_data.requester_user_id
    item_type: str = raw_data.item_type
    item_id: Union[int, float] = raw_data.item_id
    quantity_requested: float = raw_data.quantity_requested
    unit: str = raw_data.unit
    justification: str = raw_data.justification
    status: str = raw_data.status
    reviewed_by_user_id: Union[int, float] = raw_data.reviewed_by_user_id
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "unit": unit,
        "status": status,
        "item_id": item_id,
        "item_type": item_type,
        "created_at_dt": created_at_dt,
        "justification": justification,
        "reviewed_at_dt": reviewed_at_dt,
        "requester_user_id": requester_user_id,
        "quantity_requested": quantity_requested,
        "reviewed_by_user_id": reviewed_by_user_id,
    }
    new_supply_requests = models.SupplyRequests(**record_to_be_added)
    db.add(new_supply_requests)
    db.commit()
    db.refresh(new_supply_requests)
    supply_requests_inserted_record = new_supply_requests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"supply_requests_inserted_record": supply_requests_inserted_record},
    }
    return res


async def delete_instrument_condition_history_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InstrumentConditionHistory)
    query = query.filter(and_(models.InstrumentConditionHistory.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        instrument_condition_history_deleted = record_to_delete.to_dict()
    else:
        instrument_condition_history_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "instrument_condition_history_deleted": instrument_condition_history_deleted
        },
    }
    return res


async def put_supply_requests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSupplyRequestsId,
):
    id: str = raw_data.id
    requester_user_id: Union[int, float] = raw_data.requester_user_id
    item_type: str = raw_data.item_type
    item_id: Union[int, float] = raw_data.item_id
    quantity_requested: float = raw_data.quantity_requested
    unit: str = raw_data.unit
    justification: str = raw_data.justification
    status: str = raw_data.status
    reviewed_by_user_id: Union[int, float] = raw_data.reviewed_by_user_id
    reviewed_at_dt: str = convert_to_datetime(raw_data.reviewed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SupplyRequests)
    query = query.filter(and_(models.SupplyRequests.id == id))
    supply_requests_edited_record = query.first()

    if supply_requests_edited_record:
        for key, value in {
            "id": id,
            "unit": unit,
            "status": status,
            "item_id": item_id,
            "item_type": item_type,
            "created_at_dt": created_at_dt,
            "justification": justification,
            "reviewed_at_dt": reviewed_at_dt,
            "requester_user_id": requester_user_id,
            "quantity_requested": quantity_requested,
            "reviewed_by_user_id": reviewed_by_user_id,
        }.items():
            setattr(supply_requests_edited_record, key, value)

        db.commit()

        db.refresh(supply_requests_edited_record)

        supply_requests_edited_record = (
            supply_requests_edited_record.to_dict()
            if hasattr(supply_requests_edited_record, "to_dict")
            else vars(supply_requests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"supply_requests_edited_record": supply_requests_edited_record},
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

    secret_key = """SRPkyjDzrwkklyuTiHfDOBp8-WWX2Yt_Tc9s1LC5CDY="""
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


async def get_sds_documents(
    request: Request,
    db: Session,
):

    query = db.query(models.SdsDocuments)

    sds_documents_all = query.all()
    sds_documents_all = (
        [new_data.to_dict() for new_data in sds_documents_all]
        if sds_documents_all
        else sds_documents_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sds_documents_all": sds_documents_all},
    }
    return res


async def get_sds_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SdsDocuments)
    query = query.filter(and_(models.SdsDocuments.id == id))

    sds_documents_one = query.first()

    sds_documents_one = (
        (
            sds_documents_one.to_dict()
            if hasattr(sds_documents_one, "to_dict")
            else vars(sds_documents_one)
        )
        if sds_documents_one
        else sds_documents_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sds_documents_one": sds_documents_one},
    }
    return res


async def post_sds_documents(
    request: Request,
    db: Session,
    raw_data: schemas.PostSdsDocuments,
):
    chemical_id: Union[int, float] = raw_data.chemical_id
    version: str = raw_data.version
    document_url: str = raw_data.document_url
    uploaded_by_user_id: Union[int, float] = raw_data.uploaded_by_user_id
    is_current: Union[int, float] = raw_data.is_current
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    record_to_be_added = {
        "version": version,
        "is_current": is_current,
        "chemical_id": chemical_id,
        "document_url": document_url,
        "uploaded_at_dt": uploaded_at_dt,
        "uploaded_by_user_id": uploaded_by_user_id,
    }
    new_sds_documents = models.SdsDocuments(**record_to_be_added)
    db.add(new_sds_documents)
    db.commit()
    db.refresh(new_sds_documents)
    sds_documents_inserted_record = new_sds_documents.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sds_documents_inserted_record": sds_documents_inserted_record},
    }
    return res


async def put_sds_documents_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSdsDocumentsId,
):
    id: str = raw_data.id
    chemical_id: Union[int, float] = raw_data.chemical_id
    version: str = raw_data.version
    document_url: str = raw_data.document_url
    uploaded_by_user_id: Union[int, float] = raw_data.uploaded_by_user_id
    is_current: Union[int, float] = raw_data.is_current
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    query = db.query(models.SdsDocuments)
    query = query.filter(and_(models.SdsDocuments.id == id))
    sds_documents_edited_record = query.first()

    if sds_documents_edited_record:
        for key, value in {
            "id": id,
            "version": version,
            "is_current": is_current,
            "chemical_id": chemical_id,
            "document_url": document_url,
            "uploaded_at_dt": uploaded_at_dt,
            "uploaded_by_user_id": uploaded_by_user_id,
        }.items():
            setattr(sds_documents_edited_record, key, value)

        db.commit()

        db.refresh(sds_documents_edited_record)

        sds_documents_edited_record = (
            sds_documents_edited_record.to_dict()
            if hasattr(sds_documents_edited_record, "to_dict")
            else vars(sds_documents_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sds_documents_edited_record": sds_documents_edited_record},
    }
    return res


async def delete_sds_documents_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SdsDocuments)
    query = query.filter(and_(models.SdsDocuments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sds_documents_deleted = record_to_delete.to_dict()
    else:
        sds_documents_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sds_documents_deleted": sds_documents_deleted},
    }
    return res


async def get_usage_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UsageLogs)
    query = query.filter(and_(models.UsageLogs.id == id))

    usage_logs_one = query.first()

    usage_logs_one = (
        (
            usage_logs_one.to_dict()
            if hasattr(usage_logs_one, "to_dict")
            else vars(usage_logs_one)
        )
        if usage_logs_one
        else usage_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"usage_logs_one": usage_logs_one},
    }
    return res


async def post_usage_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsageLogs,
):
    experiment_name: str = raw_data.experiment_name
    user_id: Union[int, float] = raw_data.user_id
    chemical_id: Union[int, float] = raw_data.chemical_id
    instrument_id: Union[int, float] = raw_data.instrument_id
    quantity_used: float = raw_data.quantity_used
    unit: str = raw_data.unit
    notes: str = raw_data.notes
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    record_to_be_added = {
        "unit": unit,
        "notes": notes,
        "user_id": user_id,
        "chemical_id": chemical_id,
        "logged_at_dt": logged_at_dt,
        "instrument_id": instrument_id,
        "quantity_used": quantity_used,
        "experiment_name": experiment_name,
    }
    new_usage_logs = models.UsageLogs(**record_to_be_added)
    db.add(new_usage_logs)
    db.commit()
    db.refresh(new_usage_logs)
    usage_logs_inserted_record = new_usage_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"usage_logs_inserted_record": usage_logs_inserted_record},
    }
    return res


async def put_usage_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsageLogsId,
):
    id: str = raw_data.id
    experiment_name: str = raw_data.experiment_name
    user_id: Union[int, float] = raw_data.user_id
    chemical_id: Union[int, float] = raw_data.chemical_id
    instrument_id: Union[int, float] = raw_data.instrument_id
    quantity_used: float = raw_data.quantity_used
    unit: str = raw_data.unit
    notes: str = raw_data.notes
    logged_at_dt: str = convert_to_datetime(raw_data.logged_at_dt)

    query = db.query(models.UsageLogs)
    query = query.filter(and_(models.UsageLogs.id == id))
    usage_logs_edited_record = query.first()

    if usage_logs_edited_record:
        for key, value in {
            "id": id,
            "unit": unit,
            "notes": notes,
            "user_id": user_id,
            "chemical_id": chemical_id,
            "logged_at_dt": logged_at_dt,
            "instrument_id": instrument_id,
            "quantity_used": quantity_used,
            "experiment_name": experiment_name,
        }.items():
            setattr(usage_logs_edited_record, key, value)

        db.commit()

        db.refresh(usage_logs_edited_record)

        usage_logs_edited_record = (
            usage_logs_edited_record.to_dict()
            if hasattr(usage_logs_edited_record, "to_dict")
            else vars(usage_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"usage_logs_edited_record": usage_logs_edited_record},
    }
    return res


async def delete_usage_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UsageLogs)
    query = query.filter(and_(models.UsageLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        usage_logs_deleted = record_to_delete.to_dict()
    else:
        usage_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"usage_logs_deleted": usage_logs_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJib3JvbXVsYTg2OUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJkMDY1NzFhMzAzODE0ZWViOTRiMjk1ODRjM2UzNzg1NiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTE0IiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJib3JvIG11bGEiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODIwNTU4NDAsICJleHBpcnlfdGltZSI6IDE3ODIwNTU4NDB9DK-oBiyzC6kcvrTi-orGhPNXfXB6Q0R0uOnTL7mGWVjVLK4mEww3qcA54P1haGsvz0aNm6G98mFZ9mPSv1_DCA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_676945003eaa46f8bf5fdea22d7f7c9f",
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
            """SRPkyjDzrwkklyuTiHfDOBp8-WWX2Yt_Tc9s1LC5CDY=""",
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


async def get_chemical_ghs_pictograms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChemicalGhsPictograms)
    query = query.filter(and_(models.ChemicalGhsPictograms.id == id))

    chemical_ghs_pictograms_one = query.first()

    chemical_ghs_pictograms_one = (
        (
            chemical_ghs_pictograms_one.to_dict()
            if hasattr(chemical_ghs_pictograms_one, "to_dict")
            else vars(chemical_ghs_pictograms_one)
        )
        if chemical_ghs_pictograms_one
        else chemical_ghs_pictograms_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemical_ghs_pictograms_one": chemical_ghs_pictograms_one},
    }
    return res


async def post_chemical_ghs_pictograms(
    request: Request,
    db: Session,
    raw_data: schemas.PostChemicalGhsPictograms,
):
    chemical_id: Union[int, float] = raw_data.chemical_id
    pictogram_code: str = raw_data.pictogram_code
    pictogram_label: str = raw_data.pictogram_label

    record_to_be_added = {
        "chemical_id": chemical_id,
        "pictogram_code": pictogram_code,
        "pictogram_label": pictogram_label,
    }
    new_chemical_ghs_pictograms = models.ChemicalGhsPictograms(**record_to_be_added)
    db.add(new_chemical_ghs_pictograms)
    db.commit()
    db.refresh(new_chemical_ghs_pictograms)
    chemical_ghs_pictograms_inserted_record = new_chemical_ghs_pictograms.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "chemical_ghs_pictograms_inserted_record": chemical_ghs_pictograms_inserted_record
        },
    }
    return res


async def put_chemical_ghs_pictograms_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutChemicalGhsPictogramsId,
):
    id: str = raw_data.id
    chemical_id: Union[int, float] = raw_data.chemical_id
    pictogram_code: str = raw_data.pictogram_code
    pictogram_label: str = raw_data.pictogram_label

    query = db.query(models.ChemicalGhsPictograms)
    query = query.filter(and_(models.ChemicalGhsPictograms.id == id))
    chemical_ghs_pictograms_edited_record = query.first()

    if chemical_ghs_pictograms_edited_record:
        for key, value in {
            "id": id,
            "chemical_id": chemical_id,
            "pictogram_code": pictogram_code,
            "pictogram_label": pictogram_label,
        }.items():
            setattr(chemical_ghs_pictograms_edited_record, key, value)

        db.commit()

        db.refresh(chemical_ghs_pictograms_edited_record)

        chemical_ghs_pictograms_edited_record = (
            chemical_ghs_pictograms_edited_record.to_dict()
            if hasattr(chemical_ghs_pictograms_edited_record, "to_dict")
            else vars(chemical_ghs_pictograms_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "chemical_ghs_pictograms_edited_record": chemical_ghs_pictograms_edited_record
        },
    }
    return res


async def delete_chemical_ghs_pictograms_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ChemicalGhsPictograms)
    query = query.filter(and_(models.ChemicalGhsPictograms.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        chemical_ghs_pictograms_deleted = record_to_delete.to_dict()
    else:
        chemical_ghs_pictograms_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"chemical_ghs_pictograms_deleted": chemical_ghs_pictograms_deleted},
    }
    return res


async def delete_supply_requests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SupplyRequests)
    query = query.filter(and_(models.SupplyRequests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        supply_requests_deleted = record_to_delete.to_dict()
    else:
        supply_requests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"supply_requests_deleted": supply_requests_deleted},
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


async def post_stock_alerts(
    request: Request,
    db: Session,
    raw_data: schemas.PostStockAlerts,
):
    chemical_id: Union[int, float] = raw_data.chemical_id
    instrument_id: Union[int, float] = raw_data.instrument_id
    alert_type: str = raw_data.alert_type
    threshold_value: float = raw_data.threshold_value
    current_value: float = raw_data.current_value
    is_resolved: Union[int, float] = raw_data.is_resolved
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "alert_type": alert_type,
        "chemical_id": chemical_id,
        "is_resolved": is_resolved,
        "created_at_dt": created_at_dt,
        "current_value": current_value,
        "instrument_id": instrument_id,
        "resolved_at_dt": resolved_at_dt,
        "threshold_value": threshold_value,
    }
    new_stock_alerts = models.StockAlerts(**record_to_be_added)
    db.add(new_stock_alerts)
    db.commit()
    db.refresh(new_stock_alerts)
    stock_alerts_inserted_record = new_stock_alerts.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_alerts_inserted_record": stock_alerts_inserted_record},
    }
    return res


async def put_stock_alerts_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStockAlertsId,
):
    id: str = raw_data.id
    chemical_id: Union[int, float] = raw_data.chemical_id
    instrument_id: Union[int, float] = raw_data.instrument_id
    alert_type: str = raw_data.alert_type
    threshold_value: float = raw_data.threshold_value
    current_value: float = raw_data.current_value
    is_resolved: Union[int, float] = raw_data.is_resolved
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StockAlerts)
    query = query.filter(and_(models.StockAlerts.id == id))
    stock_alerts_edited_record = query.first()

    if stock_alerts_edited_record:
        for key, value in {
            "id": id,
            "alert_type": alert_type,
            "chemical_id": chemical_id,
            "is_resolved": is_resolved,
            "created_at_dt": created_at_dt,
            "current_value": current_value,
            "instrument_id": instrument_id,
            "resolved_at_dt": resolved_at_dt,
            "threshold_value": threshold_value,
        }.items():
            setattr(stock_alerts_edited_record, key, value)

        db.commit()

        db.refresh(stock_alerts_edited_record)

        stock_alerts_edited_record = (
            stock_alerts_edited_record.to_dict()
            if hasattr(stock_alerts_edited_record, "to_dict")
            else vars(stock_alerts_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_alerts_edited_record": stock_alerts_edited_record},
    }
    return res


async def delete_stock_alerts_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockAlerts)
    query = query.filter(and_(models.StockAlerts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stock_alerts_deleted = record_to_delete.to_dict()
    else:
        stock_alerts_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_alerts_deleted": stock_alerts_deleted},
    }
    return res
