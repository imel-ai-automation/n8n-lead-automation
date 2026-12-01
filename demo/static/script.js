const form = document.querySelector('#lead-form');
const button = form.querySelector('button');
const statusMessage = document.querySelector('#status');

function showStatus(message, state) {
  statusMessage.textContent = message;
  statusMessage.dataset.state = state;
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  if (button.disabled) return;

  const lead = Object.fromEntries(new FormData(form));
  lead.budget = form.elements.budget.valueAsNumber;
  button.disabled = true;
  showStatus('Sending your request…', 'pending');

  try {
    const response = await fetch(form.action, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(lead),
    });
    const result = await response.json();
    if (response.status === 201 && result.success === true) {
      form.reset();
      showStatus(result.message, 'success');
    } else {
      showStatus(result.message || 'We could not process your request.', 'error');
    }
  } catch {
    showStatus('We could not send your request. Check your connection and try again.', 'error');
  } finally {
    button.disabled = false;
  }
});
