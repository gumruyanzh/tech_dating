# Premium User Priority Visibility Feature (TDP-33)

## Overview

This feature implements priority profile visibility for premium users in the Tech Dating application. Premium and elite users get higher visibility in profile listings, making their profiles appear more frequently to potential matches.

## Key Features

1. **Subscription Tiers**: Three levels of membership
   - **Basic**: Free tier with standard visibility
   - **Premium**: Enhanced visibility with priority scoring
   - **Elite**: Maximum visibility with highest priority

2. **Priority Scoring System**: Profiles are ranked based on:
   - Subscription tier (Elite > Premium > Basic)
   - Profile completeness (bio, photo, links, skills, etc.)
   - Featured status (time-limited boost)
   - Active subscription status

3. **Featured Profiles**: Premium/Elite users can boost their profile for a limited time with a significant visibility increase

4. **Profile View Tracking**: Track how many times a profile has been viewed

## Implementation Details

### Backend Changes

#### 1. Database Models

**User Model** (`backend/app/models/user.py`):
- Added `subscription_tier` (ENUM: basic, premium, elite)
- Added `subscription_active` (BOOLEAN)
- Added `subscription_expiry_date` (TIMESTAMP)

**TechProfile Model** (`backend/app/models/tech_profile.py`):
- Added `profile_priority_score` (FLOAT, indexed)
- Added `is_featured` (BOOLEAN)
- Added `feature_expiry_date` (TIMESTAMP)
- Added `profile_views_count` (INTEGER)

#### 2. Database Migration

Migration script: `backend/app/migrations/001_add_premium_features.sql`

Run the migration:
```sql
psql -U your_user -d your_database -f backend/app/migrations/001_add_premium_features.sql
```

Or if using SQLAlchemy directly:
```python
from app.core.database import engine, Base
Base.metadata.create_all(bind=engine)
```

#### 3. Priority Service

New service: `backend/app/services/priority_service.py`

Key functions:
- `calculate_profile_priority_score(profile, user)`: Calculate priority score
- `update_profile_priority_score(profile_id, db)`: Update score for a profile
- `update_all_priority_scores(db)`: Batch update all scores
- `feature_profile(profile_id, duration_days, db)`: Boost a profile
- `increment_profile_views(profile_id, db)`: Track profile views

**Priority Score Calculation**:
- Basic tier: 0 points
- Premium tier: 100 points (base) + 50 points (active subscription)
- Elite tier: 200 points (base) + 100 points (active subscription)
- Profile completeness: Up to 50 points
- Featured status: +500 points (appears first)

#### 4. API Endpoints

**Modified Endpoint**:
- `GET /api/v1/tech-profiles/`: Now sorts profiles by priority score (descending)

**New Endpoints**:
- `PUT /api/v1/users/{user_id}/subscription`: Update user subscription tier
- `GET /api/v1/users/{user_id}`: Get user details including subscription info

#### 5. Schemas

Updated Pydantic schemas:
- `UserResponse`: Includes subscription fields
- `UserSubscriptionUpdate`: Schema for updating subscriptions
- `TechProfileResponse`: Includes priority visibility fields

### Frontend Changes

#### 1. TypeScript Types (`frontend/src/types/index.ts`)

Added:
- `SubscriptionTier` enum (BASIC, PREMIUM, ELITE)
- `UserSubscriptionUpdate` interface
- Extended `User` interface with subscription fields
- Extended `TechProfile` interface with priority fields

#### 2. API Service (`frontend/src/services/api.ts`)

New API functions:
- `getUser(userId)`: Fetch user details
- `updateUserSubscription(userId, subscriptionData)`: Update subscription

### Testing

Comprehensive test suite: `backend/tests/test_premium_priority.py`

Tests cover:
- Basic, premium, and elite user priority scoring
- Profile completeness affecting score
- Featured profile boost
- Expired featured status handling
- Priority score updates
- Profile view counting
- List endpoint prioritization
- Subscription updates

Run tests:
```bash
cd backend
pytest tests/test_premium_priority.py -v
```

## Usage Examples

### 1. Upgrade User to Premium

```bash
curl -X PUT "http://localhost:8000/api/v1/users/1/subscription" \
  -H "Content-Type: application/json" \
  -d '{
    "subscription_tier": "premium"
  }'
```

### 2. List Profiles (Premium Users First)

```bash
curl "http://localhost:8000/api/v1/tech-profiles/?skip=0&limit=20"
```

### 3. Feature a Profile (Boost Visibility)

```python
from app.services.priority_service import feature_profile
from app.core.database import SessionLocal

db = SessionLocal()
profile_id = 1
duration_days = 7

result = feature_profile(profile_id, duration_days, db)
print(f"Profile featured: {result}")
```

### 4. Update All Priority Scores (Background Job)

```python
from app.services.priority_service import update_all_priority_scores
from app.core.database import SessionLocal

db = SessionLocal()
update_all_priority_scores(db)
```

## Frontend Integration

### Display Premium Badge

```typescript
import { SubscriptionTier } from './types';

function ProfileCard({ profile, user }) {
  const isPremium = user.subscription_tier !== SubscriptionTier.BASIC;

  return (
    <div className="profile-card">
      {isPremium && <span className="premium-badge">Premium</span>}
      {profile.is_featured && <span className="featured-badge">Featured</span>}
      {/* ... rest of profile */}
    </div>
  );
}
```

### Upgrade to Premium

```typescript
import { updateUserSubscription } from './services/api';
import { SubscriptionTier } from './types';

async function upgradeToPremium(userId: number) {
  try {
    const updatedUser = await updateUserSubscription(userId, {
      subscription_tier: SubscriptionTier.PREMIUM
    });
    console.log('User upgraded:', updatedUser);
  } catch (error) {
    console.error('Upgrade failed:', error);
  }
}
```

## Production Considerations

1. **Background Jobs**: In production, priority scores should be recalculated via background jobs rather than on-the-fly:
   ```python
   # Run as cron job every hour
   from app.services.priority_service import update_all_priority_scores
   update_all_priority_scores(db)
   ```

2. **Payment Integration**: The subscription update endpoint should be integrated with a payment processor (Stripe, PayPal, etc.)

3. **Subscription Expiry**: Implement a background job to check and deactivate expired subscriptions:
   ```python
   from datetime import datetime

   # Check for expired subscriptions
   expired_users = db.query(User).filter(
       User.subscription_expiry_date < datetime.now(),
       User.subscription_active == True
   ).all()

   for user in expired_users:
       user.subscription_active = False
       user.subscription_tier = SubscriptionTier.BASIC
   ```

4. **Caching**: Consider caching profile listings for better performance

5. **Analytics**: Track conversion rates and engagement metrics for premium features

## Configuration

Add to `.env`:
```bash
# Premium feature settings
PREMIUM_MONTHLY_PRICE=9.99
ELITE_MONTHLY_PRICE=19.99
DEFAULT_SUBSCRIPTION_DURATION_DAYS=30
FEATURED_PROFILE_DURATION_DAYS=7
```

## Database Indexes

The following indexes are created for optimal query performance:
- `idx_tech_profiles_priority_score` on `tech_profiles.profile_priority_score`
- `idx_users_subscription_tier` on `users.subscription_tier`

## API Documentation

### User Subscription Endpoints

#### Update Subscription
```
PUT /api/v1/users/{user_id}/subscription
```

**Request Body**:
```json
{
  "subscription_tier": "premium",
  "subscription_expiry_date": "2025-12-31T23:59:59Z"
}
```

**Response**:
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "subscription_tier": "premium",
  "subscription_active": true,
  "subscription_expiry_date": "2025-12-31T23:59:59Z",
  "created_at": "2025-01-01T00:00:00Z"
}
```

### Profile Listing Endpoint

#### List Profiles
```
GET /api/v1/tech-profiles/?skip=0&limit=20
```

Profiles are now sorted by:
1. `profile_priority_score` (descending)
2. `created_at` (descending)

Premium and elite users appear first, followed by basic users.

## Future Enhancements

1. **A/B Testing**: Test different priority scoring algorithms
2. **Machine Learning**: Use ML to optimize profile visibility based on match success
3. **Profile Boost Packages**: Offer one-time boost purchases
4. **View Analytics**: Provide users with detailed view statistics
5. **Subscription Analytics Dashboard**: Admin dashboard for subscription metrics
6. **Auto-renewal**: Implement automatic subscription renewal
7. **Referral Program**: Premium users can refer others for benefits

## Rollback Plan

To rollback this feature:

1. Revert code changes:
   ```bash
   git revert <commit-hash>
   ```

2. Rollback database changes:
   ```sql
   -- Remove added columns
   ALTER TABLE users DROP COLUMN subscription_tier;
   ALTER TABLE users DROP COLUMN subscription_active;
   ALTER TABLE users DROP COLUMN subscription_expiry_date;

   ALTER TABLE tech_profiles DROP COLUMN profile_priority_score;
   ALTER TABLE tech_profiles DROP COLUMN is_featured;
   ALTER TABLE tech_profiles DROP COLUMN feature_expiry_date;
   ALTER TABLE tech_profiles DROP COLUMN profile_views_count;

   -- Drop indexes
   DROP INDEX IF EXISTS idx_tech_profiles_priority_score;
   DROP INDEX IF EXISTS idx_users_subscription_tier;
   ```

## Support & Maintenance

For questions or issues:
- Create an issue in the GitHub repository
- Tag with `premium-features` label
- Reference issue TDP-33

## License

This feature is part of the Tech Dating platform and follows the same license as the main project.
