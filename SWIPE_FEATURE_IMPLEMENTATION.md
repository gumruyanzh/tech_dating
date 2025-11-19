# TDP-31: Premium User Unlimited Swipes - Implementation Guide

## Overview

This document describes the implementation of the swipe and match system with premium user support (TDP-31). The feature allows users to swipe on profiles, with premium users enjoying unlimited swipes while free users are limited to 50 swipes per day.

## Feature Summary

### User Story
**As a premium user, I want unlimited swipes so that I can browse profiles without daily restrictions**

### Key Features
1. **Swipe Functionality**: Users can swipe left (pass) or right (like) on profiles
2. **Premium Benefits**: Premium users have unlimited swipes
3. **Free User Limits**: Free users are limited to 50 swipes per day
4. **Match Detection**: Automatic match creation when two users mutually like each other
5. **Statistics**: Track swipe activity, matches, and daily usage

## Architecture

### Database Schema

#### User Model Updates
Added premium user support to the existing `User` model:
```python
class User(Base):
    # Existing fields...
    is_premium = Column(Boolean, default=False)
    premium_until = Column(DateTime(timezone=True), nullable=True)
```

#### New Models

**Swipe Model** (`backend/app/models/swipe.py`):
```python
class Swipe(Base):
    __tablename__ = "swipes"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    swiped_profile_id = Column(Integer, ForeignKey("users.id"))
    direction = Column(Enum(SwipeDirection))  # LEFT or RIGHT
    created_at = Column(DateTime)
```

**SwipeLimit Model**:
```python
class SwipeLimit(Base):
    __tablename__ = "swipe_limits"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    swipes_today = Column(Integer, default=0)
    last_reset_date = Column(DateTime)
```

**Match Model**:
```python
class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    matched_user_id = Column(Integer, ForeignKey("users.id"))
    created_at = Column(DateTime)
```

### Backend Implementation

#### Configuration (`backend/app/core/config.py`)
```python
DAILY_SWIPE_LIMIT_FREE: int = 50
DAILY_SWIPE_LIMIT_PREMIUM: Optional[int] = None  # None = unlimited
```

#### Service Layer (`backend/app/services/swipe_service.py`)

**Key Methods:**

1. **`check_swipe_limit(db, user_id)`**
   - Checks if user is premium
   - For premium users: returns unlimited status
   - For free users: checks daily limit and remaining swipes
   - Auto-resets counter at midnight

2. **`create_swipe(db, user_id, swipe_data)`**
   - Validates the swipe (can't swipe on self, already swiped)
   - Enforces limits for free users
   - Premium users bypass limit check
   - Creates match if mutual right swipe detected
   - Increments swipe counter

3. **`get_swipe_stats(db, user_id)`**
   - Returns total swipes, likes, passes, matches
   - Daily swipe count

4. **`get_available_profiles(db, user_id, skip, limit)`**
   - Returns profiles user hasn't swiped on yet
   - Excludes own profile

#### API Endpoints (`backend/app/api/swipes.py`)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/swipes/limit` | GET | Get swipe limit status |
| `/api/v1/swipes/` | POST | Create a swipe |
| `/api/v1/swipes/stats` | GET | Get swipe statistics |
| `/api/v1/swipes/matches` | GET | Get all matches |
| `/api/v1/swipes/available-profiles` | GET | Get unswiped profiles |

All endpoints require JWT authentication via `Depends(get_current_user)`.

### Frontend Implementation

#### Types (`frontend/src/types/index.ts`)
```typescript
interface User {
  // Existing fields...
  isPremium?: boolean;
  premiumUntil?: string;
}

interface SwipeCreate {
  swiped_profile_id: number;
  direction: 'left' | 'right';
}

interface SwipeLimitResponse {
  swipes_today: number;
  swipes_remaining: number | null;  // null = unlimited
  is_premium: boolean;
  daily_limit: number | null;  // null = unlimited
}
```

#### API Service (`frontend/src/services/api.ts`)
```typescript
export const getSwipeLimit = async () => {
  const response = await api.get<SwipeLimitResponse>('/swipes/limit');
  return response.data;
};

export const createSwipe = async (swipeData: SwipeCreate) => {
  const response = await api.post<SwipeResponse>('/swipes/', swipeData);
  return response.data;
};
```

## Premium User Logic Flow

### Swipe Limit Check Flow

```
User initiates swipe
    ↓
Check user.is_premium
    ↓
Is Premium? ──YES──→ Allow swipe (no limit check)
    ↓ NO
Check SwipeLimit record
    ↓
Reset if new day? ──YES──→ Reset swipes_today to 0
    ↓ NO
swipes_today < 50? ──YES──→ Allow swipe, increment counter
    ↓ NO
Return 429 Error: "Upgrade to premium for unlimited swipes!"
```

### Premium Status Validation

Premium status is checked using:
```python
is_premium = user.is_premium and (
    user.premium_until is None or
    user.premium_until > datetime.now(timezone.utc)
)
```

This ensures:
- User has `is_premium = True`
- Premium hasn't expired (or `premium_until` is None for lifetime premium)

## Key Implementation Details

### 1. Daily Limit Reset
The swipe counter automatically resets at midnight:
```python
if swipe_limit.last_reset_date.date() < now.date():
    swipe_limit.swipes_today = 0
    swipe_limit.last_reset_date = now
```

### 2. Match Detection
When a user swipes right, the system checks if the other user has already swiped right on them:
```python
mutual_swipe = db.query(Swipe).filter(
    and_(
        Swipe.user_id == swiped_profile_id,
        Swipe.swiped_profile_id == user_id,
        Swipe.direction == SwipeDirection.RIGHT
    )
).first()

if mutual_swipe:
    # Create match
    match = Match(user_id=user_id, matched_user_id=swiped_profile_id)
```

### 3. Preventing Duplicate Swipes
Unique constraint on `(user_id, swiped_profile_id)` prevents duplicate swipes:
```python
__table_args__ = (
    UniqueConstraint('user_id', 'swiped_profile_id', name='unique_swipe'),
)
```

### 4. Error Handling

| Error Code | Scenario | Response |
|------------|----------|----------|
| 400 | Swipe on own profile | "Cannot swipe on your own profile" |
| 404 | Profile not found | "Profile not found" |
| 409 | Already swiped | "Already swiped on this profile" |
| 429 | Limit reached (free user) | "Daily swipe limit reached. Upgrade to premium..." |

## Testing

Comprehensive test suite in `backend/tests/test_swipe_service.py`:

### Test Coverage
1. **Swipe Limits**
   - Free users have 50 swipe daily limit
   - Premium users have unlimited swipes
   - Expired premium treated as free
   - Counter increments correctly

2. **Swipe Creation**
   - Successfully create left/right swipes
   - Cannot swipe on self
   - Cannot swipe same profile twice
   - Free users blocked at limit
   - Premium users bypass limit

3. **Matching**
   - Mutual right swipes create match
   - Left swipes don't create matches

4. **Statistics**
   - New users have zero stats
   - Stats correctly track likes/passes

### Running Tests
```bash
cd backend
pytest tests/test_swipe_service.py -v
```

## Database Setup

### Initialize Database
```bash
cd backend
python -m app.scripts.init_db
```

This creates all necessary tables:
- users (with premium fields)
- swipes
- swipe_limits
- matches
- tech_profiles (existing)

## Configuration

### Environment Variables
Add to `backend/.env`:
```env
# Swipe limits
DAILY_SWIPE_LIMIT_FREE=50
DAILY_SWIPE_LIMIT_PREMIUM=  # Leave empty for unlimited
```

## Security Considerations

1. **Authentication Required**: All swipe endpoints require JWT authentication
2. **User Validation**: Cannot swipe on own profile
3. **Rate Limiting**: Free users limited to prevent abuse
4. **Input Validation**: Direction must be 'left' or 'right'
5. **SQL Injection Protection**: SQLAlchemy ORM prevents injection
6. **Unique Constraints**: Database-level constraint prevents duplicate swipes

## Performance Optimizations

1. **Indexes**: Added on frequently queried columns:
   - `swipes.user_id`
   - `swipes.swiped_profile_id`
   - `swipe_limits.user_id`
   - `matches.user_id` and `matches.matched_user_id`

2. **Query Optimization**: Uses `filter` with `and_`/`or_` for efficient queries

3. **Lazy Loading**: Only fetch necessary data

## Future Enhancements

1. **Real-time Notifications**: WebSocket support for instant match notifications
2. **Advanced Matching Algorithm**: Skill-based compatibility scoring
3. **Undo Feature**: Premium users can undo swipes
4. **Super Likes**: Highlight your profile to others
5. **Boost Feature**: Temporarily increase profile visibility
6. **Analytics Dashboard**: Detailed swipe success metrics

## Deployment Checklist

- [ ] Run database migrations
- [ ] Set environment variables
- [ ] Deploy backend with new endpoints
- [ ] Deploy frontend with updated types
- [ ] Run database initialization script
- [ ] Test swipe functionality end-to-end
- [ ] Verify premium user unlimited swipes
- [ ] Verify free user limit enforcement
- [ ] Test match detection
- [ ] Monitor error logs

## API Usage Examples

### Check Swipe Limit
```bash
curl -X GET "http://localhost:8000/api/v1/swipes/limit" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### Create Swipe
```bash
curl -X POST "http://localhost:8000/api/v1/swipes/" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"swiped_profile_id": 123, "direction": "right"}'
```

### Get Statistics
```bash
curl -X GET "http://localhost:8000/api/v1/swipes/stats" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Support

For questions or issues with this implementation:
1. Check the test suite for usage examples
2. Review API documentation in README.md
3. Open an issue on GitHub with details

## Credits

**Feature**: TDP-31 - Premium User Unlimited Swipes
**Implementation Date**: 2025-11-19
**Backend Framework**: FastAPI with SQLAlchemy
**Frontend Framework**: React with TypeScript
