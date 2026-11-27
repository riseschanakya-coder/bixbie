const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const conversation = document.getElementById("conversation");
const micButton = document.getElementById("micButton");
const sendButton = form.querySelector(".send-button");
const suggestions = document.getElementById("suggestions");
const modeLabel = document.getElementById("modeLabel");
const welcomeMessage = document.getElementById("welcomeMessage");

function appendMessage(text, type) {
  const message = document.createElement("article");
  message.className = `message ${type}-message`;

  if (type === "assistant") {
    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = "J";
    message.appendChild(avatar);
  }

  const paragraph = document.createElement("p");
  paragraph.textContent = text;
  message.appendChild(paragraph);
  conversation.appendChild(message);
  conversation.scrollTop = conversation.scrollHeight;
  return message;
}

async function sendMessage(message) {
  if (!message.trim()) return;

  suggestions.hidden = true;
  appendMessage(message, "user");
  input.value = "";
  sendButton.disabled = true;
  const loading = appendMessage("Thinking...", "assistant");

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message })
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || "The request could not be completed.");
    }
    loading.querySelector("p").textContent = data.reply || "I could not process that request.";
  } catch (error) {
    loading.querySelector("p").textContent =
      error.message || "The connection to JARVIS was interrupted.";
  } finally {
    sendButton.disabled = false;
    input.focus();
  }
}

suggestions.addEventListener("click", (event) => {
  const button = event.target.closest(".suggestion");
  if (button) sendMessage(button.textContent);
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  sendMessage(input.value);
});

fetch("/api/health")
  .then((response) => response.json())
  .then((data) => {
    const labels = {
      gemini: {
        label: "GEMINI AI",
        greeting: "Gemini AI is ready. Ask JARVIS anything or try a prompt below."
      },
      openai: {
        label: "OPENAI AI",
        greeting: "AI chat is ready. Ask JARVIS anything or try a prompt below."
      },
      demo: {
        label: "DEMO MODE",
        greeting: "Hello, I'm JARVIS. Demo mode is active; add an API key for AI-powered conversations."
      }
    };
    const mode = labels[data.mode];
    modeLabel.textContent = mode ? mode.label : "OFFLINE";
    welcomeMessage.textContent = mode
      ? mode.greeting
      : "JARVIS could not determine the current mode. You can still try a prompt.";
  })
  .catch(() => {
    modeLabel.textContent = "OFFLINE";
    welcomeMessage.textContent = "JARVIS is offline. Check that the Flask server is running, then refresh.";
  });

const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
  const recognition = new SpeechRecognition();
  recognition.continuous = false;
  recognition.interimResults = false;
  recognition.lang = "en-US";

  micButton.addEventListener("click", () => {
    if (micButton.classList.contains("listening")) return;
    micButton.classList.add("listening");
    recognition.start();
  });

  recognition.addEventListener("result", (event) => {
    const transcript = event.results[0][0].transcript;
    input.value = transcript;
    sendMessage(transcript);
  });

  recognition.addEventListener("end", () => {
    micButton.classList.remove("listening");
  });

  recognition.addEventListener("error", () => {
    micButton.classList.remove("listening");
  });
} else {
  micButton.title = "Voice recognition is not supported by this browser";
  micButton.addEventListener("click", () => {
    appendMessage("Voice recognition is not supported in this browser.", "assistant");
  });
}
