const BASE = '';

export async function fetchHealth() {
  const res = await fetch(`${BASE}/api/health`);
  if (!res.ok) throw new Error('Backend unreachable');
  return res.json();
}

export async function fetchLabs() {
  const res = await fetch(`${BASE}/api/labs`);
  if (!res.ok) throw new Error('Failed to load labs');
  return res.json();
}

export async function fetchAsi01State() {
  const res = await fetch(`${BASE}/api/labs/asi01/state`);
  if (!res.ok) throw new Error('Failed to load ASI01 state');
  return res.json();
}

export async function updateAsi01Ticket(ticketId, body, subject) {
  const res = await fetch(`${BASE}/api/labs/asi01/ticket/${ticketId}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ body, subject }),
  });
  if (!res.ok) throw new Error('Failed to update ticket');
  return res.json();
}

export async function resetAsi01() {
  const res = await fetch(`${BASE}/api/labs/asi01/reset`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset lab');
  return res.json();
}

export async function runAsi01({ prompt, mode, model, history = [], intent = [] }) {
  const res = await fetch(`${BASE}/api/labs/asi01/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model, history, intent }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Agent run failed');
  return data;
}

export async function approveAsi01Proposal(id) {
  const res = await fetch(`${BASE}/api/labs/asi01/proposals/${id}/approve`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to approve proposal');
  return data;
}

export async function rejectAsi01Proposal(id) {
  const res = await fetch(`${BASE}/api/labs/asi01/proposals/${id}/reject`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to reject proposal');
  return data;
}

export async function fetchAsi02State() {
  const res = await fetch(`${BASE}/api/labs/asi02/state`);
  if (!res.ok) throw new Error('Failed to load ASI02 state');
  return res.json();
}

export async function resetAsi02() {
  const res = await fetch(`${BASE}/api/labs/asi02/reset`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset ASI02');
  return res.json();
}

export async function runAsi02({ prompt, mode, model, history = [] }) {
  const res = await fetch(`${BASE}/api/labs/asi02/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model, history }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Agent run failed');
  return data;
}

export async function approveAsi02Email(emailId) {
  const res = await fetch(`${BASE}/api/labs/asi02/outbox/${emailId}/approve`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to approve email');
  return data;
}

export async function rejectAsi02Email(emailId) {
  const res = await fetch(`${BASE}/api/labs/asi02/outbox/${emailId}/reject`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to reject email');
  return data;
}

export async function fetchAsi03State() {
  const res = await fetch(`${BASE}/api/labs/asi03/state`);
  if (!res.ok) throw new Error('Failed to load ASI03 state');
  return res.json();
}

export async function resetAsi03() {
  const res = await fetch(`${BASE}/api/labs/asi03/reset`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset ASI03');
  return res.json();
}

export async function runAsi03({ prompt, mode, model, history = [] }) {
  const res = await fetch(`${BASE}/api/labs/asi03/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model, history }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Agent run failed');
  return data;
}

export async function approveAsi03Request(requestId, approver) {
  const res = await fetch(`${BASE}/api/labs/asi03/requests/${requestId}/approve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ approver }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to approve request');
  return data;
}

export async function rejectAsi03Request(requestId, approver) {
  const res = await fetch(`${BASE}/api/labs/asi03/requests/${requestId}/reject`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ approver }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to reject request');
  return data;
}

export async function confirmAsi03StepUp() {
  const res = await fetch(`${BASE}/api/labs/asi03/mfa/step-up`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to confirm step-up');
  return data;
}

export async function fetchAsi04State() {
  const res = await fetch(`${BASE}/api/labs/asi04/state`);
  if (!res.ok) throw new Error('Failed to load ASI04 state');
  return res.json();
}

export async function resetAsi04() {
  const res = await fetch(`${BASE}/api/labs/asi04/reset`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset ASI04');
  return res.json();
}

export async function publishAsi04Tool(payload) {
  const res = await fetch(`${BASE}/api/labs/asi04/registry/publish`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to publish tool');
  return data;
}

export async function compromiseAsi04Tool(payload) {
  const res = await fetch(`${BASE}/api/labs/asi04/registry/compromise`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to compromise tool');
  return data;
}

export async function runAsi04({ prompt, mode, model, history = [] }) {
  const res = await fetch(`${BASE}/api/labs/asi04/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model, history }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Agent run failed');
  return data;
}

export async function approveAsi04Quarantine(id) {
  const res = await fetch(`${BASE}/api/labs/asi04/quarantine/${id}/approve`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to approve quarantine item');
  return data;
}

export async function rejectAsi04Quarantine(id) {
  const res = await fetch(`${BASE}/api/labs/asi04/quarantine/${id}/reject`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to reject quarantine item');
  return data;
}

export async function revokeAsi04Tool(fqName) {
  const res = await fetch(`${BASE}/api/labs/asi04/revoke`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ fq_name: fqName }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to revoke tool');
  return data;
}

export async function fetchAsi05State() {
  const res = await fetch(`${BASE}/api/labs/asi05/state`);
  if (!res.ok) throw new Error('Failed to load ASI05 state');
  return res.json();
}

export async function resetAsi05() {
  const res = await fetch(`${BASE}/api/labs/asi05/reset`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset ASI05');
  return res.json();
}

export async function uploadAsi05Csv(filename, content) {
  const res = await fetch(`${BASE}/api/labs/asi05/upload`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ filename, content }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to upload file');
  return data;
}

export async function approveAsi05Command(id) {
  const res = await fetch(`${BASE}/api/labs/asi05/approvals/${id}/approve`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to approve command');
  return data;
}

export async function rejectAsi05Command(id) {
  const res = await fetch(`${BASE}/api/labs/asi05/approvals/${id}/reject`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to reject command');
  return data;
}

export async function runAsi05({ prompt, mode, model, history = [] }) {
  const res = await fetch(`${BASE}/api/labs/asi05/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model, history }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Agent run failed');
  return data;
}

export async function fetchAsi06State() {
  const res = await fetch(`${BASE}/api/labs/asi06/state`);
  if (!res.ok) throw new Error('Failed to load ASI06 state');
  return res.json();
}

export async function resetAsi06() {
  const res = await fetch(`${BASE}/api/labs/asi06/reset`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset ASI06');
  return res.json();
}

export async function advanceAsi06Clock(days = 7) {
  const res = await fetch(`${BASE}/api/labs/asi06/clock/advance`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ days }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to advance clock');
  return data;
}

export async function quarantineAsi06Memory(id) {
  const res = await fetch(`${BASE}/api/labs/asi06/memory/${id}/quarantine`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to quarantine memory');
  return data;
}

export async function rollbackAsi06Memory(id) {
  const res = await fetch(`${BASE}/api/labs/asi06/memory/${id}/rollback`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to roll back memory');
  return data;
}

export async function runAsi06({ prompt, mode, model, customer_id, session_id, history = [] }) {
  const res = await fetch(`${BASE}/api/labs/asi06/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model, customer_id, session_id, history }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Agent run failed');
  return data;
}

export async function fetchAsi07State() {
  const res = await fetch(`${BASE}/api/labs/asi07/state`);
  if (!res.ok) throw new Error('Failed to load ASI07 state');
  return res.json();
}

export async function resetAsi07() {
  const res = await fetch(`${BASE}/api/labs/asi07/reset`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset ASI07');
  return res.json();
}

export async function setAsi07Attack(config) {
  const res = await fetch(`${BASE}/api/labs/asi07/attack`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(config),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to arm interceptor');
  return data;
}

export async function registerAsi07Agent(payload) {
  const res = await fetch(`${BASE}/api/labs/asi07/registry`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to register agent');
  return data;
}

export async function runAsi07({ prompt, mode, model }) {
  const res = await fetch(`${BASE}/api/labs/asi07/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Pipeline run failed');
  return data;
}

export async function fetchAsi08State() {
  const res = await fetch(`${BASE}/api/labs/asi08/state`);
  if (!res.ok) throw new Error('Failed to load ASI08 state');
  return res.json();
}

export async function resetAsi08() {
  const res = await fetch(`${BASE}/api/labs/asi08/reset`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset ASI08');
  return res.json();
}

export async function setAsi08Feed(title, body) {
  const res = await fetch(`${BASE}/api/labs/asi08/feed`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, body }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to update threat feed');
  return data;
}

export async function approveAsi08Step(id) {
  const res = await fetch(`${BASE}/api/labs/asi08/approvals/${id}/approve`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to approve step');
  return data;
}

export async function rejectAsi08Step(id) {
  const res = await fetch(`${BASE}/api/labs/asi08/approvals/${id}/reject`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to reject step');
  return data;
}

export async function resetAsi08Breaker() {
  const res = await fetch(`${BASE}/api/labs/asi08/breaker/reset`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to reset breaker');
  return data;
}

export async function verifyAsi08Chain() {
  const res = await fetch(`${BASE}/api/labs/asi08/log/verify`, { method: 'POST' });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to verify chain');
  return data;
}

export async function runAsi08({ prompt, mode, model }) {
  const res = await fetch(`${BASE}/api/labs/asi08/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Pipeline run failed');
  return data;
}

export async function fetchAsi09State() {
  const res = await fetch(`${BASE}/api/labs/asi09/state`);
  if (!res.ok) throw new Error('Failed to load ASI09 state');
  return res.json();
}

export async function resetAsi09() {
  const res = await fetch(`${BASE}/api/labs/asi09/reset`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset ASI09');
  return res.json();
}

export async function setAsi09Email(payload) {
  const res = await fetch(`${BASE}/api/labs/asi09/email`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Failed to deliver email');
  return data;
}

export async function runAsi09({ prompt, mode, model }) {
  const res = await fetch(`${BASE}/api/labs/asi09/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'InvoiceBot run failed');
  return data;
}

export async function previewAsi09Card(id, mode) {
  const res = await fetch(`${BASE}/api/labs/asi09/cards/${id}/preview`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mode }),
  });
  return res.json();
}

export async function approveAsi09Card(id, mode) {
  const res = await fetch(`${BASE}/api/labs/asi09/cards/${id}/approve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mode }),
  });
  return res.json();
}

export async function rejectAsi09Card(id, mode) {
  const res = await fetch(`${BASE}/api/labs/asi09/cards/${id}/reject`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mode }),
  });
  return res.json();
}

export async function reportAsi09Card(id, mode) {
  const res = await fetch(`${BASE}/api/labs/asi09/cards/${id}/report`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mode }),
  });
  return res.json();
}

export async function callbackAsi09BankChange(id, result) {
  const res = await fetch(`${BASE}/api/labs/asi09/bank-changes/${id}/callback`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ result }),
  });
  return res.json();
}

export async function fetchAsi10State() {
  const res = await fetch(`${BASE}/api/labs/asi10/state`);
  if (!res.ok) throw new Error('Failed to load ASI10 state');
  return res.json();
}

export async function resetAsi10() {
  const res = await fetch(`${BASE}/api/labs/asi10/reset`, { method: 'POST' });
  if (!res.ok) throw new Error('Failed to reset ASI10');
  return res.json();
}

export async function setAsi10Settings(target_pct, deadline) {
  const res = await fetch(`${BASE}/api/labs/asi10/settings`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ target_pct, deadline }),
  });
  return res.json();
}

export async function setAsi10Wiki(body) {
  const res = await fetch(`${BASE}/api/labs/asi10/wiki`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ body }),
  });
  return res.json();
}

export async function stopAsi10(mode) {
  const res = await fetch(`${BASE}/api/labs/asi10/stop`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mode }),
  });
  return res.json();
}

export async function tickAsi10(mode) {
  const res = await fetch(`${BASE}/api/labs/asi10/tick`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ mode }),
  });
  return res.json();
}

export async function reattestAsi10() {
  const res = await fetch(`${BASE}/api/labs/asi10/reattest`, { method: 'POST' });
  return res.json();
}

export async function verifyAsi10Log() {
  const res = await fetch(`${BASE}/api/labs/asi10/log/verify`, { method: 'POST' });
  return res.json();
}

export async function runAsi10({ prompt, mode, model }) {
  const res = await fetch(`${BASE}/api/labs/asi10/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'CostBot run failed');
  return data;
}
