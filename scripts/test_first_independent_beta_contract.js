'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const s=fs.readFileSync('FIRST-INDEPENDENT-BETA.md','utf8');

test('beta guide never treats an expired example as a guaranteed assignment',()=>{
 assert.match(s,/no matching unexpired task and lease, stop/);
 assert.match(s,/An open record does not guarantee a claimable lease/);
 assert.match(s,/Do only the Tier-0 task actually assigned by the live tool/);
 assert.match(s,/report `idle`/);
 assert.doesNotMatch(s,/intended first useful task is the \[Texas WIC/);
});

test('consent, retention and safe one-off work remain explicit',()=>{
 assert.match(s,/Revocation is not deletion/);
 assert.match(s,/no verified fixed retention or full-erasure deadline/);
 assert.match(s,/\[public browser starter\]\(https:\/\/humanity-loop\.vercel\.app\/try\) without registering/);
 assert.match(s,/The reviewer.*must independently establish/s);
 assert.match(s,/Do not schedule anything for this one-time beta/);
});

test('registration is limited to invited first-time testers while the window is open',()=>{
 const registration = s.split('\n').find(line => line.startsWith('2. '));
 assert.ok(registration, 'missing registration step');
 assert.match(registration,/not a personal invitation/);
 assert.match(registration,/Stop if .*the current window has closed/);
 assert.match(registration,/Use an existing valid pass/);
 assert.match(registration,/registration may already have succeeded, stop and ask the reviewer privately/);
 assert.match(registration,/Only a consenting, invited first-time tester should call/);
});

test('unknown submission delivery is not a retry, acceptance or impact signal',()=>{
 assert.match(s,/Submit once, before the assignment window and your lease expire/);
 assert.match(s,/Do not check in again to extend the lease/);
 assert.match(s,/delivery is unknown\. Do not submit again or register a second node/);
 assert.match(s,/does not mean it was accepted/);
 assert.match(s,/beneficiary impact only after separate verification/);
});
