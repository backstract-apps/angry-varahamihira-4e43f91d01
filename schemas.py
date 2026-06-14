from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ChemicalGhsPictograms(BaseModel):
    chemical_id: int
    pictogram_code: str
    pictogram_label: Optional[str]=None


class ReadChemicalGhsPictograms(BaseModel):
    chemical_id: int
    pictogram_code: str
    pictogram_label: Optional[str]=None
    class Config:
        from_attributes = True


class Chemicals(BaseModel):
    name: str
    cas_number: Optional[str]=None
    formula: Optional[str]=None
    concentration: Optional[str]=None
    quantity_in_stock: float
    unit: str
    storage_location: Optional[str]=None
    expiry_date_dt: Optional[Any]=None
    ghs_hazard_classes: Optional[str]=None
    sds_document_url: Optional[str]=None
    minimum_stock_threshold: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadChemicals(BaseModel):
    name: str
    cas_number: Optional[str]=None
    formula: Optional[str]=None
    concentration: Optional[str]=None
    quantity_in_stock: float
    unit: str
    storage_location: Optional[str]=None
    expiry_date_dt: Optional[Any]=None
    ghs_hazard_classes: Optional[str]=None
    sds_document_url: Optional[str]=None
    minimum_stock_threshold: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class InstrumentConditionHistory(BaseModel):
    instrument_id: int
    previous_status: Optional[str]=None
    new_status: str
    changed_by_user_id: int
    notes: Optional[str]=None
    changed_at_dt: Any


class ReadInstrumentConditionHistory(BaseModel):
    instrument_id: int
    previous_status: Optional[str]=None
    new_status: str
    changed_by_user_id: int
    notes: Optional[str]=None
    changed_at_dt: Any
    class Config:
        from_attributes = True


class Instruments(BaseModel):
    name: str
    category: str
    quantity_total: int
    quantity_available: int
    condition_status: str
    location: Optional[str]=None
    last_calibration_date: Optional[str]=None
    custodian_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadInstruments(BaseModel):
    name: str
    category: str
    quantity_total: int
    quantity_available: int
    condition_status: str
    location: Optional[str]=None
    last_calibration_date: Optional[str]=None
    custodian_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    title: str
    message: str
    notification_type: str
    reference_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    is_read: int
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    title: str
    message: str
    notification_type: str
    reference_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    is_read: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SdsAcknowledgments(BaseModel):
    sds_document_id: int
    user_id: int
    acknowledged_at_dt: Any


class ReadSdsAcknowledgments(BaseModel):
    sds_document_id: int
    user_id: int
    acknowledged_at_dt: Any
    class Config:
        from_attributes = True


class SdsDocuments(BaseModel):
    chemical_id: int
    version: str
    document_url: str
    uploaded_by_user_id: int
    is_current: int
    uploaded_at_dt: Optional[Any]=None


class ReadSdsDocuments(BaseModel):
    chemical_id: int
    version: str
    document_url: str
    uploaded_by_user_id: int
    is_current: int
    uploaded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StockAlerts(BaseModel):
    chemical_id: Optional[Union[int, float]]=None
    instrument_id: Optional[Union[int, float]]=None
    alert_type: str
    threshold_value: Optional[float]=None
    current_value: Optional[float]=None
    is_resolved: int
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadStockAlerts(BaseModel):
    chemical_id: Optional[Union[int, float]]=None
    instrument_id: Optional[Union[int, float]]=None
    alert_type: str
    threshold_value: Optional[float]=None
    current_value: Optional[float]=None
    is_resolved: int
    resolved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SupplyRequests(BaseModel):
    requester_user_id: int
    item_type: str
    item_id: int
    quantity_requested: float
    unit: Optional[str]=None
    justification: Optional[str]=None
    status: str
    reviewed_by_user_id: Optional[Union[int, float]]=None
    reviewed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSupplyRequests(BaseModel):
    requester_user_id: int
    item_type: str
    item_id: int
    quantity_requested: float
    unit: Optional[str]=None
    justification: Optional[str]=None
    status: str
    reviewed_by_user_id: Optional[Union[int, float]]=None
    reviewed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UsageLogs(BaseModel):
    experiment_name: str
    user_id: int
    chemical_id: Optional[Union[int, float]]=None
    instrument_id: Optional[Union[int, float]]=None
    quantity_used: Optional[float]=None
    unit: Optional[str]=None
    notes: Optional[str]=None
    logged_at_dt: Any


class ReadUsageLogs(BaseModel):
    experiment_name: str
    user_id: int
    chemical_id: Optional[Union[int, float]]=None
    instrument_id: Optional[Union[int, float]]=None
    quantity_used: Optional[float]=None
    unit: Optional[str]=None
    notes: Optional[str]=None
    logged_at_dt: Any
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostInstruments(BaseModel):
    name: str = Field(..., max_length=255)
    category: str = Field(..., max_length=50)
    quantity_total: int = Field(...)
    quantity_available: int = Field(...)
    condition_status: str = Field(..., max_length=30)
    location: Optional[str]=None
    last_calibration_date: Optional[str]=None
    custodian_user_id: Optional[int]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInstrumentsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    category: str = Field(..., max_length=50)
    quantity_total: Union[int, float] = Field(...)
    quantity_available: Union[int, float] = Field(...)
    condition_status: str = Field(..., max_length=30)
    location: Optional[str]=None
    last_calibration_date: Optional[str]=None
    custodian_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    message: str = Field(..., max_length=100)
    notification_type: str = Field(..., max_length=50)
    reference_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=255)
    message: str = Field(..., max_length=100)
    notification_type: str = Field(..., max_length=50)
    reference_type: Optional[str]=None
    reference_id: Optional[Union[int, float]]=None
    is_read: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSdsAcknowledgments(BaseModel):
    sds_document_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    acknowledged_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutSdsAcknowledgmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    sds_document_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    acknowledged_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInstrumentConditionHistory(BaseModel):
    instrument_id: Union[int, float] = Field(...)
    previous_status: Optional[str]=None
    new_status: str = Field(..., max_length=30)
    changed_by_user_id: Union[int, float] = Field(...)
    notes: Optional[str]=None
    changed_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutInstrumentConditionHistoryId(BaseModel):
    id: str = Field(..., max_length=100)
    instrument_id: Union[int, float] = Field(...)
    previous_status: Optional[str]=None
    new_status: str = Field(..., max_length=30)
    changed_by_user_id: Union[int, float] = Field(...)
    notes: Optional[str]=None
    changed_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostChemicals(BaseModel):
    name: str = Field(..., max_length=255)
    cas_number: Optional[str]=None
    formula: Optional[str]=None
    concentration: Optional[str]=None
    quantity_in_stock: Any = Field(...)
    unit: str = Field(..., max_length=20)
    storage_location: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    ghs_hazard_classes: Optional[str]=None
    sds_document_url: Optional[str]=None
    minimum_stock_threshold: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChemicalsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    cas_number: Optional[str]=None
    formula: Optional[str]=None
    concentration: Optional[str]=None
    quantity_in_stock: Any = Field(...)
    unit: str = Field(..., max_length=20)
    storage_location: Optional[str]=None
    expiry_date_dt: Optional[str]=None
    ghs_hazard_classes: Optional[str]=None
    sds_document_url: Optional[str]=None
    minimum_stock_threshold: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSupplyRequests(BaseModel):
    requester_user_id: Union[int, float] = Field(...)
    item_type: str = Field(..., max_length=20)
    item_id: Union[int, float] = Field(...)
    quantity_requested: Any = Field(...)
    unit: Optional[str]=None
    justification: Optional[str]=None
    status: str = Field(..., max_length=20)
    reviewed_by_user_id: Optional[Union[int, float]]=None
    reviewed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSupplyRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    requester_user_id: Union[int, float] = Field(...)
    item_type: str = Field(..., max_length=20)
    item_id: Union[int, float] = Field(...)
    quantity_requested: Any = Field(...)
    unit: Optional[str]=None
    justification: Optional[str]=None
    status: str = Field(..., max_length=20)
    reviewed_by_user_id: Optional[Union[int, float]]=None
    reviewed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSdsDocuments(BaseModel):
    chemical_id: Union[int, float] = Field(...)
    version: str = Field(..., max_length=20)
    document_url: str = Field(..., max_length=500)
    uploaded_by_user_id: Union[int, float] = Field(...)
    is_current: Union[int, float] = Field(...)
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSdsDocumentsId(BaseModel):
    id: str = Field(..., max_length=100)
    chemical_id: Union[int, float] = Field(...)
    version: str = Field(..., max_length=20)
    document_url: str = Field(..., max_length=500)
    uploaded_by_user_id: Union[int, float] = Field(...)
    is_current: Union[int, float] = Field(...)
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsageLogs(BaseModel):
    experiment_name: str = Field(..., max_length=255)
    user_id: Union[int, float] = Field(...)
    chemical_id: Optional[Union[int, float]]=None
    instrument_id: Optional[Union[int, float]]=None
    quantity_used: Optional[Any]=None
    unit: Optional[str]=None
    notes: Optional[str]=None
    logged_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUsageLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    experiment_name: str = Field(..., max_length=255)
    user_id: Union[int, float] = Field(...)
    chemical_id: Optional[Union[int, float]]=None
    instrument_id: Optional[Union[int, float]]=None
    quantity_used: Optional[Any]=None
    unit: Optional[str]=None
    notes: Optional[str]=None
    logged_at_dt: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostChemicalGhsPictograms(BaseModel):
    chemical_id: Union[int, float] = Field(...)
    pictogram_code: str = Field(..., max_length=50)
    pictogram_label: Optional[str]=None

    class Config:
        from_attributes = True



class PutChemicalGhsPictogramsId(BaseModel):
    id: str = Field(..., max_length=100)
    chemical_id: Union[int, float] = Field(...)
    pictogram_code: str = Field(..., max_length=50)
    pictogram_label: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostStockAlerts(BaseModel):
    chemical_id: Optional[Union[int, float]]=None
    instrument_id: Optional[Union[int, float]]=None
    alert_type: str = Field(..., max_length=30)
    threshold_value: Optional[Any]=None
    current_value: Optional[Any]=None
    is_resolved: Union[int, float] = Field(...)
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStockAlertsId(BaseModel):
    id: str = Field(..., max_length=100)
    chemical_id: Optional[Union[int, float]]=None
    instrument_id: Optional[Union[int, float]]=None
    alert_type: str = Field(..., max_length=30)
    threshold_value: Optional[Any]=None
    current_value: Optional[Any]=None
    is_resolved: Union[int, float] = Field(...)
    resolved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetInstrumentsIdQueryParams(BaseModel):
    """Query parameter validation for get_instruments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInstrumentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_instruments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSdsAcknowledgmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_sds_acknowledgments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSdsAcknowledgmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sds_acknowledgments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStockAlertsIdQueryParams(BaseModel):
    """Query parameter validation for get_stock_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInstrumentConditionHistoryIdQueryParams(BaseModel):
    """Query parameter validation for get_instrument_condition_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChemicalsIdQueryParams(BaseModel):
    """Query parameter validation for get_chemicals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChemicalsIdQueryParams(BaseModel):
    """Query parameter validation for delete_chemicals_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSupplyRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_supply_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInstrumentConditionHistoryIdQueryParams(BaseModel):
    """Query parameter validation for delete_instrument_condition_history_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSdsDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for get_sds_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSdsDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sds_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsageLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_usage_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsageLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_usage_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetChemicalGhsPictogramsIdQueryParams(BaseModel):
    """Query parameter validation for get_chemical_ghs_pictograms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChemicalGhsPictogramsIdQueryParams(BaseModel):
    """Query parameter validation for delete_chemical_ghs_pictograms_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSupplyRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_supply_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStockAlertsIdQueryParams(BaseModel):
    """Query parameter validation for delete_stock_alerts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
