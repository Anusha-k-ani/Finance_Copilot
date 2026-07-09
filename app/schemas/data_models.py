from pydantic import BaseModel, Field, EmailStr
from typing import Literal


class Invoice(BaseModel):
    invoice_id: str = Field(..., pattern=r"^INV-\d{4}$")
    vendor: str = Field(..., min_length=2)
    amount: float = Field(..., gt=0)
    currency: str = Field(..., min_length=3, max_length=3)
    category: str
    issue_date: str
    due_date: str
    status: Literal["Paid", "Pending", "Overdue"]


class Expense(BaseModel):
    expense_id: str = Field(..., pattern=r"^EXP-\d{4}$")
    employee: str
    department: str
    amount: float = Field(..., gt=0)
    category: str
    description: str
    submitted_date: str
    status: Literal["Approved", "Pending", "Rejected"]


class Vendor(BaseModel):
    vendor_id: str = Field(..., pattern=r"^VEN-\d{3}$")
    name: str
    category: str
    payment_terms: str
    contact_email: EmailStr


class EmiCalculationInput(BaseModel):
    principal: float = Field(..., gt=0)
    annual_rate: float = Field(..., gt=0)
    tenure_months: int = Field(..., gt=0)


class EmiCalculationOutput(BaseModel):
    monthly_emi: float
    total_payment: float
    total_interest: float


class InvoiceLookupInput(BaseModel):
    invoice_id: str


class InvoiceLookupOutput(BaseModel):
    invoice: Invoice | None


class ChatResponse(BaseModel):
    answer: str
    sources: list[str] = []
    tools_used: list[str] = []