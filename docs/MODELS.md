# Database Models

Database schema and models for TymePay.

---

## Overview

TymePay uses **SQLModel** (SQLAlchemy + Pydantic) for:
- Type-safe database models
- Automatic validation
- Easy serialization for APIs

---

## Models

### User

Stores OAuth user information.

**File:** `app/models/user.py`

**Fields:**
- `id` (UUID) - Primary key
- `oauth_provider` (str) - "google" or "github"
- `oauth_user_id` (str) - Provider's user ID
- `name` (str) - Display name
- `email` (str, optional) - Email address
- `profile_picture` (str, optional) - Profile image URL
- `created_at` (datetime) - Registration timestamp

**Indexes:**
- Composite index on `(oauth_provider, oauth_user_id)`

---

### Payout

Stores payout requests and statuses.

**File:** `app/models/payout.py`

**Fields:**
- `id` (UUID) - Primary key
- `user_id` (UUID) - Foreign key → User
- `amount` (Decimal) - Payment amount (max 10 digits, 2 decimals)
- `currency` (str) - 3-letter ISO 4217 code (USD, EUR, etc.)
- `status` (PayoutStatus) - Current status (enum)
- `provider_txn_id` (str, optional) - Provider's transaction ID
- `created_at` (datetime) - Creation timestamp
- `updated_at` (datetime) - Last update timestamp

**Indexes:**
- `user_id` - Fast user payout queries
- `status` - Filter by status
- `created_at` - Chronological ordering

---

## Payout Status

**File:** `app/models/payout.py`

```python
class PayoutStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
```

**Status Flow:**
```
pending → processing → completed
                    ↘ failed
```

**Descriptions:**
- `pending` - Payout created, not sent to provider
- `processing` - Sent to provider, payment in progress
- `completed` - Payment successfully completed
- `failed` - Payment processing failed

---

## Relationships

```
User (1) ─────< (N) Payout
```

- One user can have many payouts
- Each payout belongs to exactly one user
- Foreign key: `Payout.user_id` → `User.id`

---

## Schemas

### User Schemas

**File:** `app/schemas/user.py`

#### UserRead (Response)
```python
{
  "id": "uuid",
  "name": "string",
  "email": "string",
  "profile_picture": "string",
  "oauth_provider": "string",
  "created_at": "datetime"
}
```

#### UserCreate (Internal)
```python
{
  "oauth_provider": "string",
  "oauth_user_id": "string",
  "name": "string",
  "email": "string",  # optional
  "profile_picture": "string"  # optional
}
```

---

### Payout Schemas

**File:** `app/schemas/payout.py`

#### PayoutCreate (Request)
```python
{
  "amount": "100.00",  # String to avoid float errors
  "currency": "USD"    # 3 uppercase letters
}
```

**Validation:**
- `amount`: Positive, max 10 digits, 2 decimals
- `currency`: Exactly 3 uppercase letters

#### PayoutRead (Response)
```python
{
  "id": "uuid",
  "user_id": "uuid",
  "amount": "100.00",
  "currency": "USD",
  "status": "pending",
  "provider_txn_id": "txn_123",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

---

## Database Operations

### Create Payout

```python
from decimal import Decimal
from app.models.payout import Payout, PayoutStatus

payout = Payout(
    user_id=user.id,
    amount=Decimal("100.00"),
    currency="USD",
    status=PayoutStatus.PENDING
)
session.add(payout)
session.commit()
session.refresh(payout)
```

### Get User Payouts

```python
from sqlmodel import select

statement = (
    select(Payout)
    .where(Payout.user_id == user_id)
    .order_by(Payout.created_at.desc())
)
payouts = session.exec(statement).all()
```

### Update Status

```python
from datetime import datetime

payout = session.get(Payout, payout_id)
payout.status = PayoutStatus.COMPLETED
payout.updated_at = datetime.utcnow()
session.add(payout)
session.commit()
```

### Pagination

```python
page = 1
page_size = 10
offset = (page - 1) * page_size

statement = (
    select(Payout)
    .offset(offset)
    .limit(page_size)
)
payouts = session.exec(statement).all()
```

---

## Best Practices

### 1. Use Decimal for Money

```python
# ✅ Good - Precise
amount: Decimal = Decimal("100.00")

# ❌ Avoid - Float errors
amount: float = 100.00
```

### 2. Always Update Timestamp

```python
payout.status = PayoutStatus.COMPLETED
payout.updated_at = datetime.utcnow()  # Important!
session.commit()
```

### 3. Use Transactions

```python
try:
    session.add(payout)
    session.commit()
    session.refresh(payout)
except Exception as e:
    session.rollback()
    raise
```

### 4. Validate Input

```python
@validator('currency')
def validate_currency(cls, v):
    if not re.match(r'^[A-Z]{3}$', v):
        raise ValueError('Invalid currency')
    return v
```

---

## Database Initialization

Tables are created automatically on startup.

Manual initialization:

```bash
python -m app.db.init_db
```

---

## Testing

### Seed Test Data

```bash
python seed.py
```

Creates:
- 4 test users
- 12+ sample payouts
- Multiple currencies and statuses

See [Seeding Guide](SEEDING.md) for details.

---

[← Back to Documentation](README.md)
