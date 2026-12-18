document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('gate-form');
  const input = document.getElementById('username');
  const button = document.getElementById('gate-continue');
  const feedback = document.getElementById('gate-feedback');

  if (getUser()) {
    window.location.replace('/');
    return;
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const name = input.value.trim().slice(0, 40);
    if (!name) {
      showFeedback(feedback, 'Please enter your name.', 'error');
      input.focus();
      return;
    }
    hideFeedback(feedback);
    button.disabled = true;
    button.textContent = 'Saving...';
    setUser(name);
    window.location.href = '/';
  });
});
