document.addEventListener('DOMContentLoaded', () => {
  const messages = document.getElementById('chat-messages');
  const form = document.getElementById('chat-form');
  const input = document.getElementById('chat-input');
  const sendButton = document.getElementById('chat-send');
  const feedback = document.getElementById('chat-feedback');
  const resetButton = document.getElementById('reset-button');
  const resetPrompt = document.getElementById('reset-prompt');
  const resetConfirm = document.getElementById('reset-confirm');
  const resetCancel = document.getElementById('reset-cancel');
  const resetConfirmButton = document.getElementById('reset-confirm-button');
  const resetFeedback = document.getElementById('reset-feedback');

  function scrollToBottom() {
    messages.scrollTop = messages.scrollHeight;
  }

  function addMessage(text, kind) {
    const bubble = document.createElement('div');
    bubble.className = 'message ' + (kind || 'assistant');
    const paragraph = document.createElement('p');
    paragraph.textContent = text;
    bubble.appendChild(paragraph);
    messages.appendChild(bubble);
    scrollToBottom();
    return bubble;
  }

  function addThinking() {
    const bubble = document.createElement('div');
    bubble.className = 'message assistant thinking';
    const dots = document.createElement('span');
    dots.className = 'thinking-dots';
    dots.setAttribute('aria-hidden', 'true');
    for (let i = 0; i < 3; i += 1) dots.appendChild(document.createElement('span'));
    const label = document.createElement('span');
    label.textContent = 'Thinking...';
    bubble.append(dots, label);
    messages.appendChild(bubble);
    scrollToBottom();
    return bubble;
  }

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (sendButton.disabled) return;
    const question = input.value.trim();
    if (!question) {
      showFeedback(feedback, 'Please type a question.', 'error');
      input.focus();
      return;
    }
    hideFeedback(feedback);
    addMessage(question, 'user');
    input.value = '';
    sendButton.disabled = true;
    const thinking = addThinking();
    try {
      const response = await fetch('/api/owner/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: question }),
      });
      const data = await response.json().catch(() => ({}));
      thinking.remove();
      if (data.ok) {
        addMessage(data.answer || 'I could not find an answer for that.', 'assistant');
        if (data.notice) addMessage(data.notice, 'notice');
      } else {
        addMessage(data.answer || 'Assistant is offline', 'assistant offline');
      }
    } catch (error) {
      thinking.remove();
      addMessage('Assistant is offline', 'assistant offline');
    } finally {
      sendButton.disabled = false;
      input.focus();
      scrollToBottom();
    }
  });

  resetButton.addEventListener('click', () => {
    hideFeedback(resetFeedback);
    resetPrompt.hidden = true;
    resetConfirm.hidden = false;
  });

  resetCancel.addEventListener('click', () => {
    resetConfirm.hidden = true;
    resetPrompt.hidden = false;
  });

  resetConfirmButton.addEventListener('click', async () => {
    resetConfirmButton.disabled = true;
    resetCancel.disabled = true;
    resetConfirmButton.textContent = 'Clearing...';
    hideFeedback(resetFeedback);
    try {
      const response = await fetch('/api/owner/reset', { method: 'POST' });
      const data = await response.json().catch(() => ({}));
      if (!response.ok || !data.ok) {
        throw new Error(data.error || 'Could not clear purchases. Please try again.');
      }
      resetConfirm.hidden = true;
      resetPrompt.hidden = false;
      showFeedback(resetFeedback, data.message || 'Purchases cleared.', 'success');
    } catch (error) {
      showFeedback(resetFeedback, error.message || 'Could not clear purchases. Please try again.', 'error');
    } finally {
      resetConfirmButton.disabled = false;
      resetCancel.disabled = false;
      resetConfirmButton.textContent = 'Clear purchases';
    }
  });
});
