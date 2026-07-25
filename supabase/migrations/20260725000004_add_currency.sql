
ALTER TABLE businesses
  ADD COLUMN IF NOT EXISTS currency text NOT NULL DEFAULT 'USD';

COMMENT ON COLUMN businesses.currency IS 'ISO 4217 currency code (BDT, USD, EUR, etc.)';
