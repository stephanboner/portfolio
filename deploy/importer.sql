-- Run once as portfolio_admin against the migrated portfolio database.
-- A new role has no password until the separate psql password prompt succeeds.
BEGIN;
DO $$
BEGIN
    IF current_database() <> 'portfolio' OR current_user <> 'portfolio_admin' THEN
        RAISE EXCEPTION 'Unexpected database or administrator';
    END IF;
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'portfolio_importer') THEN
        CREATE ROLE portfolio_importer LOGIN;
    ELSIF EXISTS (
        SELECT FROM pg_roles WHERE rolname = 'portfolio_importer'
        AND (rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls OR NOT rolcanlogin)
    ) THEN
        RAISE EXCEPTION 'Review the existing portfolio_importer role';
    END IF;
END $$;
GRANT CONNECT ON DATABASE portfolio TO portfolio_importer;
GRANT USAGE ON SCHEMA public TO portfolio_importer;
GRANT SELECT, INSERT, UPDATE ON public.projects, public.collections TO portfolio_importer;
GRANT SELECT, INSERT ON public.tags, public.technologies, public.skills TO portfolio_importer;
GRANT SELECT, INSERT, UPDATE, DELETE ON
    public.project_images, public.project_links, public.project_collections,
    public.project_tags, public.project_technologies, public.project_skills
    TO portfolio_importer;
COMMIT;
