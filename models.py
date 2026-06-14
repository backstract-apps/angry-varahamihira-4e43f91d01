from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class ChemicalGhsPictograms(Base):
    __tablename__ = "chemical_ghs_pictograms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    chemical_id = Column(Integer)
    pictogram_code = Column(String)
    pictogram_label = Column(String, nullable=True)


class Chemicals(Base):
    __tablename__ = "chemicals"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    cas_number = Column(String, nullable=True)
    formula = Column(String, nullable=True)
    concentration = Column(String, nullable=True)
    quantity_in_stock = Column(Float)
    unit = Column(String)
    storage_location = Column(String, nullable=True)
    expiry_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    ghs_hazard_classes = Column(String, nullable=True)
    sds_document_url = Column(String, nullable=True)
    minimum_stock_threshold = Column(Float, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class InstrumentConditionHistory(Base):
    __tablename__ = "instrument_condition_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    instrument_id = Column(Integer)
    previous_status = Column(String, nullable=True)
    new_status = Column(String)
    changed_by_user_id = Column(Integer)
    notes = Column(String, nullable=True)
    changed_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Instruments(Base):
    __tablename__ = "instruments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    category = Column(String)
    quantity_total = Column(Integer)
    quantity_available = Column(Integer)
    condition_status = Column(String)
    location = Column(String, nullable=True)
    last_calibration_date = Column(String, nullable=True)
    custodian_user_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    message = Column(String)
    notification_type = Column(String)
    reference_type = Column(String, nullable=True)
    reference_id = Column(Integer, nullable=True)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SdsAcknowledgments(Base):
    __tablename__ = "sds_acknowledgments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sds_document_id = Column(Integer)
    user_id = Column(Integer)
    acknowledged_at_dt = Column(DateTime, server_default=text_sql("now()"))


class SdsDocuments(Base):
    __tablename__ = "sds_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    chemical_id = Column(Integer)
    version = Column(String)
    document_url = Column(String)
    uploaded_by_user_id = Column(Integer)
    is_current = Column(Integer)
    uploaded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class StockAlerts(Base):
    __tablename__ = "stock_alerts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    chemical_id = Column(Integer, nullable=True)
    instrument_id = Column(Integer, nullable=True)
    alert_type = Column(String)
    threshold_value = Column(Float, nullable=True)
    current_value = Column(Float, nullable=True)
    is_resolved = Column(Integer)
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SupplyRequests(Base):
    __tablename__ = "supply_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    requester_user_id = Column(Integer)
    item_type = Column(String)
    item_id = Column(Integer)
    quantity_requested = Column(Float)
    unit = Column(String, nullable=True)
    justification = Column(String, nullable=True)
    status = Column(String)
    reviewed_by_user_id = Column(Integer, nullable=True)
    reviewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UsageLogs(Base):
    __tablename__ = "usage_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    experiment_name = Column(String)
    user_id = Column(Integer)
    chemical_id = Column(Integer, nullable=True)
    instrument_id = Column(Integer, nullable=True)
    quantity_used = Column(Float, nullable=True)
    unit = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    logged_at_dt = Column(DateTime, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


