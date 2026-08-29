/**
 * lead_form.js — Client Lead Management Inquiry Form
 *
 * Features:
 *   - Async/await Fetch API submission to /leads/submit/
 *   - Real-time field validation with visual feedback
 *   - CSRF token extraction from cookies
 *   - Loading indicator on submit button
 *   - Duplicate-submission guard (button disabled during flight)
 *   - Per-field error display + global error banner
 *   - Animated success state with "Send Another" reset
 *   - Character counter for the message textarea
 */

'use strict';

(function () {

  /* ── DOM refs ─────────────────────────────────────────────────────────── */
  const form          = document.getElementById('lead-form');
  const submitBtn     = document.getElementById('submit-btn');
  const btnDefault    = document.getElementById('btn-default');
  const btnLoading    = document.getElementById('btn-loading');
  const formSuccess   = document.getElementById('form-success');
  const successMsg    = document.getElementById('success-message');
  const sendAnother   = document.getElementById('send-another-btn');
  const globalErr     = document.getElementById('form-global-error');
  const globalErrText = document.getElementById('global-error-text');
  const charCounter   = document.getElementById('char-counter');
  const messageField  = document.getElementById('f-message');
  const inquiryCard   = document.getElementById('inquiry-card');

  if (!form) return; // only run on the inquiry page

  /* ── State ────────────────────────────────────────────────────────────── */
  let isSubmitting = false;

  /* ── CSRF Helper ──────────────────────────────────────────────────────── */
  function getCsrfToken() {
    const name = 'csrftoken';
    const cookies = document.cookie.split(';');
    for (let cookie of cookies) {
      const [k, v] = cookie.trim().split('=');
      if (k === name) return decodeURIComponent(v);
    }
    // Fallback: read from a meta tag if set by Django's {% csrf_token %}
    const meta = document.querySelector('meta[name="csrf-token"]');
    return meta ? meta.getAttribute('content') : '';
  }

  /* ── Character Counter ────────────────────────────────────────────────── */
  if (messageField && charCounter) {
    messageField.addEventListener('input', () => {
      const len = messageField.value.length;
      charCounter.textContent = `${len} / 5000`;
      charCounter.style.color = len > 4800 ? '#f87171' : len > 4000 ? '#fbbf24' : '';
    });
  }

  /* ── Validation Helpers ───────────────────────────────────────────────── */
  function showError(fieldId, message) {
    const errEl = document.getElementById(`err-${fieldId}`);
    const input = document.getElementById(`f-${fieldId}`) ||
                  document.querySelector(`[name="${fieldId}"]`);
    if (errEl) {
      errEl.textContent = message;
      errEl.classList.remove('hidden');
    }
    if (input) {
      input.classList.add('is-invalid');
      input.classList.remove('is-valid');
    }
  }

  function clearError(fieldId) {
    const errEl = document.getElementById(`err-${fieldId}`);
    const input = document.getElementById(`f-${fieldId}`) ||
                  document.querySelector(`[name="${fieldId}"]`);
    if (errEl) {
      errEl.textContent = '';
      errEl.classList.add('hidden');
    }
    if (input) {
      input.classList.remove('is-invalid');
    }
  }

  function markValid(fieldId) {
    const input = document.getElementById(`f-${fieldId}`);
    if (input) {
      input.classList.add('is-valid');
      input.classList.remove('is-invalid');
    }
  }

  function clearAllErrors() {
    ['name', 'email', 'phone', 'service_type', 'message'].forEach(clearError);
    hideGlobalError();
  }

  /* ── Server Error Display ─────────────────────────────────────────────── */
  function displayServerErrors(errors) {
    // Django returns { fieldName: [ "error msg", ... ] }
    // Map Django field names → our IDs
    const fieldMap = {
      name: 'name',
      email: 'email',
      phone: 'phone',
      service_type: 'service_type',
      message: 'message',
    };

    let hasFieldErrors = false;
    for (const [djangoField, messages] of Object.entries(errors)) {
      const id = fieldMap[djangoField];
      if (id && messages.length) {
        // Strip HTML tags Django might include in error strings
        const clean = messages[0].replace(/<[^>]+>/g, '').trim();
        showError(id, clean);
        hasFieldErrors = true;
      }
    }
    if (!hasFieldErrors) {
      showGlobalError('Validation failed. Please check the fields and try again.');
    }
  }

  function showGlobalError(msg) {
    if (globalErr && globalErrText) {
      globalErrText.textContent = msg;
      globalErr.classList.remove('hidden');
      globalErr.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }
  }

  function hideGlobalError() {
    if (globalErr) globalErr.classList.add('hidden');
  }

  /* ── Client-side Validation ───────────────────────────────────────────── */
  function validateForm(payload) {
    let valid = true;
    clearAllErrors();

    // Name
    if (!payload.name || payload.name.trim().length < 2) {
      showError('name', 'Please enter your full name (at least 2 characters).');
      valid = false;
    } else {
      markValid('name');
    }

    // Email
    const emailRx = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!payload.email || !emailRx.test(payload.email.trim())) {
      showError('email', 'Please enter a valid email address.');
      valid = false;
    } else {
      markValid('email');
    }

    // Service type
    if (!payload.service_type) {
      showError('service_type', 'Please select the service you need.');
      valid = false;
    } else {
      markValid('service_type');
    }

    // Message
    const msgLen = (payload.message || '').trim().length;
    if (msgLen < 10) {
      showError('message', 'Please describe your project (at least 10 characters).');
      valid = false;
    } else if (msgLen > 5000) {
      showError('message', 'Message must not exceed 5000 characters.');
      valid = false;
    } else {
      markValid('message');
    }

    return valid;
  }

  /* ── Live inline validation on blur ──────────────────────────────────── */
  function attachLiveValidation() {
    const fields = [
      { id: 'f-name',    key: 'name' },
      { id: 'f-email',   key: 'email' },
      { id: 'f-service', key: 'service_type' },
      { id: 'f-message', key: 'message' },
    ];
    fields.forEach(({ id, key }) => {
      const el = document.getElementById(id);
      if (!el) return;
      el.addEventListener('blur', () => {
        const val = el.value.trim();
        clearError(key);
        if (key === 'name' && val.length < 2 && val.length > 0)
          showError(key, 'Name must be at least 2 characters.');
        else if (key === 'email' && val && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val))
          showError(key, 'Enter a valid email address.');
        else if (key === 'service_type' && !val)
          showError(key, 'Please select a service.');
        else if (key === 'message' && val.length > 0 && val.length < 10)
          showError(key, 'Describe your project in at least 10 characters.');
        else if (val)
          markValid(key);
      });
      // Clear error on input after a failed submission
      el.addEventListener('input', () => {
        if (el.classList.contains('is-invalid')) clearError(key);
      });
    });
  }

  /* ── Loading State Helpers ────────────────────────────────────────────── */
  function setLoading(on) {
    isSubmitting = on;
    submitBtn.disabled = on;
    btnDefault.classList.toggle('hidden', on);
    btnLoading.classList.toggle('hidden', !on);
  }

  /* ── Success State ────────────────────────────────────────────────────── */
  function showSuccess(message) {
    form.classList.add('hidden');
    if (globalErr) globalErr.classList.add('hidden');
    if (successMsg) successMsg.textContent = message;
    formSuccess.classList.remove('hidden');
    // Smooth scroll to top of card
    if (inquiryCard) {
      setTimeout(() => {
        inquiryCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 100);
    }
  }

  /* ── Reset Form ───────────────────────────────────────────────────────── */
  function resetForm() {
    form.reset();
    clearAllErrors();
    // Reset budget pills (re-select "Flexible")
    const flexPill = document.querySelector('input[name="budget_range"][value="undisclosed"]');
    if (flexPill) flexPill.checked = true;
    // Reset counter
    if (charCounter) charCounter.textContent = '0 / 5000';
    // Remove all validation state classes
    form.querySelectorAll('.clm-input').forEach(el => {
      el.classList.remove('is-valid', 'is-invalid');
    });
    // Hide success, show form
    formSuccess.classList.add('hidden');
    form.classList.remove('hidden');
    setLoading(false);
  }

  /* ── Build Payload from Form ──────────────────────────────────────────── */
  function buildPayload() {
    const budget = form.querySelector('input[name="budget_range"]:checked');
    return {
      name:         (document.getElementById('f-name')?.value    || '').trim(),
      email:        (document.getElementById('f-email')?.value   || '').trim(),
      phone:        (document.getElementById('f-phone')?.value   || '').trim(),
      company:      (document.getElementById('f-company')?.value || '').trim(),
      deadline:     (document.getElementById('f-deadline')?.value || '').trim(),
      service_type: (document.getElementById('f-service')?.value || '').trim(),
      budget_range: budget?.value || 'undisclosed',
      message:      (document.getElementById('f-message')?.value || '').trim(),
    };
  }

  /* ── Main Submit Handler ──────────────────────────────────────────────── */
  async function handleSubmit(e) {
    e.preventDefault();

    // Prevent duplicate submissions
    if (isSubmitting) return;

    const payload = buildPayload();

    // Client-side validation first
    if (!validateForm(payload)) {
      // Scroll to the first invalid field
      const firstInvalid = form.querySelector('.is-invalid');
      if (firstInvalid) firstInvalid.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }

    setLoading(true);
    hideGlobalError();

    const csrfToken = getCsrfToken();

    try {
      const response = await fetch('/leads/submit/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': csrfToken,
          'X-Requested-With': 'XMLHttpRequest',
        },
        credentials: 'same-origin',
        body: JSON.stringify(payload),
      });

      let data;
      try {
        data = await response.json();
      } catch {
        throw new Error('Server returned an unexpected response. Please try again.');
      }

      if (response.ok && data.status === 'success') {
        showSuccess(data.message || 'Thank you! I\'ll get back to you within 24 hours.');

      } else if (response.status === 422 && data.errors) {
        // Server-side validation errors
        displayServerErrors(data.errors);
        setLoading(false);
        const firstInvalid = form.querySelector('.is-invalid');
        if (firstInvalid) firstInvalid.scrollIntoView({ behavior: 'smooth', block: 'center' });

      } else if (response.status === 403) {
        showGlobalError(
          'CSRF validation failed. Please refresh the page and try again.'
        );
        setLoading(false);

      } else if (response.status === 429) {
        showGlobalError('Too many requests. Please wait a moment and try again.');
        setLoading(false);

      } else {
        const msg = data.message || `Unexpected error (HTTP ${response.status}).`;
        showGlobalError(msg);
        setLoading(false);
      }

    } catch (networkError) {
      const msg = navigator.onLine
        ? (networkError.message || 'Server error. Please try again later.')
        : 'You appear to be offline. Please check your connection and try again.';
      showGlobalError(msg);
      setLoading(false);
    }
  }

  /* ── "Send Another" Reset Button ─────────────────────────────────────── */
  if (sendAnother) {
    sendAnother.addEventListener('click', resetForm);
  }

  /* ── Budget Pill Keyboard Accessibility ───────────────────────────────── */
  document.querySelectorAll('.budget-pill').forEach(pill => {
    const inner = pill.querySelector('.budget-pill-inner');
    if (!inner) return;
    // Make pill-inner focusable via keyboard
    pill.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        pill.querySelector('input').checked = true;
      }
    });
  });

  /* ── Attach everything ────────────────────────────────────────────────── */
  attachLiveValidation();
  form.addEventListener('submit', handleSubmit);

})();
