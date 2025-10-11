# TymePay Database Models

Complete documentation for database models and schemas used in the TymePay backend.

## Overview

TymePay uses SQLModel (built on SQLAlchemy and Pydantic) for database models. This provides:
- Type safety with Python type hints
- Automatic validation with Pydantic
- Database models that also work as Pydantic schemas
- Easy serialization for API responses

## Models

### User Model

Stores user information from OAuth providers.

**File**: `app/models/user.py`

```python
class User(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    oauth_provider: str  # "google" or "github"
    oauth_user_id: str   # Provider's user ID
    name: str
    email: Optional[str] = None
    profile_picture: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

**Fields:**
- `id`: Primary key (UUID)
- `oauth_provider`: Which OAuth provider (google, github)
- `oauth_user_id`: User ID from the OAuth provider
- `name`: Display name
- `email`: Email address (optional, depends on provider permissions)
- `profile_picture`: URL to profile image
- `created_at`: When the user first logged in

**Indexes:**
- Composite index on `(oauth_provider, oauth_user_id)` for fast lookups during login

### Payout Model

Stores payout requests and their statuses.

**File**: `app/models/payout.py`

```python
class Payout(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id")
    amount: Decimal = Field(max_digits=10, decimal_places=2)
    currency: str = Field(max_length=3)  # ISO 4217 (USD, EUR, etc.)
    status: PayoutStatus = Field(default=PayoutStatus.PENDING)
    provider_txn_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

**Fields:**
- `id`: Primary key (UUID)
- `user_id`: Foreign key to User table
- `amount`: Payout amount (max 10 digits, 2 decimal places)
- `currency`: 3-letter ISO 4217 currency code
- `status`: Current payout status (enum)
- `provider_txn_id`: Transaction ID from payment provider (nullable)
- `created_at`: When the payout was created
- `updated_at`: Last update timestamp

**Indexes:**
- Index on `user_id` for fast user payout queries
- Index on `status` for filtering by status
- Index on `created_at` for chronological ordering

### Payout Status Enum

**File**: `app/models/payout.py`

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

**Status Descriptions:**
- `PENDING`: Payout created but not yet sent to provider
- `PROCESSING`: Sent to provider, payment in progress
- `COMPLETED`: Payment successfully completed
- `FAILED`: Payment processing failed

## Schemas

Pydantic schemas for API requests and responses.

### User Schemas

**File**: `app/schemas/user.py`

#### UserRead
Response schema for user data:

```python
class UserRead(BaseModel):
    id: UUID
    name: str
    email: Optional[str]
    profile_picture: Optional[str]
    oauth_provider: str
    created_at: datetime
```

#### UserCreate
Request schema for creating users (internal use):

```python
class UserCreate(BaseModel):
    oauth_provider: str
    oauth_user_id: str
    name: str
    email: Optional[str] = None
    profile_picture: Optional[str] = None
```

### Payout Schemas

**File**: `app/schemas/payout.py`

#### PayoutCreate
Request schema for creating a payout:

```python
class PayoutCreate(BaseModel):
    amount: str  # String to avoid floating point issues
    currency: str  # 3-letter ISO code
    
    @validator('amount')
    def validate_amount(cls, v):
        # Must be positive, max 10 digits, 2 decimal places
        ...
    
    @validator('currency')
    def validate_currency(cls, v):
        # Must be 3 uppercase letters
        ...
```

**Validation Rules:**
- `amount`:
  - Must be a valid decimal string
  - Must be positive (> 0)
  - Max 10 digits before decimal point
  - Exactly 2 decimal places
- `currency`:
  - Must be exactly 3 characters
  - Must be uppercase letters
  - Should be valid ISO 4217 code

#### PayoutRead
Response schema for payout data:

```python
class PayoutRead(BaseModel):
    id: UUID
    user_id: UUID
    amount: str
    currency: str
    status: PayoutStatus
    provider_txn_id: Optional[str]
    created_at: datetime
    updated_at: datetime
```

## Database Relationships

```
User (1) ─────< (N) Payout
```

- One user can have many payouts
- Each payout belongs to exactly one user
- Foreign key: `Payout.user_id` → `User.id`

## Database Initialization

The database is automatically initialized on application startup.

**File**: `app/db/init_db.py`

```python
def init_db(engine: Engine) -> None:
    """Create all tables in the database."""
    SQLModel.metadata.create_all(engine)
```

This creates all tables based on SQLModel definitions. Idempotent - safe to run multiple times.

## Migrations

Currently using SQLModel's `create_all()` for automatic table creation. For production, consider:

1. **Alembic** for database migrations
2. Version control for schema changes
3. Rollback capabilities

Example setup:
```bash
# Initialize Alembic
alembic init migrations

# Create migration
alembic revision --autogenerate -m "Add new field"

# Apply migration
alembic upgrade head
```

## Database Configuration

**File**: `app/db/base.py`

### Engine Creation

```python
engine = create_engine(
    settings.DATABASE_URL,
    echo=False,  # Set to True for SQL logging
    pool_pre_ping=True,  # Verify connections before using
)
```

### Session Management

```python
def get_session() -> Session:
    """Dependency for FastAPI routes to get a database session."""
    with Session(engine) as session:
        yield session
```

Usage in routes:
```python
@router.get("/payouts")
async def list_payouts(session: Session = Depends(get_session)):
    payouts = session.exec(select(Payout)).all()
    return payouts
```

## Best Practices

### 1. Use Type Hints

```python
# Good
def create_payout(user_id: UUID, amount: Decimal) -> Payout:
    ...

# Avoid
def create_payout(user_id, amount):
    ...
```

### 2. Use Decimal for Money

```python
# Good - Precise decimal arithmetic
amount: Decimal = Decimal("100.00")

# Avoid - Floating point errors
amount: float = 100.00
```

### 3. Always Set updated_at

```python
payout.status = PayoutStatus.COMPLETED
payout.updated_at = datetime.utcnow()
session.add(payout)
session.commit()
```

### 4. Use Transactions

```python
try:
    session.add(payout)
    session.commit()
    session.refresh(payout)
except Exception as e:
    session.rollback()
    raise
```

### 5. Validate Input

Use Pydantic validators:
```python
@validator('currency')
def validate_currency(cls, v):
    if not re.match(r'^[A-Z]{3}$', v):
        raise ValueError('Invalid currency code')
    return v
```

## Common Queries

### Create a Payout

```python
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

### Get User's Payouts

```python
statement = (
    select(Payout)
    .where(Payout.user_id == user_id)
    .order_by(Payout.created_at.desc())
)
payouts = session.exec(statement).all()
```

### Update Payout Status

```python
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

## Testing

### Test Data

Use the seed script to populate test data:

```bash
python seed.py
```

Creates:
- Test users with different OAuth providers
- Sample payouts with various statuses
- Multiple currencies

### In-Memory Database for Tests

```python
# tests/conftest.py
@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
```

## Related Documentation

- [API Documentation](./API.md) - API endpoints and usage
- [Backend README](./BACKEND.md) - Setup and development
- [Seeding Guide](./SEEDING.md) - Database seeding

