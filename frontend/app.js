/**
 * ScamShield India frontend chat logic.
 * Uses fetch() to call the FastAPI backend. No frameworks.
 */
(() => {
  const chatEl = document.getElementById('chat');
  const formEl = document.getElementById('chat-form');
  const inputEl = document.getElementById('message-input');
  const sendBtn = document.getElementById('send-btn');
  const newChatBtn = document.getElementById('new-chat-btn');
  const statusEl = document.getElementById('status');

  const SESSION_KEY = 'scamshield_session_id';
  let sessionId = localStorage.getItem(SESSION_KEY) || null;
  let isSending = false;

  const WELCOME_TEXT =
    "Hi, I'm ScamShield. I can help you check suspicious UPI/payment messages, links, calls, or fake UPI/banking offers, and guide you on what to do next.\n\n" +
    "Paste the message (remove names/secrets). I can't verify live links or accounts, and I will never ask for your UPI PIN, OTP, password, or bank details.";

  const QUICK_PROMPTS = [
    "Check a suspicious SMS",
    "QR code to receive money?",
    "Lost money — what to do?",
    "Fake cashback offer"
  ];


  function setStatus(message, isError = false) {
    statusEl.textContent = message || '';
    statusEl.className = 'status' + (isError ? ' error' : '');
  }

  function scrollToBottom() {
    chatEl.scrollTop = chatEl.scrollHeight;
  }

  function createMessageElement(role, text) {
    const wrapper = document.createElement('div');
    wrapper.className = `message ${role}`;

    const bubble = document.createElement('div');
    bubble.className = 'bubble';
    bubble.textContent = text;

    wrapper.appendChild(bubble);
    return wrapper;
  }

  function addMessage(role, text) {
    const el = createMessageElement(role, text);
    chatEl.appendChild(el);
    scrollToBottom();
    return el;
  }

  function addWelcomeMessage() {
    const el = addWelcomeMessage();
    el.classList.add('welcome-message');

    const chips = document.createElement('div');
    chips.className = 'quick-prompts';
    chips.setAttribute('aria-label', 'Suggested questions');

    QUICK_PROMPTS.forEach((prompt) => {
      const chip = document.createElement('button');
      chip.type = 'button';
      chip.className = 'quick-chip';
      chip.textContent = prompt;
      chip.dataset.prompt = prompt;
      chips.appendChild(chip);
    });

    el.appendChild(chips);
    scrollToBottom();
  }

  function showTypingIndicator() {
    const wrapper = document.createElement('div');
    wrapper.className = 'message bot';
    wrapper.id = 'typing-indicator';

    const bubble = document.createElement('div');
    bubble.className = 'bubble typing';
    bubble.setAttribute('aria-label', 'ScamShield is typing');
    bubble.innerHTML = '<span class="dot"></span><span class="dot"></span><span class="dot"></span>';

    wrapper.appendChild(bubble);
    chatEl.appendChild(wrapper);
    scrollToBottom();
  }

  function hideTypingIndicator() {
    const el = document.getElementById('typing-indicator');
    if (el) el.remove();
  }

  function setSendingState(sending) {
    isSending = sending;
    sendBtn.disabled = sending;
    inputEl.disabled = sending;
    newChatBtn.disabled = sending;
    sendBtn.textContent = sending ? 'Sending...' : 'Send';
  }

  function newSession() {
    sessionId = null;
    localStorage.removeItem(SESSION_KEY);
    chatEl.innerHTML = '';
    setStatus('');
    addWelcomeMessage();
    inputEl.focus();
  }

  async function loadHistory() {
    if (!sessionId) {
      addWelcomeMessage();
      return;
    }
    try {
      const res = await fetch(`/api/history/${encodeURIComponent(sessionId)}`);
      if (!res.ok) {
        addWelcomeMessage();
        return;
      }
      const data = await res.json();
      const messages = Array.isArray(data.messages) ? data.messages : [];
      if (messages.length === 0) {
        addWelcomeMessage();
        return;
      }
      for (const msg of messages) {
        if (msg.role === 'user' || msg.role === 'bot') {
          addMessage(msg.role, msg.content || '');
        }
      }
    } catch (_err) {
      // If history can't be loaded, still let the user chat.
      addWelcomeMessage();
    }
  }

  async function sendMessage(message) {
    setSendingState(true);
    setStatus('');
    showTypingIndicator();

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          message: message
        })
      });

      const data = await res.json().catch(() => ({}));
      hideTypingIndicator();

      if (!res.ok) {
        const detail = data && data.detail ? data.detail : 'Something went wrong. Please try again.';
        addMessage('bot', `Error: ${detail}`);
        setStatus(detail, true);
        return;
      }

      if (data.session_id) {
        sessionId = data.session_id;
        localStorage.setItem(SESSION_KEY, sessionId);
      }

      addMessage('bot', data.reply || 'No response received.');
    } catch (_err) {
      hideTypingIndicator();
      const msg = 'Network error. Please check your connection and try again.';
      addMessage('bot', `Error: ${msg}`);
      setStatus(msg, true);
    } finally {
      setSendingState(false);
      inputEl.focus();
    }
  }

  formEl.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (isSending) return;
    const message = inputEl.value.trim();
    if (!message) {
      setStatus('Please type a message.', true);
      inputEl.focus();
      return;
    }
    addMessage('user', message);
    inputEl.value = '';
    await sendMessage(message);
  });

  // Enter to send, Shift+Enter for newline.
  inputEl.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      formEl.requestSubmit();
    }
  });

  newChatBtn.addEventListener('click', () => {
    if (isSending) return;
    newSession();
  });

  chatEl.addEventListener('click', (e) => {
    const chip = e.target.closest('.quick-chip');
    if (!chip || isSending) return;
    inputEl.value = chip.dataset.prompt || chip.textContent.trim();
    setStatus('');
    formEl.requestSubmit();
  });

  // Initial load.
  loadHistory();
})();
