-- Migration: Add nature theme fields to tech_profiles table
-- Date: 2025-11-19
-- Issue: TDP-36 - User can add nature-themed visual elements

-- Add nature_theme column
ALTER TABLE tech_profiles
ADD COLUMN nature_theme VARCHAR(50) NULL;

-- Add nature_elements column
ALTER TABLE tech_profiles
ADD COLUMN nature_elements TEXT NULL;

-- Add comment for documentation
COMMENT ON COLUMN tech_profiles.nature_theme IS 'User selected nature theme: forest, ocean, mountain, desert, garden';
COMMENT ON COLUMN tech_profiles.nature_elements IS 'Comma-separated list of favorite nature elements';
