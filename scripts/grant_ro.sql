-- 對「當前連線的 db」授唯讀權;dev、test 兩庫各跑一次;建表後執行才有效
GRANT USAGE ON SCHEMA public TO mini_erp_ro;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO mini_erp_ro;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO mini_erp_ro;
REVOKE CREATE ON SCHEMA public FROM mini_erp_ro;
