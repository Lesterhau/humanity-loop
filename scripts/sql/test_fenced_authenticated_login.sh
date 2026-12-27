#!/usr/bin/env bash
# Disposable GitHub Actions PostgreSQL ONLY. No hosted Supabase login, secrets,
# networked AI, paid provider, external case, or persistent service identity.
set -euo pipefail
set +x

# Restrict the only destructive fault injection below to this exact CI fixture.
# PGHOSTADDR or a libpq service could otherwise change the connection target.
if [[ "${GITHUB_ACTIONS:-}" != true || "${PGHOST:-}" != 127.0.0.1 ||
      "${PGPORT:-}" != 5432 || "${PGDATABASE:-}" != foundry_ci ||
      "${PGUSER:-}" != postgres || "${PGPASSWORD:-}" != test_only_ephemeral_local_db ||
      -n "${PGHOSTADDR:-}" || -n "${PGSERVICE:-}" || -n "${PGOPTIONS:-}" ]]; then
  echo "FAIL: this fixture requires the disposable GitHub Actions foundry_ci service" >&2
  exit 1
fi
export PGCONNECT_TIMEOUT=5

: "$PGPASSWORD"
admin_password="$PGPASSWORD"
password_a="$(openssl rand -hex 24)"
password_b="$(openssl rand -hex 24)"
password_unbound="$(openssl rand -hex 24)"

# Roles exist as NOLOGIN from the separate privilege test. Give them genuine
# password-authenticated LOGIN exclusively in this ephemeral CI database.
# psql quoted variables prevent SQL injection; passwords are never echoed.
PGUSER=postgres PGPASSWORD="$admin_password" psql -X -q -v ON_ERROR_STOP=1 \
  -v pass_a="$password_a" -v pass_b="$password_b" -v pass_unbound="$password_unbound" <<'SQL'
ALTER ROLE hl_test_executor_a LOGIN PASSWORD :'pass_a';
ALTER ROLE hl_test_executor_b LOGIN PASSWORD :'pass_b';
ALTER ROLE hl_test_executor_unbound LOGIN PASSWORD :'pass_unbound';

INSERT INTO hl_control.tasks
  (task_id,project_id,payload,risk_tier,status,stages,current_stage,max_attempts)
VALUES
 ('fenced_password_login_a','humanity-loop',
  '{"fencing_required":"true","idempotency_key":"login-a-20261123-task-key",
    "execution_mode":"deterministic_only","external_actions":false,
    "model_calls":0,"max_provider_credits":0}'::jsonb,
  0,'held','["scout","outcome"]','scout',3),
 ('fenced_password_login_b','other-project',
  '{"fencing_required":"true","idempotency_key":"login-b-20261123-task-key",
    "execution_mode":"deterministic_only","external_actions":false,
    "model_calls":0,"max_provider_credits":0}'::jsonb,
  0,'held','["scout","outcome"]','scout',3),
 ('fenced_password_paid_a','humanity-loop',
  '{"fencing_required":"true","idempotency_key":"login-paid-20261123-key",
    "execution_mode":"deterministic_only","external_actions":false,
    "model_calls":1,"max_provider_credits":0}'::jsonb,
  0,'held','["scout","outcome"]','scout',3);
SQL

# Failed password and role elevation MUST fail. Authentication is via TCP,
# not SET SESSION AUTHORIZATION executed by the privileged fixture creator.
if PGUSER=hl_test_executor_a PGPASSWORD=definitely_invalid_test_password \
   psql -X -Atqc 'select 1' >/dev/null 2>&1; then
  echo "FAIL: executor accepted an incorrect password" >&2
  exit 1
fi

if PGUSER=hl_test_executor_a PGPASSWORD="$password_a" \
   psql -X -v ON_ERROR_STOP=1 -Atqc 'SET ROLE postgres' >/dev/null 2>&1; then
  echo "FAIL: low-privilege executor elevated to postgres" >&2
  exit 1
fi
if PGUSER=hl_test_executor_a PGPASSWORD="$password_a" \
   psql -X -v ON_ERROR_STOP=1 -Atqc 'SET ROLE hl_test_executor_b' >/dev/null 2>&1; then
  echo "FAIL: executor assumed a different project identity" >&2
  exit 1
fi

# An actual LOGIN may not change the immutable session principal either.
if PGUSER=hl_test_executor_a PGPASSWORD="$password_a" \
   psql -X -v ON_ERROR_STOP=1 -Atqc 'SET SESSION AUTHORIZATION hl_test_executor_b' >/dev/null 2>&1; then
  echo "FAIL: executor switched session authorization to a different worker" >&2
  exit 1
fi

# Genuine authenticated connection as the only bound A principal. The session
# cannot SELECT or UPDATE private task data, cannot call underlying functions,
# cannot claim B's project, cannot call any paid-model task, but can complete
# the scoped zero-model work with the current fenced epoch and UUID.
PGUSER=hl_test_executor_a PGPASSWORD="$password_a" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
DO $login$
DECLARE lease record; next_step record; final_step record;
BEGIN
 IF session_user IS DISTINCT FROM 'hl_test_executor_a'
     OR current_user IS DISTINCT FROM 'hl_test_executor_a' THEN
   RAISE EXCEPTION 'real_login_identity_not_established';
 END IF;
 IF has_table_privilege(session_user,'hl_control.tasks','SELECT')
     OR has_table_privilege(session_user,'hl_control.tasks','UPDATE')
     OR has_table_privilege(session_user,'hl_control.fenced_executor_bindings','SELECT') THEN
   RAISE EXCEPTION 'executor_has_direct_private_table_privileges';
 END IF;
 BEGIN
   PERFORM 1 FROM hl_control.tasks LIMIT 1;
   RAISE EXCEPTION 'unexpected_private_table_read';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
 BEGIN
   PERFORM * FROM hl_control.fenced_executor_claim_v1(
     'fenced_password_login_b','login-b-20261123-task-key',60);
   RAISE EXCEPTION 'cross_project_claim_accepted';
 EXCEPTION WHEN OTHERS THEN
   IF SQLERRM NOT LIKE '%fenced_executor_task_out_of_scope%' THEN RAISE; END IF;
 END;
 BEGIN
   PERFORM * FROM hl_control.fenced_executor_claim_v1(
     'fenced_password_paid_a','login-paid-20261123-key',60);
   RAISE EXCEPTION 'paid_model_claim_accepted';
 EXCEPTION WHEN OTHERS THEN
   IF SQLERRM NOT LIKE '%fenced_task_unavailable_or_already_leased%' THEN RAISE; END IF;
 END;
 SELECT * INTO lease FROM hl_control.fenced_executor_claim_v1(
   'fenced_password_login_a','login-a-20261123-task-key',60);
 IF lease.task_id <> 'fenced_password_login_a'
     OR lease.lease_epoch <> 1 OR lease.lease_token IS NULL THEN
   RAISE EXCEPTION 'authenticated_claim_failed';
 END IF;
 BEGIN
   PERFORM * FROM hl_control.fenced_executor_advance_v1(
     lease.task_id,lease.lease_epoch,gen_random_uuid(),
     'scout','{"verified":false}'::jsonb,'outcome',false);
   RAISE EXCEPTION 'wrong_token_was_accepted';
 EXCEPTION WHEN OTHERS THEN
   IF SQLERRM NOT LIKE '%fenced_stage_stale_or_unauthorized%' THEN RAISE; END IF;
 END;
 SELECT * INTO next_step FROM hl_control.fenced_executor_advance_v1(
   lease.task_id,lease.lease_epoch,lease.lease_token,
   'scout','{"review_plan_only":true,"model_calls":0}'::jsonb,
   'outcome',false);
 IF next_step.status <> 'leased' OR next_step.stage_name <> 'outcome' THEN
   RAISE EXCEPTION 'authenticated_stage_transition_failed';
 END IF;
 SELECT * INTO final_step FROM hl_control.fenced_executor_advance_v1(
   lease.task_id,lease.lease_epoch,lease.lease_token,
   'outcome','{"human_review_required":true,"external_actions":0}'::jsonb,
   NULL,true);
 IF final_step.status <> 'completed' THEN
   RAISE EXCEPTION 'authenticated_completion_failed';
 END IF;
 BEGIN
   PERFORM * FROM hl_control.fenced_executor_advance_v1(
     lease.task_id,lease.lease_epoch,lease.lease_token,
     'outcome','{"duplicate":true}'::jsonb,NULL,true);
   RAISE EXCEPTION 'replayed_completed_token_accepted';
 EXCEPTION WHEN OTHERS THEN
   IF SQLERRM NOT LIKE '%fenced_stage_stale_or_unauthorized%' THEN RAISE; END IF;
 END;
END $login$;
SQL

# A different password-authenticated connection is confined to its own
# project, and may abort its own task but cannot act as the A principal.
PGUSER=hl_test_executor_b PGPASSWORD="$password_b" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
DO $login$
DECLARE lease record; result record;
BEGIN
 IF session_user IS DISTINCT FROM 'hl_test_executor_b' THEN
   RAISE EXCEPTION 'second_authenticated_session_identity_wrong';
 END IF;
 BEGIN
   PERFORM * FROM hl_control.fenced_executor_claim_v1(
     'fenced_password_login_a','login-a-20261123-task-key',60);
   RAISE EXCEPTION 'second_role_cross_project_access';
 EXCEPTION WHEN OTHERS THEN
   IF SQLERRM NOT LIKE '%fenced_executor_task_out_of_scope%' THEN RAISE; END IF;
 END;
 SELECT * INTO lease FROM hl_control.fenced_executor_claim_v1(
   'fenced_password_login_b','login-b-20261123-task-key',60);
 SELECT * INTO result FROM hl_control.fenced_executor_abort_v1(
   lease.task_id,lease.lease_epoch,lease.lease_token,'operator_abort');
 IF result.status <> 'dead_letter' THEN
   RAISE EXCEPTION 'authenticated_abort_failed';
 END IF;
END $login$;
SQL

# Unmapped, password-authenticated login still cannot take a task.
PGUSER=hl_test_executor_unbound PGPASSWORD="$password_unbound" \
  psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
DO $login$
BEGIN
 IF session_user IS DISTINCT FROM 'hl_test_executor_unbound' THEN
   RAISE EXCEPTION 'unbound_session_login_failed';
 END IF;
 BEGIN
   PERFORM * FROM hl_control.fenced_executor_claim_v1(
     'fenced_password_login_a','login-a-20261123-task-key',60);
   RAISE EXCEPTION 'unbound_login_was_authorized';
 EXCEPTION WHEN OTHERS THEN
   IF SQLERRM NOT LIKE '%fenced_executor_unbound%' THEN RAISE; END IF;
 END;
END $login$;
SQL

# Non-sensitive assertions run only as the ephemeral fixture administrator.
PGUSER=postgres PGPASSWORD="$admin_password" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
SELECT public.assert_true(
  (SELECT status='completed' AND fenced_token IS NULL
   FROM hl_control.tasks WHERE task_id='fenced_password_login_a'),
  'authenticated_login_a_completed_and_revoked_token');
SELECT public.assert_true(
  (SELECT status='dead_letter' AND fenced_token IS NULL
   FROM hl_control.tasks WHERE task_id='fenced_password_login_b'),
  'authenticated_login_b_aborted_own_project');
SELECT public.assert_true(
  (SELECT status='held' AND lease_owner IS NULL
   FROM hl_control.tasks WHERE task_id='fenced_password_paid_a'),
  'authenticated_login_never_authorized_paid_model');
SQL

# A second fixture verifies durability between separate authenticated sessions.
# The lease token is held only in test process state; never print it.
fixture_id='fenced_password_login_durable'
fixture_key='login-durable-20261213-task-key'
PGUSER=postgres PGPASSWORD="$admin_password" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
INSERT INTO hl_control.tasks
  (task_id,project_id,payload,risk_tier,status,stages,current_stage,max_attempts)
VALUES ('fenced_password_login_durable','humanity-loop',
  '{"fencing_required":"true","idempotency_key":"login-durable-20261213-task-key",
    "execution_mode":"deterministic_only","external_actions":false,
    "model_calls":0,"max_provider_credits":0}'::jsonb,
  0,'held','["scout","outcome"]','scout',3);
SQL
lease="$(PGUSER=hl_test_executor_a PGPASSWORD="$password_a" \
  psql -X -v ON_ERROR_STOP=1 -Atq -v fixture_id="$fixture_id" -v fixture_key="$fixture_key" <<'SQL'
SELECT lease_epoch, lease_token
FROM hl_control.fenced_executor_claim_v1(:'fixture_id', :'fixture_key', 60);
SQL
)"
IFS='|' read -r epoch token <<< "$lease"
[[ "$epoch" == 1 && "$token" =~ ^[0-9a-f-]{36}$ ]]
unset lease

# Session A exited normally immediately after committing the claim, without
# finishing the action. A separate connection must see the bounded lease.
PGUSER=postgres PGPASSWORD="$admin_password" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
SELECT public.assert_true(
  (SELECT status='leased' AND fenced_epoch=1 AND fenced_token IS NOT NULL
          AND current_stage='scout' AND lease_expires_at>clock_timestamp()
   FROM hl_control.tasks WHERE task_id='fenced_password_login_durable'),
  'restricted_claim_is_durable_after_disconnect');
SQL

# Even possession of the current test token cannot cross the project boundary.
if error="$(PGUSER=hl_test_executor_b PGPASSWORD="$password_b" \
  HL_TEST_TOKEN="$token" psql -X -q -v ON_ERROR_STOP=1 2>&1 <<'SQL'
\getenv lease_token HL_TEST_TOKEN
SELECT status FROM hl_control.fenced_executor_advance_v1(
 'fenced_password_login_durable',1,:'lease_token'::uuid,
 'scout','{"review_plan_only":true}'::jsonb,'outcome',false);
SQL
)"; then
  echo "FAIL: second executor could use another project's token" >&2
  exit 1
fi
case "$error" in
  *fenced_executor_task_out_of_scope*|*fenced_stage_stale_or_unauthorized*) ;;
  *) echo "FAIL: cross-project rejection had an unexpected cause" >&2; exit 1 ;;
esac
unset error

PGUSER=hl_test_executor_a PGPASSWORD="$password_a" \
  HL_TEST_TOKEN="$token" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
\getenv lease_token HL_TEST_TOKEN
SELECT status FROM hl_control.fenced_executor_advance_v1(
 'fenced_password_login_durable',1,:'lease_token'::uuid,
 'scout','{"review_plan_only":true,"external_actions":0}'::jsonb,'outcome',false);
SQL
PGUSER=postgres PGPASSWORD="$admin_password" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
SELECT public.assert_true(
  (SELECT status='leased' AND current_stage='outcome'
   FROM hl_control.tasks WHERE task_id='fenced_password_login_durable'),
  'restricted_advance_committed_in_separate_login');
-- Deterministic time control, isolated fixture only.
UPDATE hl_control.tasks SET lease_expires_at=clock_timestamp()-interval '1 second'
WHERE task_id='fenced_password_login_durable';
SQL
if error="$(PGUSER=hl_test_executor_a PGPASSWORD="$password_a" \
  HL_TEST_TOKEN="$token" psql -X -q -v ON_ERROR_STOP=1 2>&1 <<'SQL'
\getenv lease_token HL_TEST_TOKEN
SELECT status FROM hl_control.fenced_executor_advance_v1(
 'fenced_password_login_durable',1,:'lease_token'::uuid,
 'outcome','{"must_not_commit":true}'::jsonb,NULL,true);
SQL
)"; then
  echo "FAIL: expired token advanced after a committed disconnect" >&2
  exit 1
fi
case "$error" in
  *fenced_stage_stale_or_unauthorized*) ;;
  *) echo "FAIL: expired-token rejection had an unexpected cause" >&2; exit 1 ;;
esac
unset error token epoch

PGUSER=postgres PGPASSWORD="$admin_password" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
SELECT hl_control.expire_fenced_task_v1('fenced_password_login_durable');
SELECT public.assert_true(
  (SELECT status='dead_letter' AND lease_owner IS NULL AND fenced_token IS NULL
   FROM hl_control.tasks WHERE task_id='fenced_password_login_durable'),
  'expired_committed_work_dead_letters_without_requeue');
SQL

# Fault injection: terminate ONLY our authenticated backend after an explicit
# commit has made its lease visible to another connection, but before it can
# advance a stage. This is distinct from a normal client exit above.
crash_app="hl_fenced_crash_$(openssl rand -hex 12)"
crash_client=''
cleanup_crash_client() {
  if [[ -n "$crash_client" ]]; then
    kill "$crash_client" 2>/dev/null || true
    wait "$crash_client" 2>/dev/null || true
  fi
}
trap cleanup_crash_client EXIT
trap 'exit 1' INT TERM

PGUSER=postgres PGPASSWORD="$admin_password" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
SELECT public.assert_true(
  current_database()='foundry_ci' AND current_user='postgres'
  AND current_setting('server_version_num')::integer BETWEEN 170000 AND 179999
  AND EXISTS (SELECT 1 FROM hl_control.tasks WHERE task_id='fenced_password_login_a'
               AND status='completed'),
  'fault_injection_disposable_pg17_fixture_only');
INSERT INTO hl_control.tasks
  (task_id,project_id,payload,risk_tier,status,stages,current_stage,max_attempts)
VALUES ('fenced_password_crash','humanity-loop',
  '{"fencing_required":"true","idempotency_key":"login-crash-first-20261227",
    "execution_mode":"deterministic_only","external_actions":false,
    "model_calls":0,"max_provider_credits":0}'::jsonb,
  0,'held','["scout","outcome"]','scout',3);
SQL

# Keep the same backend alive after COMMIT, waiting in a bounded no-op.
# Nothing in this session advances the task. Do not log its output/credentials.
PGUSER=hl_test_executor_a PGPASSWORD="$password_a" PGAPPNAME="$crash_app" \
  timeout --kill-after=2s 35s psql -X -q -v ON_ERROR_STOP=1 >/dev/null 2>&1 <<'SQL' &
BEGIN;
SELECT lease_epoch FROM hl_control.fenced_executor_claim_v1(
 'fenced_password_crash','login-crash-first-20261227',60);
COMMIT;
SELECT pg_sleep(30);
SQL
crash_client=$!

# An independently visible leased row plus a uniquely tagged restricted
# backend in PgSleep proves the CLAIM committed before the crash injection.
# No fixed sleep race: use a 10-second polling deadline and bounded queries.
crash_pid=''
deadline=$((SECONDS + 10))
while (( SECONDS < deadline )); do
  crash_pid="$(PGUSER=postgres PGPASSWORD="$admin_password" \
    timeout --kill-after=1s 3s psql -X -Atq -v ON_ERROR_STOP=1 -v crash_app="$crash_app" <<'SQL'
SELECT a.pid FROM pg_catalog.pg_stat_activity a
WHERE a.datname='foundry_ci' AND a.usename='hl_test_executor_a'
  AND a.application_name=:'crash_app' AND a.backend_type='client backend'
  AND a.state='active' AND a.wait_event_type='Timeout' AND a.wait_event='PgSleep'
  AND strpos(a.query,'SELECT pg_sleep(30)')=1
  AND a.pid<>pg_backend_pid()
  AND EXISTS (SELECT 1 FROM hl_control.tasks
    WHERE task_id='fenced_password_crash' AND status='leased'
      AND fenced_epoch=1 AND fenced_token IS NOT NULL AND lease_owner='fenced_worker_a'
      AND current_stage='scout' AND stage_results='{}'::jsonb
      AND lease_expires_at>clock_timestamp());
SQL
)"
  if [[ "$crash_pid" =~ ^[1-9][0-9]*$ ]]; then break; fi
  if [[ -n "$crash_pid" ]]; then
    echo "FAIL: fault-injection session identity is ambiguous" >&2
    exit 1
  fi
  sleep 0.2
done
if [[ ! "$crash_pid" =~ ^[1-9][0-9]*$ ]]; then
  echo "FAIL: no independently committed claim and waiting restricted backend" >&2
  exit 1
fi

# Retain only the synthetic old fence in shell state to emulate a paused
# executor's surviving credential. Neither token nor database output is logged.
old_token="$(PGUSER=postgres PGPASSWORD="$admin_password" \
  psql -X -Atq -v ON_ERROR_STOP=1 <<'SQL'
SELECT fenced_token FROM hl_control.tasks WHERE task_id='fenced_password_crash'
  AND status='leased' AND fenced_epoch=1 AND lease_owner='fenced_worker_a';
SQL
)"
[[ "$old_token" =~ ^[0-9a-f-]{36}$ ]]

# Re-check the PID, app tag, role, DB, waiting statement and the committed
# lease in the termination statement itself; never terminate arbitrary PIDs.
terminated="$(PGUSER=postgres PGPASSWORD="$admin_password" \
  timeout --kill-after=1s 8s psql -X -Atq -v ON_ERROR_STOP=1 -v kill_pid="$crash_pid" -v crash_app="$crash_app" <<'SQL'
SELECT pg_catalog.pg_terminate_backend(a.pid,5000)
FROM pg_catalog.pg_stat_activity a
WHERE a.pid=:'kill_pid'::integer AND a.pid<>pg_backend_pid()
  AND a.datname='foundry_ci' AND a.usename='hl_test_executor_a'
  AND a.application_name=:'crash_app' AND a.backend_type='client backend'
  AND a.state='active' AND a.wait_event_type='Timeout' AND a.wait_event='PgSleep'
  AND strpos(a.query,'SELECT pg_sleep(30)')=1
  AND EXISTS (SELECT 1 FROM hl_control.tasks
    WHERE task_id='fenced_password_crash' AND status='leased'
      AND fenced_epoch=1 AND fenced_token IS NOT NULL AND lease_owner='fenced_worker_a'
      AND current_stage='scout' AND stage_results='{}'::jsonb
      AND lease_expires_at>clock_timestamp());
SQL
)"
[[ "$terminated" == t ]]
crash_status=0
wait "$crash_client" || crash_status=$?
crash_client=''
# psql reports 2 for a broken noninteractive connection, or 3 for an
# ON_ERROR_STOP script error. A timeout wrapper exit (124/137) is not proof.
if [[ "$crash_status" != 2 && "$crash_status" != 3 ]]; then
  echo "FAIL: terminated backend client did not report a psql connection/script error" >&2
  exit 1
fi
trap - EXIT INT TERM

# The actual terminated session must be gone; the claim must still be durable
# and no result or attempt was invented merely because transport was lost.
PGUSER=postgres PGPASSWORD="$admin_password" HL_TEST_TOKEN="$old_token" \
  psql -X -q -v ON_ERROR_STOP=1 -v crash_app="$crash_app" <<'SQL'
\getenv old_token HL_TEST_TOKEN
SELECT public.assert_true(
  NOT EXISTS (SELECT 1 FROM pg_catalog.pg_stat_activity
              WHERE application_name=:'crash_app' AND datname='foundry_ci'),
  'fault_injection_restricted_backend_is_gone');
SELECT public.assert_true(
  (SELECT status='leased' AND fenced_epoch=1 AND fenced_token=:'old_token'::uuid
      AND current_stage='scout' AND stage_results='{}'::jsonb AND attempts=0
      AND lease_owner='fenced_worker_a' AND lease_expires_at>clock_timestamp()
   FROM hl_control.tasks WHERE task_id='fenced_password_crash')
  AND (SELECT count(*)=1 FROM hl_control.events
       WHERE task_id='fenced_password_crash' AND event_type='fenced_task_claimed')
  AND NOT EXISTS (SELECT 1 FROM hl_control.dead_letters
                  WHERE task_id='fenced_password_crash'),
  'committed_claim_survived_abrupt_backend_termination');
SQL

# Even a fresh password-authenticated connection for the same worker cannot
# claim the task while its old generation remains leased.
if error="$(PGUSER=hl_test_executor_a PGPASSWORD="$password_a" \
  psql -X -q -v ON_ERROR_STOP=1 2>&1 <<'SQL'
SELECT lease_epoch FROM hl_control.fenced_executor_claim_v1(
 'fenced_password_crash','login-crash-first-20261227',60);
SQL
)"; then
  echo "FAIL: second claim accepted before explicit recovery" >&2
  exit 1
fi
case "$error" in
  *fenced_task_unavailable_or_already_leased*) ;;
  *) echo "FAIL: second claim rejected for an unexpected reason" >&2; exit 1 ;;
esac
unset error

# Deterministically expire ONLY this synthetic row. The old legacy expiry
# path must not auto-requeue it; explicit admin expiration must dead-letter it.
PGUSER=postgres PGPASSWORD="$admin_password" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
UPDATE hl_control.tasks SET lease_expires_at=clock_timestamp()-interval '1 second'
WHERE task_id='fenced_password_crash' AND status='leased' AND fenced_epoch=1;
SELECT hl_control.release_expired_leases();
SELECT public.assert_true(
  (SELECT status='leased' AND fenced_epoch=1 AND attempts=0
   FROM hl_control.tasks WHERE task_id='fenced_password_crash'),
  'crashed_fenced_task_cannot_be_automatically_requeued');
SELECT public.assert_true(
  (hl_control.expire_fenced_task_v1('fenced_password_crash')).status='dead_letter',
  'expired_crashed_generation_dead_letters_without_replay');
SELECT public.assert_true(
  (SELECT status='dead_letter' AND fenced_token IS NULL AND lease_owner IS NULL
       AND lease_expires_at IS NULL AND fenced_epoch=1 AND attempts=1
   FROM hl_control.tasks WHERE task_id='fenced_password_crash'),
  'terminated_generation_is_revoked_once');
SQL

if error="$(PGUSER=hl_test_executor_a PGPASSWORD="$password_a" \
  psql -X -q -v ON_ERROR_STOP=1 2>&1 <<'SQL'
SELECT lease_epoch FROM hl_control.fenced_executor_claim_v1(
 'fenced_password_crash','login-crash-first-20261227',60);
SQL
)"; then
  echo "FAIL: dead-lettered task auto-claimed without review" >&2
  exit 1
fi
case "$error" in
  *fenced_task_unavailable_or_already_leased*) ;;
  *) echo "FAIL: dead-letter claim rejected for an unexpected reason" >&2; exit 1 ;;
esac
unset error

# Explicit SYNTHETIC admin review/rearm only. Use the same authenticated
# worker with a fresh operation key; no new live retry authority is implied.
PGUSER=postgres PGPASSWORD="$admin_password" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
UPDATE hl_control.tasks
SET status='held',payload=jsonb_set(payload,'{idempotency_key}',
    '"login-crash-reviewed-20261227"')
WHERE task_id='fenced_password_crash' AND status='dead_letter' AND fenced_epoch=1
  AND fenced_token IS NULL AND lease_owner IS NULL;
SQL
new_lease="$(PGUSER=hl_test_executor_a PGPASSWORD="$password_a" \
  psql -X -Atq -v ON_ERROR_STOP=1 <<'SQL'
SELECT lease_epoch,lease_token FROM hl_control.fenced_executor_claim_v1(
 'fenced_password_crash','login-crash-reviewed-20261227',60);
SQL
)"
IFS='|' read -r new_epoch new_token <<< "$new_lease"
[[ "$new_epoch" == 2 && "$new_token" =~ ^[0-9a-f-]{36}$ && "$new_token" != "$old_token" ]]
unset new_lease

# Even with the same worker identity and current stage, the stale credential
# from before backend termination must not commit under the new generation.
if error="$(PGUSER=hl_test_executor_a PGPASSWORD="$password_a" HL_TEST_TOKEN="$old_token" \
  psql -X -q -v ON_ERROR_STOP=1 2>&1 <<'SQL'
\getenv old_token HL_TEST_TOKEN
SELECT status FROM hl_control.fenced_executor_advance_v1(
 'fenced_password_crash',1,:'old_token'::uuid,
 'scout','{"stale_result":true}'::jsonb,'outcome',false);
SQL
)"; then
  echo "FAIL: terminated generation advanced the rearmed task" >&2
  exit 1
fi
case "$error" in
  *fenced_stage_stale_or_unauthorized*) ;;
  *) echo "FAIL: stale generation rejected for an unexpected reason" >&2; exit 1 ;;
esac
unset error old_token

# Only the explicit new receipt can complete the bounded synthetic stages.
PGUSER=hl_test_executor_a PGPASSWORD="$password_a" HL_TEST_TOKEN="$new_token" \
  psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
\getenv new_token HL_TEST_TOKEN
SELECT status FROM hl_control.fenced_executor_advance_v1(
 'fenced_password_crash',2,:'new_token'::uuid,
 'scout','{"review_plan_only":true}'::jsonb,'outcome',false);
SELECT status FROM hl_control.fenced_executor_advance_v1(
 'fenced_password_crash',2,:'new_token'::uuid,
 'outcome','{"human_review_required":true,"external_actions":0}'::jsonb,NULL,true);
SQL
unset new_epoch new_token

# Validate actual audit counts and contents before removing only this test's
# synthetic records. Other fixture rows/roles remain untouched for later CI.
PGUSER=postgres PGPASSWORD="$admin_password" psql -X -q -v ON_ERROR_STOP=1 <<'SQL'
SELECT public.assert_true(
  (SELECT status='completed' AND fenced_epoch=2 AND fenced_token IS NULL
       AND lease_owner IS NULL AND lease_expires_at IS NULL AND attempts=1
       AND stage_results='{"scout":{"review_plan_only":true},
         "outcome":{"human_review_required":true,"external_actions":0}}'::jsonb
   FROM hl_control.tasks WHERE task_id='fenced_password_crash')
  AND (SELECT count(*)=2 FROM hl_control.events
       WHERE task_id='fenced_password_crash' AND event_type='fenced_task_claimed')
  AND (SELECT count(*)=1 FROM hl_control.events
       WHERE task_id='fenced_password_crash' AND event_type='fenced_lease_expired_dead_letter')
  AND (SELECT count(*)=1 FROM hl_control.events
       WHERE task_id='fenced_password_crash' AND event_type='fenced_stage_advanced'
         AND payload->>'epoch'='2')
  AND (SELECT count(*)=1 FROM hl_control.events
       WHERE task_id='fenced_password_crash' AND event_type='fenced_task_completed'
         AND payload->>'epoch'='2')
  AND (SELECT count(*)=1 FROM hl_control.dead_letters
       WHERE task_id='fenced_password_crash'),
  'only_reviewed_new_generation_completed_after_real_backend_crash');

BEGIN;
DELETE FROM hl_control.events WHERE task_id='fenced_password_crash';
DELETE FROM hl_control.dead_letters WHERE task_id='fenced_password_crash';
DELETE FROM hl_control.tasks WHERE task_id='fenced_password_crash';
SELECT public.assert_true(
  NOT EXISTS (SELECT 1 FROM hl_control.tasks WHERE task_id='fenced_password_crash')
  AND NOT EXISTS (SELECT 1 FROM hl_control.events WHERE task_id='fenced_password_crash')
  AND NOT EXISTS (SELECT 1 FROM hl_control.dead_letters WHERE task_id='fenced_password_crash'),
  'isolated_crash_fixture_cleaned');
COMMIT;
SQL
echo "G3_RESTRICTED_COMMITTED_CLAIM_BACKEND_CRASH_RECOVERY_PASSED"

unset password_a password_b password_unbound admin_password
echo "G3_REAL_PASSWORD_AUTHENTICATED_RESTRICTED_LOGIN_PASSED"
