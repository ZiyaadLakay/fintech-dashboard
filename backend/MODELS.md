# TymePay Data Models

This document describes the database models and schemas used in TymePay.

## Database Models (SQLModel)

### User Model

Located in `app/models/user.py`

Stores OAuth authenticated users.

**Fields:**
- `id`: UUID (Primary Key, auto-generated)
- `oauth_provider`: str (indexed) - OAuth provider name (e.g., "google", "github")
- `oauth_user_id`: str (indexed) - User ID from OAuth provider
- `name`: str - User's display name
- `email`: str | None (indexed) - User's email address (optional)
- `created_at`: datetime - Account creation timestamp (auto-generated)

**Table Name:** `users`

### Payout Model

Located in `app/models/payout.py`

Stores payout requests and their status.

**Fields:**
- `id`: UUID (Primary Key, auto-generated)
- `user_id`: UUID (Foreign Key → users.id, indexed) - User who created the payout
- `amount`: Decimal(10,2) - Payout amount
- `currency`: str(3) - Currency code (ISO 4217, e.g., "USD")
- `status`: PayoutStatus (indexed) - Current status (see enum below)
- `provider_txn_id`: str | None (indexed) - Transaction ID from payment provider
- `created_at`: datetime - Creation timestamp (auto-generated)
- `updated_at`: datetime - Last update timestamp (auto-generated)

**Table Name:** `payouts`

### PayoutStatus Enum

```python
class PayoutStatus(str, Enum):
    PENDING = "pending"       # Initial state
    PROCESSING = "processing" # Being processed by provider
    COMPLETED = "completed"   # Successfully completed
    FAILED = "failed"         # Processing failed
```

## API Schemas (Pydantic)

### User Schemas

Located in `app/schemas/user.py`

#### UserCreate
Used when creating a new user (typically during OAuth login).

```python
{
    "oauth_provider": "google",
    "oauth_user_id": "123456789",
    "name": "John Doe",
    "email": "john.doe@example.com"  # optional
}
```

#### UserRead
Used when returning user data from the API.

```python
{
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "oauth_provider": "google",
    "oauth_user_id": "123456789",
    "name": "John Doe",
    "email": "john.doe@example.com",
    "created_at": "2024-01-01T00:00:00Z"
}
```

### Payout Schemas

Located in `app/schemas/payout.py`

#### PayoutCreate
Used when creating a new payout request.

```python
{
    "amount": "100.00",
    "currency": "USD"
}
```

**Validations:**
- `amount`: Must be positive, max 10 digits with 2 decimal places
- `currency`: Must be exactly 3 uppercase letters (e.g., USD, EUR, GBP)

#### PayoutRead
Used when returning payout data from the API.

```python
{
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "user_id": "987fcdeb-51a2-43c1-9012-345678901234",
    "amount": "100.00",
    "currency": "USD",
    "status": "pending",
    "provider_txn_id": null,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
}
```

#### PayoutUpdate
Used when updating payout status (e.g., from webhooks).

```python
{
    "status": "completed",
    "provider_txn_id": "txn_1234567890"  # optional
}
```

## Database Schema

```sql
-- Users table
CREATE TABLE users (
    id UUID PRIMARY KEY,
    oauth_provider VARCHAR NOT NULL,
    oauth_user_id VARCHAR NOT NULL,
    name VARCHAR NOT NULL,
    email VARCHAR,
    created_at TIMESTAMP NOT NULL,
    
    -- Indexes
    CREATE INDEX idx_users_oauth_provider ON users(oauth_provider);
    CREATE INDEX idx_users_oauth_user_id ON users(oauth_user_id);
    CREATE INDEX idx_users_email ON users(email);
);

-- Payouts table
CREATE TABLE payouts (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id),
    amount DECIMAL(10,2) NOT NULL,
    currency VARCHAR(3) NOT NULL,
    status VARCHAR NOT NULL,
    provider_txn_id VARCHAR,
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    
    -- Indexes
    CREATE INDEX idx_payouts_user_id ON payouts(user_id);
    CREATE INDEX idx_payouts_status ON payouts(status);
    CREATE INDEX idx_payouts_provider_txn_id ON payouts(provider_txn_id);
);
```

## Usage Examples

### Creating a User

```python
from app.models.user import User
from app.db.base import get_session

# Create a new user
user = User(
    oauth_provider="google",
    oauth_user_id="123456789",
    name="John Doe",
    email="john.doe@example.com"
)

# Save to database
with next(get_session()) as session:
    session.add(user)
    session.commit()
    session.refresh(user)
    print(f"Created user: {user.id}")
```

### Creating a Payout

```python
from app.models.payout import Payout, PayoutStatus
from app.db.base import get_session
from decimal import Decimal

# Create a new payout
payout = Payout(
    user_id=user.id,
    amount=Decimal("100.00"),
    currency="USD",
    status=PayoutStatus.PENDING
)

# Save to database
with next(get_session()) as session:
    session.add(payout)
    session.commit()
    session.refresh(payout)
    print(f"Created payout: {payout.id}")
```

### Querying Payouts

```python
from app.models.payout import Payout, PayoutStatus
from app.db.base import get_session
from sqlmodel import select

# Get all pending payouts for a user
with next(get_session()) as session:
    statement = select(Payout).where(
        Payout.user_id == user_id,
        Payout.status == PayoutStatus.PENDING
    )
    payouts = session.exec(statement).all()
```

### Updating Payout Status

```python
from app.models.payout import PayoutStatus
from app.db.base import get_session
from datetime import datetime

# Update payout status
with next(get_session()) as session:
    payout = session.get(Payout, payout_id)
    if payout:
        payout.status = PayoutStatus.COMPLETED
        payout.provider_txn_id = "txn_1234567890"
        payout.updated_at = datetime.utcnow()
        session.add(payout)
        session.commit()
```

## Using with FastAPI

### Example Route with Schemas

```python
from fastapi import APIRouter, Depends
from sqlmodel import Session
from app.db.base import get_session
from app.schemas.payout import PayoutCreate, PayoutRead
from app.models.payout import Payout

router = APIRouter()

@router.post("/payouts", response_model=PayoutRead)
async def create_payout(
    payout_data: PayoutCreate,
    session: Session = Depends(get_session)
):
    """Create a new payout"""
    payout = Payout(
        user_id=current_user.id,  # From auth
        **payout_data.model_dump()
    )
    session.add(payout)
    session.commit()
    session.refresh(payout)
    return payout
```

## Model Registration

All models must be imported in `app/db/init_db.py` for SQLModel to create tables:

```python
# app/db/init_db.py
from app.models.user import User
from app.models.payout import Payout

def init_db() -> None:
    """Initialize database tables"""
    SQLModel.metadata.create_all(engine)
```

## Testing

### Create Test Data

```python
import pytest
from sqlmodel import Session, create_engine
from app.models.user import User
from app.models.payout import Payout, PayoutStatus
from decimal import Decimal

@pytest.fixture
def test_user(session: Session) -> User:
    user = User(
        oauth_provider="google",
        oauth_user_id="test_123",
        name="Test User",
        email="test@example.com"
    )
    session.add(user)
    session.commit()
    return user

def test_create_payout(session: Session, test_user: User):
    payout = Payout(
        user_id=test_user.id,
        amount=Decimal("100.00"),
        currency="USD"
    )
    session.add(payout)
    session.commit()
    
    assert payout.id is not None
    assert payout.status == PayoutStatus.PENDING
    assert payout.amount == Decimal("100.00")
```

## Next Steps

1. **Create Routes**: Implement API endpoints using these models
2. **Add Authentication**: Implement OAuth and protect routes
3. **Add Relationships**: Consider adding SQLModel relationships between User and Payout
4. **Add Migrations**: Use Alembic for database migrations
5. **Add Validation**: Implement business logic validation
6. **Add Tests**: Write comprehensive tests for models and schemas

## Related Files

- Models: `backend/app/models/`
- Schemas: `backend/app/schemas/`
- Database: `backend/app/db/`
- Config: `backend/app/core/config.py`

