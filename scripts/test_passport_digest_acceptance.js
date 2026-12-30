'use strict';
// Offline acceptance only: no database, mail, provider, or real-person inputs.
const path = require('node:path');
const assert = require('node:assert/strict');
const { test } = require('node:test');
const fixture = require(path.join(__dirname, 'fixtures/passport_digest_acceptance.json'));

function project(defaults, scenario) {
  const { expected, events, as_of, ...data } = scenario;
  const cfg = { ...defaults, ...data };
  if (cfg.synthetic !== true || !/^FIXTURE-\d+$/.test(cfg.fixture_id) ||
      !/^FIXTURE-\d+$/.test(cfg.recipient_id)) throw new Error('fictional records only');
  const stop = Date.parse(as_of);
  if (!Number.isFinite(stop)) throw new Error('invalid fictional window');
  const day = new Date(stop);
  const month = Date.UTC(day.getUTCFullYear(), day.getUTCMonth(), 1);
  const midnight = Date.UTC(day.getUTCFullYear(), day.getUTCMonth(), day.getUTCDate());
  const monday = midnight - ((day.getUTCDay() + 6) % 7) * 86400000;
  const seen = new Map();
  for (const event of events) {
    const at = Date.parse(event.time);
    if (!/^FIXTURE-EVENT-\d+$/.test(event.id) || !Number.isFinite(at) ||
        !['sent','acknowledged','corrected','independently_verified_correction'].includes(event.level) ||
        typeof event.verified_attribution !== 'boolean') throw new Error('invalid fictional event');
    const signature = JSON.stringify([at, event.level, event.verified_attribution]);
    if (seen.has(event.id) && seen.get(event.id).signature !== signature) throw new Error('conflicting event replay');
    seen.set(event.id, { at, signature, level: event.level, attributed: event.verified_attribution });
  }
  const observed = [...seen.values()].filter(e => e.at <= stop).sort((a,b) => a.at-b.at);
  // Only evidence advancing the same case creates digest-worthy activity.
  const rank = ['sent', 'acknowledged', 'corrected', 'independently_verified_correction'];
  const transitions = [];
  for (const e of observed) {
    if (rank.indexOf(e.level) > rank.indexOf(transitions.at(-1)?.level)) transitions.push(e);
  }
  const latest = transitions.at(-1);
  // Private recipient projection fails closed before count, status or attribution.
  // This is the owner's public-preview control, not a separate public directory.
  // Revocation or a malformed revocation flag withholds future projections; it is not erasure.
  const visible = cfg.recipient_id === cfg.fixture_id && cfg.record_opt_in === true && cfg.revoked === false && !!latest;
  const blocked = cfg.correction_pending === true;
  const eligible = visible && !blocked && cfg.email_opt_in === true;
  const ver = observed.find(e => e.level === 'independently_verified_correction');
  const movedThisWeek = transitions.some(e => e.at >= monday);
  const movedThisMonth = transitions.some(e => e.at >= month);
  return {
    distinct_count: Number(visible),
    weekly_wins: Number(eligible && !!ver && ver.at >= monday),
    monthly_wins: Number(eligible && !!ver && ver.at >= month),
    include_weekly_email: eligible && movedThisWeek,
    include_monthly_email: eligible && movedThisMonth,
    public_preview: visible && !blocked && cfg.public_opt_in === true,
    credited_human_minutes: 0,
    attribution_claim: visible && !blocked && !!ver && ver.attributed,
    level: !visible ? 'withheld' : blocked ? 'under_correction' : latest.level,
  };
}
for (const vector of fixture.cases) test(vector.key, () => {
  assert.equal(fixture.synthetic, true);
  assert.deepEqual(project(fixture.defaults, vector), vector.expected);
});
test('conflicting replay does not silently change a receipt', () => {
  const v = fixture.cases[0];
  assert.throws(() => project(fixture.defaults, {
    ...v, events: [v.events[0], { ...v.events[0], level: 'corrected' }],
  }), /conflicting event replay/);
});
test('future events do not enter current digest views', () => {
  const v = fixture.cases[2];
  assert.deepEqual(project(fixture.defaults, { ...v, as_of: fixture.cases[0].as_of }), fixture.cases[0].expected);
});
test('a delayed lower-stage receipt cannot downgrade a verified correction', () => {
  const v = fixture.cases[2];
  assert.deepEqual(project(fixture.defaults, { ...v, events: [...v.events, {
    id: 'FIXTURE-EVENT-030', time: '2026-12-21T18:00:00Z', level: 'acknowledged',
    verified_attribution: false,
  }] }), v.expected);
});
test('repeated verification later does not create a new digest entry', () => {
  const v = fixture.cases[2];
  assert.deepEqual(project(fixture.defaults, { ...v, as_of: '2027-01-05T20:00:00Z',
    events: [...v.events, {
      id: 'FIXTURE-EVENT-031', time: '2027-01-05T16:00:00Z',
      level: 'independently_verified_correction', verified_attribution: false,
    }],
  }), { ...v.expected, weekly_wins: 0, monthly_wins: 0, include_weekly_email: false, include_monthly_email: false });
});
