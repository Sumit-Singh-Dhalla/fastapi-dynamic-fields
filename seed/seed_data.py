"""
Seed sample nested field data.
Run with:  python -m seed.seed_data
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.models.models import Base, Field
from core.utils.clients import SessionLocal, engine

SEED = [
    {
        "name": "personal_details",
        "label": "Personal Details",
        "type": "text",
        "children": [
            {"name": "full_name",     "label": "Full Name",     "type": "text"},
            {"name": "date_of_birth", "label": "Date of Birth", "type": "date"},
            {"name": "email",         "label": "Email Address", "type": "email"},
            {
                "name": "address",
                "label": "Address",
                "type": "text",
                "children": [
                    {"name": "street",  "label": "Street",  "type": "text"},
                    {"name": "city",    "label": "City",    "type": "text"},
                    {"name": "state",   "label": "State",   "type": "text"},
                    {"name": "pincode", "label": "Pincode", "type": "number"},
                    {"name": "country", "label": "Country", "type": "text", "value": "India"},
                ],
            },
        ],
    },
    {
        "name": "employment_details",
        "label": "Employment Details",
        "type": "text",
        "children": [
            {"name": "company_name",    "label": "Company Name",    "type": "text"},
            {"name": "designation",     "label": "Designation",     "type": "text"},
            {"name": "monthly_salary",  "label": "Monthly Salary",  "type": "number"},
            {"name": "employment_type", "label": "Employment Type", "type": "select"},
        ],
    },
    {
        "name": "loan_details",
        "label": "Loan Details",
        "type": "text",
        "children": [
            {"name": "loan_amount",   "label": "Loan Amount",   "type": "number"},
            {"name": "loan_type",     "label": "Loan Type",     "type": "select"},
            {"name": "interest_rate", "label": "Interest Rate", "type": "number"},
            {
                "name": "collateral",
                "label": "Collateral",
                "type": "text",
                "children": [
                    {"name": "collateral_type", "label": "Collateral Type", "type": "select"},
                    {"name": "property_value",  "label": "Property Value",  "type": "number"},
                    {"name": "securities",      "label": "Securities",      "type": "text"},
                ],
            },
        ],
    },
]


def _insert(session, record: dict, parent_id=None):
    children = record.pop("children", [])
    field = Field(**record, parent_id=parent_id)
    session.add(field)
    session.flush()
    for child in children:
        _insert(session, dict(child), parent_id=field.id)


def seed():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    try:
        if session.query(Field).count() > 0:
            print("Database already has data — skipping seed.")
            return
        for record in SEED:
            _insert(session, dict(record))
        session.commit()
        total = session.query(Field).count()
        print(f"Seed complete — {total} fields created.")
    except Exception as exc:
        session.rollback()
        print(f"Seed failed: {exc}")
        raise
    finally:
        session.close()


if __name__ == "__main__":
    seed()
