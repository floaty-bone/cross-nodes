-- Create test database
CREATE DATABASE syntra_test;

-- No need to connect to syntra_db - we're already connected to it
-- because of POSTGRES_DB environment variable

-- Create extensions in the current database (syntra_db)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Set timezone
SET timezone = 'UTC';