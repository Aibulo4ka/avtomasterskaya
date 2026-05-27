-- =======================================================================
--  АИС «Автомастерская» — роли PostgreSQL (4 роли, без SUPERUSER)
-- =======================================================================
--  workshop_admin     — полный доступ (администратор)
--  workshop_manager   — чтение + INSERT/UPDATE на zakaz, avtomobil
--  workshop_mechanic  — только чтение zakaz, vid_rabot, avtomobil
--  workshop_accountant— только чтение zakaz, vid_rabot
-- =======================================================================

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'workshop_admin') THEN
        CREATE ROLE workshop_admin LOGIN PASSWORD 'Admin_2024!';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'workshop_manager') THEN
        CREATE ROLE workshop_manager LOGIN PASSWORD 'Mgr_2024!';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'workshop_mechanic') THEN
        CREATE ROLE workshop_mechanic LOGIN PASSWORD 'Mech_2024!';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'workshop_accountant') THEN
        CREATE ROLE workshop_accountant LOGIN PASSWORD 'Acc_2024!';
    END IF;
END
$$;

-- Подключение к БД
GRANT CONNECT ON DATABASE auto_workshop TO workshop_admin, workshop_manager, workshop_mechanic, workshop_accountant;

-- Использование схемы public
GRANT USAGE ON SCHEMA public TO workshop_admin, workshop_manager, workshop_mechanic, workshop_accountant;

-- workshop_admin: полный доступ
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO workshop_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO workshop_admin;

-- workshop_manager: чтение + INSERT/UPDATE на zakaz, avtomobil + INSERT на zakaz_archive (для триггера) + TRUNCATE на workload_report
GRANT SELECT ON ALL TABLES IN SCHEMA public TO workshop_manager;
GRANT INSERT, UPDATE ON zakaz, avtomobil TO workshop_manager;
GRANT INSERT ON zakaz_archive TO workshop_manager;
GRANT INSERT, DELETE, TRUNCATE ON workload_report TO workshop_manager;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO workshop_manager;

-- workshop_mechanic: чтение zakaz, vid_rabot, avtomobil
GRANT SELECT ON zakaz, vid_rabot, avtomobil TO workshop_mechanic;

-- workshop_accountant: чтение zakaz, vid_rabot
GRANT SELECT ON zakaz, vid_rabot TO workshop_accountant;

-- Права на будущие таблицы
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT ALL ON TABLES TO workshop_admin;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT SELECT ON TABLES TO workshop_manager;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO workshop_manager;

-- EXECUTE на функции
GRANT EXECUTE ON FUNCTION order_status(BIGINT) TO workshop_admin, workshop_manager, workshop_mechanic, workshop_accountant;
GRANT EXECUTE ON FUNCTION mechanic_revenue(INTEGER, DATE, DATE) TO workshop_admin, workshop_manager, workshop_accountant;

-- EXECUTE на процедуры
GRANT EXECUTE ON PROCEDURE close_order(BIGINT, DATE) TO workshop_admin, workshop_manager;
GRANT EXECUTE ON PROCEDURE generate_workload_report() TO workshop_admin, workshop_manager;
