-- Migration: Add premium user subscription and profile priority visibility features
-- Issue: TDP-33
-- Date: 2025-11-21

-- Add premium subscription fields to users table
ALTER TABLE users
ADD COLUMN IF NOT EXISTS subscription_tier VARCHAR(20) DEFAULT 'basic' NOT NULL,
ADD COLUMN IF NOT EXISTS subscription_active BOOLEAN DEFAULT TRUE NOT NULL,
ADD COLUMN IF NOT EXISTS subscription_expiry_date TIMESTAMP WITH TIME ZONE;

-- Add priority visibility fields to tech_profiles table
ALTER TABLE tech_profiles
ADD COLUMN IF NOT EXISTS profile_priority_score FLOAT DEFAULT 0.0 NOT NULL,
ADD COLUMN IF NOT EXISTS is_featured BOOLEAN DEFAULT FALSE NOT NULL,
ADD COLUMN IF NOT EXISTS feature_expiry_date TIMESTAMP WITH TIME ZONE,
ADD COLUMN IF NOT EXISTS profile_views_count INTEGER DEFAULT 0 NOT NULL;

-- Create index on profile_priority_score for efficient sorting
CREATE INDEX IF NOT EXISTS idx_tech_profiles_priority_score ON tech_profiles(profile_priority_score DESC);

-- Create index on subscription_tier for filtering premium users
CREATE INDEX IF NOT EXISTS idx_users_subscription_tier ON users(subscription_tier);

-- Update existing users to have basic tier (for backward compatibility)
UPDATE users SET subscription_tier = 'basic' WHERE subscription_tier IS NULL;
UPDATE users SET subscription_active = TRUE WHERE subscription_active IS NULL;

-- Update existing tech_profiles to have default priority score (for backward compatibility)
UPDATE tech_profiles SET profile_priority_score = 0.0 WHERE profile_priority_score IS NULL;
UPDATE tech_profiles SET is_featured = FALSE WHERE is_featured IS NULL;
UPDATE tech_profiles SET profile_views_count = 0 WHERE profile_views_count IS NULL;

-- Add check constraint for subscription_tier values
ALTER TABLE users
ADD CONSTRAINT check_subscription_tier
CHECK (subscription_tier IN ('basic', 'premium', 'elite'));

-- Comments for documentation
COMMENT ON COLUMN users.subscription_tier IS 'User subscription tier: basic, premium, or elite';
COMMENT ON COLUMN users.subscription_active IS 'Whether the subscription is currently active';
COMMENT ON COLUMN users.subscription_expiry_date IS 'Expiry date for premium/elite subscriptions';
COMMENT ON COLUMN tech_profiles.profile_priority_score IS 'Priority score for profile visibility (higher = more visible)';
COMMENT ON COLUMN tech_profiles.is_featured IS 'Whether the profile is currently featured/boosted';
COMMENT ON COLUMN tech_profiles.feature_expiry_date IS 'Expiry date for featured status';
COMMENT ON COLUMN tech_profiles.profile_views_count IS 'Number of times the profile has been viewed';
