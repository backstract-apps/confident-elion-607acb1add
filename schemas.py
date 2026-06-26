from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AdminAccounts(BaseModel):
    email: str
    password: str
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadAdminAccounts(BaseModel):
    email: str
    password: str
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Documents(BaseModel):
    vendor_profile_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    file_url: str
    file_name: Optional[str]=None
    file_size: Optional[Union[int, float]]=None
    verification_status: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None
    verified_at_dt: Optional[Any]=None


class ReadDocuments(BaseModel):
    vendor_profile_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    file_url: str
    file_name: Optional[str]=None
    file_size: Optional[Union[int, float]]=None
    verification_status: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None
    verified_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    message: str
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    message: str
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Products(BaseModel):
    store_id: Optional[Union[int, float]]=None
    product_name: str
    description: Optional[str]=None
    price_cents: int
    inventory_count: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProducts(BaseModel):
    store_id: Optional[Union[int, float]]=None
    product_name: str
    description: Optional[str]=None
    price_cents: int
    inventory_count: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SalesOrders(BaseModel):
    store_id: Optional[Union[int, float]]=None
    customer_email: Optional[str]=None
    total_cents: int
    order_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSalesOrders(BaseModel):
    store_id: Optional[Union[int, float]]=None
    customer_email: Optional[str]=None
    total_cents: int
    order_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Stores(BaseModel):
    user_id: Optional[Union[int, float]]=None
    store_name: str
    subdomain: str
    category: Optional[str]=None
    logo_url: Optional[str]=None
    banner_color: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadStores(BaseModel):
    user_id: Optional[Union[int, float]]=None
    store_name: str
    subdomain: str
    category: Optional[str]=None
    logo_url: Optional[str]=None
    banner_color: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Subscriptions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    tier: Optional[str]=None
    status: Optional[str]=None
    billing_cycle: Optional[str]=None
    start_date_dt: Optional[Any]=None
    renewal_date_dt: Optional[Any]=None
    amount: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSubscriptions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    tier: Optional[str]=None
    status: Optional[str]=None
    billing_cycle: Optional[str]=None
    start_date_dt: Optional[Any]=None
    renewal_date_dt: Optional[Any]=None
    amount: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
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


class VendorProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    business_name: str
    business_type: Optional[str]=None
    tax_id: Optional[str]=None
    business_address: Optional[str]=None
    contact_name: Optional[str]=None
    phone_number: Optional[str]=None
    approval_status: Optional[str]=None
    rejection_reason: Optional[str]=None
    registration_step: Optional[Union[int, float]]=None
    registration_complete: Optional[Union[int, float]]=None
    approved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadVendorProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    business_name: str
    business_type: Optional[str]=None
    tax_id: Optional[str]=None
    business_address: Optional[str]=None
    contact_name: Optional[str]=None
    phone_number: Optional[str]=None
    approval_status: Optional[str]=None
    rejection_reason: Optional[str]=None
    registration_step: Optional[Union[int, float]]=None
    registration_complete: Optional[Union[int, float]]=None
    approved_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostDocuments(BaseModel):
    vendor_profile_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    file_url: str = Field(..., max_length=100)
    file_name: Optional[str]=None
    file_size: Optional[Union[int, float]]=None
    verification_status: Optional[str]=None
    uploaded_at_dt: Optional[str]=None
    verified_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDocumentsId(BaseModel):
    id: str = Field(..., max_length=100)
    vendor_profile_id: Optional[Union[int, float]]=None
    document_type: Optional[str]=None
    file_url: str = Field(..., max_length=100)
    file_name: Optional[str]=None
    file_size: Optional[Union[int, float]]=None
    verification_status: Optional[str]=None
    uploaded_at_dt: Optional[str]=None
    verified_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSubscriptions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    tier: Optional[str]=None
    status: Optional[str]=None
    billing_cycle: Optional[str]=None
    start_date_dt: Optional[str]=None
    renewal_date_dt: Optional[str]=None
    amount: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSubscriptionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    tier: Optional[str]=None
    status: Optional[str]=None
    billing_cycle: Optional[str]=None
    start_date_dt: Optional[str]=None
    renewal_date_dt: Optional[str]=None
    amount: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProducts(BaseModel):
    store_id: Optional[Union[int, float]]=None
    product_name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price_cents: Union[int, float] = Field(...)
    inventory_count: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProductsId(BaseModel):
    id: str = Field(..., max_length=100)
    store_id: Optional[Union[int, float]]=None
    product_name: str = Field(..., max_length=255)
    description: Optional[str]=None
    price_cents: Union[int, float] = Field(...)
    inventory_count: Optional[Union[int, float]]=None
    is_active: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSalesOrders(BaseModel):
    store_id: Optional[Union[int, float]]=None
    customer_email: Optional[str]=None
    total_cents: Union[int, float] = Field(...)
    order_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSalesOrdersId(BaseModel):
    id: str = Field(..., max_length=100)
    store_id: Optional[Union[int, float]]=None
    customer_email: Optional[str]=None
    total_cents: Union[int, float] = Field(...)
    order_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVendorProfiles(BaseModel):
    user_id: Optional[Union[int, float]]=None
    business_name: str = Field(..., max_length=255)
    business_type: Optional[str]=None
    tax_id: Optional[str]=None
    business_address: Optional[str]=None
    contact_name: Optional[str]=None
    phone_number: Optional[str]=None
    approval_status: Optional[str]=None
    rejection_reason: Optional[str]=None
    registration_step: Optional[Union[int, float]]=None
    registration_complete: Optional[Union[int, float]]=None
    approved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVendorProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    business_name: str = Field(..., max_length=255)
    business_type: Optional[str]=None
    tax_id: Optional[str]=None
    business_address: Optional[str]=None
    contact_name: Optional[str]=None
    phone_number: Optional[str]=None
    approval_status: Optional[str]=None
    rejection_reason: Optional[str]=None
    registration_step: Optional[Union[int, float]]=None
    registration_complete: Optional[Union[int, float]]=None
    approved_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStores(BaseModel):
    user_id: Optional[Union[int, float]]=None
    store_name: str = Field(..., max_length=255)
    subdomain: str = Field(..., max_length=100)
    category: Optional[str]=None
    logo_url: Optional[str]=None
    banner_color: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStoresId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    store_name: str = Field(..., max_length=255)
    subdomain: str = Field(..., max_length=100)
    category: Optional[str]=None
    logo_url: Optional[str]=None
    banner_color: Optional[str]=None
    is_live: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNotifications(BaseModel):
    user_id: Optional[Union[int, float]]=None
    message: str = Field(..., max_length=100)
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    message: str = Field(..., max_length=100)
    notification_type: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAdminAccounts(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAdminAccountsId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for get_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDocumentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_documents_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for get_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSubscriptionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_subscriptions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSalesOrdersIdQueryParams(BaseModel):
    """Query parameter validation for get_sales_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProductsIdQueryParams(BaseModel):
    """Query parameter validation for get_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProductsIdQueryParams(BaseModel):
    """Query parameter validation for delete_products_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSalesOrdersIdQueryParams(BaseModel):
    """Query parameter validation for delete_sales_orders_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVendorProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_vendor_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVendorProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_vendor_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStoresIdQueryParams(BaseModel):
    """Query parameter validation for get_stores_id"""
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


class GetAdminAccountsIdQueryParams(BaseModel):
    """Query parameter validation for get_admin_accounts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAdminAccountsIdQueryParams(BaseModel):
    """Query parameter validation for delete_admin_accounts_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStoresIdQueryParams(BaseModel):
    """Query parameter validation for delete_stores_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
