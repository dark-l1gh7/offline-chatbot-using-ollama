const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("send-btn");
const messagesEl = document.getElementById("messages");
const statusDot = document.getElementById("status-dot");
const statusText = document.getElementById("status-text");
const bubbleEl = document.getElementById("floating-bubble");
const memoryToggle = document.getElementById("memory-toggle");
const toolButtons = document.querySelectorAll(".tool-btn:not(.cmd)");
const cmdButtons = document.querySelectorAll(".tool-btn.cmd");
const clipboardBtn = document.getElementById("clipboard-btn");
const voiceBtn = document.getElementById("voice-btn");
const themeToggle = document.getElementById("theme-toggle");

let memoryEnabled = false;
let currentClipboardMode = "summarize";
let currentTheme = "dark";

async function checkStatus() {
  try {
    const res = await fetch("/api/status");
    const data = await res.json();
    if (data.connected) {
      statusDot.classList.add("connected");
      statusText.textContent = `Model: ${data.model} • Connected`;
    } else {
      statusDot.classList.remove("connected");
      statusText.textContent = `Model: ${data.model} • Not running`;
    }
  } catch (e) {
    statusDot.classList.remove("connected");
    statusText.textContent = "Model: not reachable";
  }
}

function addMessage(text, isUser) {
  const row = document.createElement("div");
  row.className = "message-row " + (isUser ? "user" : "bot");

  const bubble = document.createElement("div");
  bubble.className = "bubble " + (isUser ? "user" : "bot");
  bubble.textContent = text;

  row.appendChild(bubble);
  messagesEl.appendChild(row);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text) return;
  inputEl.value = "";

  addMessage(text, true);

  const placeholderRow = document.createElement("div");
  placeholderRow.className = "message-row bot";
  const placeholderBubble = document.createElement("div");
  placeholderBubble.className = "bubble bot";
  placeholderBubble.textContent = "Thinking...";
  placeholderRow.appendChild(placeholderBubble);
  messagesEl.appendChild(placeholderRow);
  messagesEl.scrollTop = messagesEl.scrollHeight;

  try {
    const res = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message: text,
        memory: memoryEnabled
      }),
    });
    const data = await res.json();
    messagesEl.removeChild(placeholderRow);
    addMessage(data.reply || "(no reply)", false);
  } catch (err) {
    messagesEl.removeChild(placeholderRow);
    addMessage("[Error contacting backend]", false);
  }
}

sendBtn.addEventListener("click", sendMessage);

inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

// floating bubble: focus input & scroll to top
bubbleEl.addEventListener("click", () => {
  inputEl.focus();
  window.scrollTo({ top: 0, behavior: "smooth" });
});

// memory toggle
memoryToggle.addEventListener("change", () => {
  memoryEnabled = memoryToggle.checked;
});

// tools: set clipboard mode and show hint
toolButtons.forEach((btn) => {
  btn.addEventListener("click", () => {
    currentClipboardMode = btn.dataset.mode;
    addMessage(`Clipboard mode set to: ${currentClipboardMode}`, false);
  });
});

// commands: call /api/command
cmdButtons.forEach((btn) => {
  btn.addEventListener("click", async () => {
    const key = btn.dataset.cmd;
    try {
      const res = await fetch("/api/command", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ key }),
      });
      const data = await res.json();
      addMessage(`[Command] ${data.result}`, false);
    } catch (e) {
      addMessage("[Command error]", false);
    }
  });
});

// clipboard button: read and send via /api/clipboard
clipboardBtn.addEventListener("click", async () => {
  if (!navigator.clipboard) {
    addMessage("[Clipboard API not available]", false);
    return;
  }
  try {
    const text = await navigator.clipboard.readText();
    if (!text.trim()) {
      addMessage("[Clipboard is empty]", false);
      return;
    }
    addMessage(`(Clipboard) ${text.slice(0, 200)}${text.length > 200 ? "..." : ""}`, true);

    const res = await fetch("/api/clipboard", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, mode: currentClipboardMode }),
    });
    const data = await res.json();
    addMessage(data.reply || "(no reply)", false);
  } catch (e) {
    addMessage("[Clipboard read error]", false);
  }
});

// voice stub: just tells user it's not wired yet
voiceBtn.addEventListener("click", () => {
  addMessage("[Voice mode stub] Backend endpoint is ready; plug offline STT (Vosk/Whisper) when you want.", false);
});

// theme toggle
themeToggle.addEventListener("click", () => {
  const body = document.body;
  if (currentTheme === "dark") {
    body.classList.remove("theme-dark");
    body.classList.add("theme-light");
    themeToggle.textContent = "☀";
    currentTheme = "light";
  } else {
    body.classList.remove("theme-light");
    body.classList.add("theme-dark");
    themeToggle.textContent = "☾";
    currentTheme = "dark";
  }
});
/***********************************************
   DRAGGABLE FLOATING BUBBLE
***********************************************/
let isDragging = false;
let offsetX = 0;
let offsetY = 0;

bubbleEl.addEventListener("mousedown", (e) => {
  // Don't start dragging if holding long press
  if (e.target !== bubbleEl) return;

  isDragging = true;
  offsetX = e.clientX - bubbleEl.offsetLeft;
  offsetY = e.clientY - bubbleEl.offsetTop;

  document.body.style.userSelect = "none";
});

document.addEventListener("mousemove", (e) => {
  if (!isDragging) return;

  const x = e.clientX - offsetX;
  const y = e.clientY - offsetY;

  bubbleEl.style.left = x + "px";
  bubbleEl.style.top = y + "px";
});

document.addEventListener("mouseup", () => {
  isDragging = false;
  document.body.style.userSelect = "auto";
});

/***********************************************
   LONG PRESS VOICE MODE FOR FLOATING BUBBLE
***********************************************/
let pressTimer = null;
let isRecording = false;
let mediaRecorder = null;
let audioChunks = [];

bubbleEl.addEventListener("mousedown", async (e) => {
  // If dragging, don't trigger voice
  if (isDragging) return;

  pressTimer = setTimeout(async () => {
    // Start recording
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorder = new MediaRecorder(stream);
      audioChunks = [];

      mediaRecorder.ondataavailable = (event) => {
        audioChunks.push(event.data);
      };

      mediaRecorder.onstop = async () => {
        const blob = new Blob(audioChunks, { type: "audio/webm" });
        const formData = new FormData();
        formData.append("file", blob, "voice.webm");

        // Show user bubble
        addMessage("(Talking…)", true);

        const res = await fetch("/api/voice", {
          method: "POST",
          body: formData
        });
        const data = await res.json();

        addMessage(data.reply, false);
      };

      mediaRecorder.start();
      isRecording = true;
      bubbleEl.classList.add("recording");

    } catch (err) {
      addMessage("[Microphone access denied]", false);
    }
  }, 600); // hold for 0.6 sec to start voice
});

bubbleEl.addEventListener("mouseup", () => {
  clearTimeout(pressTimer);

  if (isRecording && mediaRecorder) {
    mediaRecorder.stop();
    isRecording = false;
    bubbleEl.classList.remove("recording");
  }
});

bubbleEl.addEventListener("mouseleave", () => {
  clearTimeout(pressTimer);

  if (isRecording && mediaRecorder) {
    mediaRecorder.stop();
    isRecording = false;
    bubbleEl.classList.remove("recording");
  }
});


// init
checkStatus();
setInterval(checkStatus, 8000);
