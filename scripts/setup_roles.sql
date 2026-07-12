-- cluster 級,只建角色,冪等,跑一次(不對特定 db)
DO $$ BEGIN
  CREATE ROLE mini_erp_ro LOGIN PASSWORD 'ro_local_dev';
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
