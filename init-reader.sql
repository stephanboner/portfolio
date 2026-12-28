-- Executed by the PostgreSQL image on first initialization of an empty volume.
-- Alembic runs as portfolio_admin and creates the tables in public.
\getenv reader_password PORTFOLIO_READER_PASSWORD
CREATE ROLE portfolio_reader LOGIN PASSWORD :'reader_password';
GRANT CONNECT ON DATABASE portfolio TO portfolio_reader;
GRANT USAGE ON SCHEMA public TO portfolio_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE portfolio_admin IN SCHEMA public
    GRANT SELECT ON TABLES TO portfolio_reader;
