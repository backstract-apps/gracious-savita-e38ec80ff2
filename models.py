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




class ChatMessages(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    request_id = Column(Integer, nullable=True)
    sender_id = Column(Integer, nullable=True)
    message_content = Column(String, nullable=True)
    is_read = Column(Integer, nullable=True)
    sent_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Payments(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    request_id = Column(Integer, nullable=True)
    payer_id = Column(Integer, nullable=True)
    payee_id = Column(Integer, nullable=True)
    amount_cents = Column(Integer, nullable=True)
    platform_commission_cents = Column(Integer, nullable=True)
    payment_method = Column(String, nullable=True)
    razorpay_order_id = Column(String, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    phone = Column(String, nullable=True)
    role = Column(String)
    full_name = Column(String, nullable=True)
    profile_photo_url = Column(String, nullable=True)
    is_student_verified = Column(Integer, nullable=True)
    is_id_verified = Column(Integer, nullable=True)
    average_rating = Column(Float, nullable=True)
    account_status = Column(String, nullable=True)
    wallet_balance_cents = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Reviews(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    request_id = Column(Integer, nullable=True)
    reviewer_id = Column(Integer, nullable=True)
    reviewee_id = Column(Integer, nullable=True)
    rating = Column(Integer, nullable=True)
    comment = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ServiceRequests(Base):
    __tablename__ = "service_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, nullable=True)
    helper_id = Column(Integer, nullable=True)
    service_category = Column(String, nullable=True)
    location_lat = Column(Float, nullable=True)
    location_long = Column(Float, nullable=True)
    location_address = Column(String, nullable=True)
    description = Column(String, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    estimated_cost_cents = Column(Integer, nullable=True)
    status = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    completed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SosIncidents(Base):
    __tablename__ = "sos_incidents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    request_id = Column(Integer, nullable=True)
    triggered_by_user_id = Column(Integer, nullable=True)
    location_lat = Column(Float, nullable=True)
    location_long = Column(Float, nullable=True)
    status = Column(String, nullable=True)
    resolved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    triggered_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class VerificationDocuments(Base):
    __tablename__ = "verification_documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    document_type = Column(String, nullable=True)
    document_url = Column(String, nullable=True)
    status = Column(String, nullable=True)
    reviewed_by_admin_id = Column(Integer, nullable=True)
    submitted_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    reviewed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


