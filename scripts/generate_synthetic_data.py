import json
import random
import sys
from pathlib import Path
from datetime import date, timedelta

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from app.schemas.data_models import Vendor, Invoice, Expense

# Fixed seed for reproducibility
random.seed(42)

# Create output folder if it doesn't exist
STRUCTURED_DIR = Path("data/structured")
STRUCTURED_DIR.mkdir(parents=True, exist_ok=True)

VENDORS = [
    "CloudCore",
    "TravelEase",
    "OfficeHub",
    "TechNova",
    "DataSphere",
    "SecureNet",
    "BrightPrint",
    "GreenEnergy",
    "QuickShip",
    "LegalWorks",
]

CATEGORIES = [
    "Software",
    "Travel",
    "Office Supplies",
    "IT",
    "Utilities",
]
EMPLOYEES = [
    "Alice Johnson",
    "Bob Smith",
    "Carol Davis",
    "David Lee",
    "Eva Brown",
    "Frank Wilson",
    "Grace Taylor",
    "Henry Adams",
]

DEPARTMENTS = [
    "Engineering",
    "Finance",
    "HR",
    "Marketing",
    "Sales",
]

EXPENSE_CATEGORIES = [
    "Travel",
    "Meals",
    "Software",
    "Office Supplies",
    "Training",
]


def generate_vendors():
    vendors = []

    for i, name in enumerate(VENDORS, start=1):
        vendor = Vendor(
            vendor_id=f"VEN-{i:03}",
            name=name,
            category=random.choice(CATEGORIES),
            payment_terms=random.choice(["Net 15", "Net 30", "Net 45"]),
            contact_email=f"contact@{name.lower()}.com",
        )

        vendors.append(vendor.model_dump())

    return vendors

def generate_invoices():
    invoices = []

    today = date.today()

    for i in range(1, 16):
        issue_date = today - timedelta(days=random.randint(20, 90))
        due_date = issue_date + timedelta(days=30)

        # Ensure at least 3 overdue invoices
        if i <= 3:
            status = "Overdue"
            due_date = today - timedelta(days=random.randint(1, 20))
        else:
            status = random.choice(["Paid", "Pending"])

        invoice = Invoice(
            invoice_id=f"INV-{i:04}",
            vendor=random.choice(VENDORS),
            amount=round(random.uniform(1000, 25000), 2),
            currency="USD",
            category=random.choice(CATEGORIES),
            issue_date=str(issue_date),
            due_date=str(due_date),
            status=status,
        )

        invoices.append(invoice.model_dump())

    return invoices

def generate_expenses():
    expenses = []

    today = date.today()

    for i in range(1, 21):

        if i <= 3:
            status = "Pending"
        else:
            status = random.choice(
                [
                    "Approved",
                    "Rejected",
                    "Pending",
                ]
            )

        expense = Expense(
            expense_id=f"EXP-{i:04}",
            employee=random.choice(EMPLOYEES),
            department=random.choice(DEPARTMENTS),
            amount=round(random.uniform(25, 1500), 2),
            category=random.choice(EXPENSE_CATEGORIES),
            description=f"Expense claim {i}",
            submitted_date=str(
                today - timedelta(days=random.randint(1, 40))
            ),
            status=status,
        )

        expenses.append(expense.model_dump())

    return expenses


vendors = generate_vendors()

with open(STRUCTURED_DIR / "vendors.json", "w") as f:
    json.dump(vendors, f, indent=4)

print("✅ vendors.json generated successfully")
invoices = generate_invoices()

with open(STRUCTURED_DIR / "invoices.json", "w") as f:
    json.dump(invoices, f, indent=4)

print("✅ invoices.json generated successfully")

expenses = generate_expenses()

with open(STRUCTURED_DIR / "expenses.json", "w") as f:
    json.dump(expenses, f, indent=4)

print("✅ expenses.json generated successfully")