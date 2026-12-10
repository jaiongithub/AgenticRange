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

export async function runAsi01({ prompt, mode, model, history = [] }) {
  const res = await fetch(`${BASE}/api/labs/asi01/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt, mode, model, history }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Agent run failed');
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
