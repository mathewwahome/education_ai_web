async function askAI() {
  const input = document.getElementById("chatInput");
  const question = input.value.trim();

  if (!question) return;

  // Add user message to chat
  addChatMessage(question, "user");
  input.value = "";

  try {
    const response = await fetch("/api/query", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ question: question }),
    });

    const data = await response.json();

    if (response.ok) {
      addChatMessage(data.message, "ai");

      // Display structured data if available
      if (data.data && Array.isArray(data.data)) {
        displayStructuredData(data.data, data.type);
      }
    } else {
      addChatMessage("Sorry, I encountered an error. Please try again.", "ai");
    }
  } catch (error) {
    addChatMessage("Sorry, I encountered an error. Please try again.", "ai");
  }
}

function addChatMessage(message, sender) {
  const chatMessages = document.getElementById("chatMessages");
  const messageDiv = document.createElement("div");
  messageDiv.className = `chat-message ${sender}`;
  messageDiv.textContent = message;
  chatMessages.appendChild(messageDiv);
  chatMessages.scrollTop = chatMessages.scrollHeight; // Scroll to the bottom
}
function displayStructuredData(data, type) {
  const structuredDataDiv = document.getElementById("structuredData");
  structuredDataDiv.innerHTML = ""; // Clear previous data
  const title = document.createElement("h3");
  title.textContent = `Structured Data (${type})`;
  structuredDataDiv.appendChild(title);
  const list = document.createElement("ul");
  data.forEach((item) => {
    const listItem = document.createElement("li");
    listItem.textContent = JSON.stringify(item, null, 2); // Format as JSON
    list.appendChild(listItem);
  });
  structuredDataDiv.appendChild(list);
  structuredDataDiv.style.display = "block"; // Show the structured data section
}
