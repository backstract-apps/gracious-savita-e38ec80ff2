from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class ChatMessages(BaseModel):
    request_id: Optional[Union[int, float]]=None
    sender_id: Optional[Union[int, float]]=None
    message_content: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None


class ReadChatMessages(BaseModel):
    request_id: Optional[Union[int, float]]=None
    sender_id: Optional[Union[int, float]]=None
    message_content: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Payments(BaseModel):
    request_id: Optional[Union[int, float]]=None
    payer_id: Optional[Union[int, float]]=None
    payee_id: Optional[Union[int, float]]=None
    amount_cents: Optional[Union[int, float]]=None
    platform_commission_cents: Optional[Union[int, float]]=None
    payment_method: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPayments(BaseModel):
    request_id: Optional[Union[int, float]]=None
    payer_id: Optional[Union[int, float]]=None
    payee_id: Optional[Union[int, float]]=None
    amount_cents: Optional[Union[int, float]]=None
    platform_commission_cents: Optional[Union[int, float]]=None
    payment_method: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    phone: Optional[str]=None
    role: str
    full_name: Optional[str]=None
    profile_photo_url: Optional[str]=None
    is_student_verified: Optional[Union[int, float]]=None
    is_id_verified: Optional[Union[int, float]]=None
    average_rating: Optional[float]=None
    account_status: Optional[str]=None
    wallet_balance_cents: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    phone: Optional[str]=None
    role: str
    full_name: Optional[str]=None
    profile_photo_url: Optional[str]=None
    is_student_verified: Optional[Union[int, float]]=None
    is_id_verified: Optional[Union[int, float]]=None
    average_rating: Optional[float]=None
    account_status: Optional[str]=None
    wallet_balance_cents: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Reviews(BaseModel):
    request_id: Optional[Union[int, float]]=None
    reviewer_id: Optional[Union[int, float]]=None
    reviewee_id: Optional[Union[int, float]]=None
    rating: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadReviews(BaseModel):
    request_id: Optional[Union[int, float]]=None
    reviewer_id: Optional[Union[int, float]]=None
    reviewee_id: Optional[Union[int, float]]=None
    rating: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ServiceRequests(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    helper_id: Optional[Union[int, float]]=None
    service_category: Optional[str]=None
    location_lat: Optional[float]=None
    location_long: Optional[float]=None
    location_address: Optional[str]=None
    description: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    estimated_cost_cents: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None


class ReadServiceRequests(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    helper_id: Optional[Union[int, float]]=None
    service_category: Optional[str]=None
    location_lat: Optional[float]=None
    location_long: Optional[float]=None
    location_address: Optional[str]=None
    description: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    estimated_cost_cents: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    completed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SosIncidents(BaseModel):
    request_id: Optional[Union[int, float]]=None
    triggered_by_user_id: Optional[Union[int, float]]=None
    location_lat: Optional[float]=None
    location_long: Optional[float]=None
    status: Optional[str]=None
    resolved_at_dt: Optional[Any]=None
    triggered_at_dt: Optional[Any]=None


class ReadSosIncidents(BaseModel):
    request_id: Optional[Union[int, float]]=None
    triggered_by_user_id: Optional[Union[int, float]]=None
    location_lat: Optional[float]=None
    location_long: Optional[float]=None
    status: Optional[str]=None
    resolved_at_dt: Optional[Any]=None
    triggered_at_dt: Optional[Any]=None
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


class VerificationDocuments(BaseModel):
    user_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    document_url: Optional[str]=None
    status: Optional[str]=None
    reviewed_by_admin_id: Optional[Union[int, float]]=None
    submitted_at_dt: Optional[Any]=None
    reviewed_at_dt: Optional[Any]=None


class ReadVerificationDocuments(BaseModel):
    user_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    document_url: Optional[str]=None
    status: Optional[str]=None
    reviewed_by_admin_id: Optional[Union[int, float]]=None
    submitted_at_dt: Optional[Any]=None
    reviewed_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostChatMessages(BaseModel):
    request_id: Optional[Union[int, float]]=None
    sender_id: Optional[Union[int, float]]=None
    message_content: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutChatMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    request_id: Optional[Union[int, float]]=None
    sender_id: Optional[Union[int, float]]=None
    message_content: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    sent_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPayments(BaseModel):
    request_id: Optional[Union[int, float]]=None
    payer_id: Optional[Union[int, float]]=None
    payee_id: Optional[Union[int, float]]=None
    amount_cents: Optional[Union[int, float]]=None
    platform_commission_cents: Optional[Union[int, float]]=None
    payment_method: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentsId(BaseModel):
    id: str = Field(..., max_length=100)
    request_id: Optional[Union[int, float]]=None
    payer_id: Optional[Union[int, float]]=None
    payee_id: Optional[Union[int, float]]=None
    amount_cents: Optional[Union[int, float]]=None
    platform_commission_cents: Optional[Union[int, float]]=None
    payment_method: Optional[str]=None
    razorpay_order_id: Optional[str]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostServiceRequests(BaseModel):
    customer_id: Optional[Union[int, float]]=None
    helper_id: Optional[Union[int, float]]=None
    service_category: Optional[str]=None
    location_lat: Optional[Any]=None
    location_long: Optional[Any]=None
    location_address: Optional[str]=None
    description: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    estimated_cost_cents: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServiceRequestsId(BaseModel):
    id: str = Field(..., max_length=100)
    customer_id: Optional[Union[int, float]]=None
    helper_id: Optional[Union[int, float]]=None
    service_category: Optional[str]=None
    location_lat: Optional[Any]=None
    location_long: Optional[Any]=None
    location_address: Optional[str]=None
    description: Optional[str]=None
    duration_minutes: Optional[Union[int, float]]=None
    estimated_cost_cents: Optional[Union[int, float]]=None
    status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None
    completed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSosIncidents(BaseModel):
    request_id: Optional[Union[int, float]]=None
    triggered_by_user_id: Optional[Union[int, float]]=None
    location_lat: Optional[Any]=None
    location_long: Optional[Any]=None
    status: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    triggered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSosIncidentsId(BaseModel):
    id: str = Field(..., max_length=100)
    request_id: Optional[Union[int, float]]=None
    triggered_by_user_id: Optional[Union[int, float]]=None
    location_lat: Optional[Any]=None
    location_long: Optional[Any]=None
    status: Optional[str]=None
    resolved_at_dt: Optional[str]=None
    triggered_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVerificationDocuments(BaseModel):
    user_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    document_url: Optional[str]=None
    status: Optional[str]=None
    reviewed_by_admin_id: Optional[Union[int, float]]=None
    submitted_at_dt: Optional[str]=None
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVerificationDocumentsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    document_url: Optional[str]=None
    status: Optional[str]=None
    reviewed_by_admin_id: Optional[Union[int, float]]=None
    submitted_at_dt: Optional[str]=None
    reviewed_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    phone: Optional[str]=None
    role: str = Field(..., max_length=20)
    full_name: Optional[str]=None
    profile_photo_url: Optional[str]=None
    is_student_verified: Optional[Union[int, float]]=None
    is_id_verified: Optional[Union[int, float]]=None
    average_rating: Optional[Any]=None
    account_status: Optional[str]=None
    wallet_balance_cents: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    phone: Optional[str]=None
    role: str = Field(..., max_length=20)
    full_name: Optional[str]=None
    profile_photo_url: Optional[str]=None
    is_student_verified: Optional[Union[int, float]]=None
    is_id_verified: Optional[Union[int, float]]=None
    average_rating: Optional[Any]=None
    account_status: Optional[str]=None
    wallet_balance_cents: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostReviews(BaseModel):
    request_id: Optional[Union[int, float]]=None
    reviewer_id: Optional[Union[int, float]]=None
    reviewee_id: Optional[Union[int, float]]=None
    rating: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutReviewsId(BaseModel):
    id: str = Field(..., max_length=100)
    request_id: Optional[Union[int, float]]=None
    reviewer_id: Optional[Union[int, float]]=None
    reviewee_id: Optional[Union[int, float]]=None
    rating: Optional[Union[int, float]]=None
    comment: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPaymentsIdQueryParams(BaseModel):
    """Query parameter validation for get_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteChatMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_chat_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServiceRequestsIdQueryParams(BaseModel):
    """Query parameter validation for get_service_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServiceRequestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_requests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSosIncidentsIdQueryParams(BaseModel):
    """Query parameter validation for get_sos_incidents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSosIncidentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sos_incidents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVerificationDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for get_verification_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVerificationDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_verification_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetReviewsIdQueryParams(BaseModel):
    """Query parameter validation for get_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteReviewsIdQueryParams(BaseModel):
    """Query parameter validation for delete_reviews_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
