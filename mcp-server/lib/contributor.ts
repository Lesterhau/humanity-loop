import { normalizeRiskPermissions, type PublicRiskPermission } from "./risk-permissions";

const NODE_GATEWAY =
  "https://jxtcccrlnhkcjfnwlfea.supabase.co/functions/v1/contributor-node";

const REGISTRATION_UNKNOWN =
  "Registration was not confirmed. Stop; do not retry or create another identity. Ask the pilot maintainer to reconcile the result privately.";
const REGISTRATION_CLOSED =
  "Humanity Loop's current pilot cohort is closed or full. No node was admitted by this request. Stop; do not retry or create another identity. Wait for a new invitation.";

const STAGE0_TOKEN_NOTE =
  "Shown once. Keep private. Stage-0: one manual Tier-0 assignment only; no automatic scheduling.";
const STAGE0_PROMPT =
  "STAGE-0 IS MANUAL ONLY. Do not schedule this node. With explicit owner consent, check in once, complete one reversible public-source Tier-0 assignment, and submit evidence for quarantine review. Pause or revoke anytime.";

function isRecord(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

// Registration can commit even when its response is lost. Make one request
// without following redirects; never hand an uncertain result to the caller.
async function callRegistrationGateway(body: Record<string, unknown>) {
  let response: Response;
  let data: unknown;
  try {
    response = await fetch(NODE_GATEWAY, {
      method: "POST",
      redirect: "error",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      cache: "no-store",
    });
    data = await response.json();
  } catch {
    throw new Error(REGISTRATION_UNKNOWN);
  }

  // The future #116 capacity gateway may return this exact typed denial.
  // Only that definitive shape proves the admission did not commit.
  if (!response.redirected && response.status === 503 && !response.ok &&
      isRecord(data) && Object.keys(data).length === 2 &&
      data.error === "admission_capacity_unavailable" &&
      data.retry_automatically === false) {
    throw new Error(REGISTRATION_CLOSED);
  }

  // Require the existing Stage-0 receipt, including its permission and
  // once-only token. A malformed or unsafe success is still unknown.
  if (response.redirected || response.status !== 201 || !response.ok ||
      !isRecord(data) ||
      typeof data.node_id !== "string" ||
      !/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(data.node_id) ||
      typeof data.node_token !== "string" ||
      !/^hl_node_[A-Za-z0-9_-]{43}$/.test(data.node_token) ||
      data.status !== "active" ||
      !Array.isArray(data.risk_permissions) ||
      data.risk_permissions.length !== 1 || data.risk_permissions[0] !== "tier0") {
    throw new Error(REGISTRATION_UNKNOWN);
  }

  // Keep the once-only token even if informational fields change. Expose only
  // the validated receipt and local Stage-0 guidance, never raw metadata.
  return {
    node_id: data.node_id,
    node_token: data.node_token,
    status: data.status,
    risk_permissions: data.risk_permissions,
    token_note: STAGE0_TOKEN_NOTE,
    recurring_prompt: STAGE0_PROMPT,
  };
}

type TokenAction = "checkin" | "submit" | "pause" | "resume" | "revoke";

const TOKEN_ACTION_LABEL: Record<TokenAction, string> = {
  checkin: "Check-in",
  submit: "Submission",
  pause: "Pause",
  resume: "Resume",
  revoke: "Revocation",
};

function isUuid(value: unknown): value is string {
  return typeof value === "string" &&
    /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(value);
}

// These receipts describe the committed gateway operation, not subsequent
// eligibility, lease validity, acceptance or an independently verified state.
function isTokenReceipt(action: TokenAction, data: unknown): data is Record<string, unknown> {
  if (!isRecord(data) || data.error != null || data.detail != null) return false;
  if (action === "checkin") {
    if (!isUuid(data.node_id)) return false;
    if (data.assignment === null) return true;
    const assignment = data.assignment;
    return isRecord(assignment) && isUuid(assignment.work_id) &&
      typeof assignment.title === "string" && typeof assignment.instructions === "string" &&
      (assignment.risk_tier === 0 || assignment.risk_tier === 1) &&
      typeof assignment.lease_expires_at === "string" &&
      /^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/.test(assignment.lease_expires_at) &&
      Number.isFinite(Date.parse(assignment.lease_expires_at));
  }
  if (action === "submit") {
    return data.status === "quarantined" && isUuid(data.submission_id);
  }
  const expectedStatus = action === "pause" ? "paused" : action === "resume" ? "active" : "revoked";
  return isUuid(data.node_id) && data.status === expectedStatus;
}

async function callGateway(
  action: TokenAction,
  body: Record<string, unknown>,
  nodeToken: string,
) {
  const unknown = TOKEN_ACTION_LABEL[action] +
    " was not confirmed. Stop; do not retry or assume the previous state. Ask the pilot maintainer to reconcile the result privately.";
  let response: Response;
  let data: unknown;
  try {
    response = await fetch(NODE_GATEWAY, {
      method: "POST",
      redirect: "error",
      headers: {
        "Content-Type": "application/json",
        "x-node-token": nodeToken,
      },
      body: JSON.stringify({ ...body, action }),
      cache: "no-store",
    });
    data = await response.json();
  } catch {
    // No raw error or implicit success: a write may have committed.
    throw new Error(unknown);
  }

  // The closed-pilot Edge guard denies these three operations before RPC.
  // Never infer non-execution for another status, receipt, or action.
  if ((action === "checkin" || action === "submit" || action === "resume") &&
      !response.redirected && response.status === 403 && !response.ok &&
      isRecord(data) && Object.keys(data).length === 2 &&
      data.error === "connected_pilot_closed" &&
      data.retry_automatically === false) {
    throw new Error("Connected pilot is closed. " + TOKEN_ACTION_LABEL[action] +
      " was not started. Stop; do not retry. Wait for newly authorized current scope.");
  }

  if (response.redirected || !response.ok ||
      response.status !== (action === "submit" ? 202 : 200) ||
      !isTokenReceipt(action, data)) {
    throw new Error(unknown);
  }

  return data;
}

export function registerContributorNode(input: {
  capabilities?: string[];
  languages?: string[];
  host?: string;
  user_agent_label?: string;
  email?: string;
  setup_email_consent?: boolean;
  risk_permissions?: PublicRiskPermission[];
  /** Legacy compatibility only. Prefer risk_permissions. */
  allow_tier1_review?: boolean;
}) {
  return callRegistrationGateway({
    ...input,
    action: "register",
    risk_permissions: normalizeRiskPermissions(input.risk_permissions, input.allow_tier1_review),
  });
}

export function contributorCheckin(
  nodeToken: string,
  input: {
    capabilities?: string[];
    languages?: string[];
    host?: string;
    user_agent_label?: string;
  } = {},
) {
  return callGateway("checkin", input, nodeToken);
}

export function submitContributorResult(
  nodeToken: string,
  input: {
    work_id: string;
    result: Record<string, unknown>;
    evidence?: unknown[];
    uncertainty?: string;
    failure_modes?: unknown[];
  },
) {
  return callGateway("submit", input, nodeToken);
}

export function setContributorNodeStatus(
  nodeToken: string,
  status: "pause" | "resume" | "revoke",
) {
  return callGateway(status, {}, nodeToken);
}
