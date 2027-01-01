-- Only disposable database. Simulated backend caller, not the real deployed RPC.
DO $$
BEGIN
  BEGIN
    INSERT INTO hl_control.contributor_nodes(token_hash) VALUES ('closed');
    RAISE EXCEPTION 'closed cap failed';
  EXCEPTION WHEN SQLSTATE 'P0001' THEN
    IF SQLERRM <> 'admission_capacity_unavailable' THEN RAISE; END IF;
  END;
  IF (SELECT admitted_total FROM hl_control.admission_budget_candidate)<>1 THEN RAISE EXCEPTION 'initial accounting'; END IF;
  IF pg_catalog.has_table_privilege('service_role','hl_control.admission_budget_candidate','UPDATE') OR
     pg_catalog.has_function_privilege('anon','hl_control.enforce_admission_candidate()','EXECUTE') OR
     pg_catalog.has_function_privilege('authenticated','hl_control.enforce_admission_candidate()','EXECUTE')
  THEN RAISE EXCEPTION 'privilege failure'; END IF;
END $$;
-- Dedicated SECURITY DEFINER owner checks (disposable PostgreSQL 17 fixture only).
DO $$
DECLARE
  cap_role oid;
  budget_rel oid := 'hl_control.admission_budget_candidate'::regclass;
  cap_fn oid := 'hl_control.enforce_admission_candidate()'::regprocedure;
  nodes_rel oid := 'hl_control.contributor_nodes'::regclass;
  api_role text;
  col text;
BEGIN
  SELECT oid INTO STRICT cap_role FROM pg_catalog.pg_roles
    WHERE rolname='hl_admission_cap_owner'
      AND NOT rolcanlogin AND NOT rolinherit AND NOT rolsuper
      AND NOT rolcreatedb AND NOT rolcreaterole
      AND NOT rolreplication AND NOT rolbypassrls;
  IF EXISTS (SELECT 1 FROM pg_catalog.pg_auth_members
      WHERE roleid=cap_role OR member=cap_role) THEN
    RAISE EXCEPTION 'cap owner has role memberships';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_catalog.pg_proc
      WHERE oid=cap_fn AND proowner=cap_role AND prosecdef
        AND replace(array_to_string(proconfig,','),' ','')='search_path=pg_catalog,pg_temp')
      OR NOT EXISTS (SELECT 1 FROM pg_catalog.pg_class
      WHERE oid=budget_rel AND relowner<>cap_role AND relrowsecurity)
      OR EXISTS (SELECT 1 FROM pg_catalog.pg_class
      WHERE oid=nodes_rel AND relowner=cap_role)
      OR EXISTS (SELECT 1 FROM pg_catalog.pg_namespace
      WHERE nspname='hl_control' AND nspowner=cap_role) THEN
    RAISE EXCEPTION 'owner, RLS, or search-path boundary failed';
  END IF;
  IF (SELECT count(*) FROM pg_catalog.pg_policy WHERE polrelid=budget_rel)<>2
      OR NOT EXISTS (SELECT 1 FROM pg_catalog.pg_policy
      WHERE polrelid=budget_rel AND polname='admission_cap_owner_read'
        AND polcmd='r' AND polpermissive AND polroles=ARRAY[cap_role]
        AND pg_get_expr(polqual,polrelid)='(singleton IS TRUE)' AND polwithcheck IS NULL)
      OR NOT EXISTS (SELECT 1 FROM pg_catalog.pg_policy
      WHERE polrelid=budget_rel AND polname='admission_cap_owner_update'
        AND polcmd='w' AND polpermissive AND polroles=ARRAY[cap_role]
        AND pg_get_expr(polqual,polrelid)='(singleton IS TRUE)'
        AND pg_get_expr(polwithcheck,polrelid)='((singleton IS TRUE) AND (admitted_total <= approved_total))') THEN
    RAISE EXCEPTION 'unexpected cap RLS policies';
  END IF;
  IF NOT has_schema_privilege(cap_role,'hl_control','USAGE')
      OR has_schema_privilege(cap_role,'hl_control','CREATE')
      OR has_table_privilege(cap_role,budget_rel,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER,MAINTAIN')
      OR has_table_privilege(cap_role,nodes_rel,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER,MAINTAIN')
      OR has_any_column_privilege(cap_role,nodes_rel,'SELECT,INSERT,UPDATE,REFERENCES') THEN
    RAISE EXCEPTION 'cap owner has broad grants';
  END IF;
  FOREACH col IN ARRAY ARRAY['singleton','approved_total','admitted_total'] LOOP
    IF NOT has_column_privilege(cap_role,budget_rel,col,'SELECT')
        OR (has_column_privilege(cap_role,budget_rel,col,'UPDATE') <> (col='admitted_total'))
        OR has_column_privilege(cap_role,budget_rel,col,'INSERT,REFERENCES')
        OR has_column_privilege(cap_role,budget_rel,col,'SELECT WITH GRANT OPTION,UPDATE WITH GRANT OPTION') THEN
      RAISE EXCEPTION 'unexpected cap column grants';
    END IF;
  END LOOP;
  FOREACH api_role IN ARRAY ARRAY['anon','authenticated','service_role'] LOOP
    IF has_schema_privilege(api_role,'hl_control','USAGE,CREATE')
        OR has_table_privilege(api_role,budget_rel,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER,MAINTAIN')
        OR has_any_column_privilege(api_role,budget_rel,'SELECT,INSERT,UPDATE,REFERENCES')
        OR has_function_privilege(api_role,cap_fn,'EXECUTE')
        OR pg_has_role(api_role,cap_role,'MEMBER') THEN
      RAISE EXCEPTION 'API role has direct cap access';
    END IF;
  END LOOP;
  IF EXISTS (SELECT 1 FROM pg_catalog.pg_class c, LATERAL aclexplode(coalesce(c.relacl,acldefault('r',c.relowner))) a
      WHERE c.oid=budget_rel AND a.grantee=0)
      OR EXISTS (SELECT 1 FROM pg_catalog.pg_attribute a, LATERAL aclexplode(a.attacl) p
      WHERE a.attrelid=budget_rel AND p.grantee=0)
      OR EXISTS (SELECT 1 FROM pg_catalog.pg_proc p, LATERAL aclexplode(coalesce(p.proacl,acldefault('f',p.proowner))) a
      WHERE p.oid=cap_fn AND a.grantee=0) THEN
    RAISE EXCEPTION 'PUBLIC cap access';
  END IF;
END $$;
-- Exercise the isolated cap principal directly without inserting a participant
-- or changing the burst fixture. Rollback guards even the permitted no-op.
BEGIN;
SET LOCAL ROLE hl_admission_cap_owner;
DO $$
BEGIN
  IF (SELECT admitted_total FROM hl_control.admission_budget_candidate WHERE singleton)<>1 THEN
    RAISE EXCEPTION 'owner cannot read singleton';
  END IF;
  UPDATE hl_control.admission_budget_candidate SET admitted_total=admitted_total WHERE singleton;
  IF NOT FOUND THEN RAISE EXCEPTION 'owner cannot update counter'; END IF;
  BEGIN
    UPDATE hl_control.admission_budget_candidate SET approved_total=approved_total WHERE singleton;
    RAISE EXCEPTION 'owner can update approved total';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
  BEGIN
    UPDATE hl_control.admission_budget_candidate SET admitted_total=approved_total+1 WHERE singleton;
    RAISE EXCEPTION 'owner can exceed approved cap';
  EXCEPTION WHEN insufficient_privilege OR check_violation THEN NULL; END;
  BEGIN
    DELETE FROM hl_control.admission_budget_candidate;
    RAISE EXCEPTION 'owner can delete budget';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
  BEGIN
    INSERT INTO hl_control.admission_budget_candidate VALUES(true,1,1);
    RAISE EXCEPTION 'owner can insert budget';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
  BEGIN
    CREATE TABLE hl_control.synthetic_forbidden_table(id integer);
    RAISE EXCEPTION 'owner can create schema objects';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
  BEGIN
    PERFORM node_id FROM hl_control.contributor_nodes;
    RAISE EXCEPTION 'owner can read participant table';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
END $$;
ROLLBACK;
-- API roles have no direct cap-table access. This checks actual role context
-- in addition to catalog grants; the PostgreSQL session owner is fixture-only.
BEGIN;
SET LOCAL ROLE anon;
DO $$
BEGIN
  BEGIN
    PERFORM admitted_total FROM hl_control.admission_budget_candidate;
    RAISE EXCEPTION 'API role can read cap';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
  BEGIN
    UPDATE hl_control.admission_budget_candidate SET admitted_total=0;
    RAISE EXCEPTION 'API role can update cap';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
END $$;
ROLLBACK;
BEGIN;
SET LOCAL ROLE authenticated;
DO $$
BEGIN
  BEGIN
    PERFORM admitted_total FROM hl_control.admission_budget_candidate;
    RAISE EXCEPTION 'API role can read cap';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
  BEGIN
    UPDATE hl_control.admission_budget_candidate SET admitted_total=0;
    RAISE EXCEPTION 'API role can update cap';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
END $$;
ROLLBACK;
BEGIN;
SET LOCAL ROLE service_role;
DO $$
BEGIN
  BEGIN
    PERFORM admitted_total FROM hl_control.admission_budget_candidate;
    RAISE EXCEPTION 'API role can read cap';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
  BEGIN
    UPDATE hl_control.admission_budget_candidate SET admitted_total=0;
    RAISE EXCEPTION 'API role can update cap';
  EXCEPTION WHEN insufficient_privilege THEN NULL; END;
END $$;
ROLLBACK;
UPDATE hl_control.admission_budget_candidate SET approved_total=5;
-- Actual failed insert and conflict no-op cannot consume capacity.
BEGIN;
INSERT INTO hl_control.contributor_nodes(token_hash) VALUES ('rolled-back');
ROLLBACK;
INSERT INTO hl_control.contributor_nodes(token_hash) VALUES ('existing-fixture') ON CONFLICT DO NOTHING;
DO $$ BEGIN
 IF (SELECT admitted_total FROM hl_control.admission_budget_candidate)<>1 THEN RAISE EXCEPTION 'rollback or conflict consumed capacity'; END IF;
END $$;
CREATE FUNCTION public.synthetic_try_admission(v text) RETURNS text
LANGUAGE plpgsql SECURITY INVOKER SET search_path=pg_catalog,pg_temp AS $$
BEGIN
 INSERT INTO hl_control.contributor_nodes(token_hash) VALUES(v) ON CONFLICT DO NOTHING;
 IF FOUND THEN RETURN 'admitted'; END IF;
 RETURN 'duplicate';
EXCEPTION WHEN SQLSTATE 'P0001' THEN
 IF SQLERRM='admission_capacity_unavailable' THEN RETURN 'deferred'; END IF;
 RAISE;
END $$;
REVOKE ALL ON FUNCTION public.synthetic_try_admission(text) FROM PUBLIC,anon,authenticated,service_role;
