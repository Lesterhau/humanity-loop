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

async function callGateway(
  body: Record<string, unknown>,
  nodeToken?: string,
) {
  const response = await fetch(NODE_GATEWAY, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(nodeToken ? { "x-node-token": nodeToken } : {}),
    },
    body: JSON.stringify(body),
    cache: "no-store",
  });

  const data = await response.json().catch(() => ({
    error: "invalid_gateway_response",
  }));

  if (!response.ok) {
    throw new Error(
      typeof data?.detail === "string"
        ? data.detail
        : typeof data?.error === "string"
          ? data.error
          : `Contributor gateway failed: ${response.status}`,
    );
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
  return callGateway({ action: "checkin", ...input }, nodeToken);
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
  return callGateway({ action: "submit", ...input }, nodeToken);
}

export function setContributorNodeStatus(
  nodeToken: string,
  status: "pause" | "resume" | "revoke",
) {
  return callGateway({ action: status }, nodeToken);
}
