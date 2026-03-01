from pydantic import BaseModel
from typing import List, Optional


class NewsletterSubscribeRequest(BaseModel):
    email: str

class NewsletterResponse(BaseModel):
    success: bool
    message: str

class ContactFormRequest(BaseModel):
    name: str
    email: str
    inquiryType: str
    subject: str
    message: str

class AdminLoginRequest(BaseModel):
    username: str
    password: str

class TrackingRequest(BaseModel):
    trackingNumber: str
    carrier: str = "USPS"

class OrderStatusUpdate(BaseModel):
    status: Optional[str] = None
    paymentStatus: Optional[str] = None

class AdminNoteRequest(BaseModel):
    note: str

class EmailBlastRequest(BaseModel):
    subject: str
    htmlBody: str

class EmailTemplateRequest(BaseModel):
    name: str
    subject: str
    htmlBody: str

class PromoCodeRequest(BaseModel):
    code: str
    discountType: str  # "percentage" or "fixed"
    discountValue: float
    minOrder: float = 0
    maxUses: int = 0  # 0 = unlimited
    expiresAt: Optional[str] = None

class OrderLookupRequest(BaseModel):
    orderId: str
    email: str

class CustomerRegisterRequest(BaseModel):
    email: str
    password: str
    firstName: str
    lastName: str

class CustomerLoginRequest(BaseModel):
    email: str
    password: str

class CustomerUpdateRequest(BaseModel):
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    phone: Optional[str] = None

class ReviewSubmitRequest(BaseModel):
    rating: int
    text: str
    productName: Optional[str] = None
    productId: Optional[str] = None

class LoyaltyRedeemRequest(BaseModel):
    points: int

class LoyaltySettingsRequest(BaseModel):
    pointsPerDollar: float = 1.0
    redemptionRate: float = 100.0
    minRedemption: int = 100
    enabled: bool = True
    tiers: Optional[List[dict]] = None

class LoyaltyAdjustRequest(BaseModel):
    email: str
    points: int
    note: str = ""

class SocialReferralClaimRequest(BaseModel):
    platform: str  # "tiktok" or "twitter"
    postUrl: str
    referralCode: Optional[str] = None

class GenerateWinnerCodeRequest(BaseModel):
    email: str
    contestCycleId: str

class BanIPRequest(BaseModel):
    ip_address: str
    reason: str = ""
