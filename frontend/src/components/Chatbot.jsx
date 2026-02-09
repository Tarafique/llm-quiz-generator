import { useState } from "react";

export default function Chatbot() {
  const [message, setMessage] = useState("");
  const [chatHistory, setChatHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    if (!message.trim()) return;

    const userMessage = { role: "user", text: message };
    setChatHistory((prev) => [...prev, userMessage]);
    setMessage("");
    setLoading(true);

    try {
      const res = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message }),
      });

      const data = await res.json();
      const botMessage = { role: "bot", text: data.reply };
      setChatHistory((prev) => [...prev, botMessage]);
    } catch (err) {
      setChatHistory((prev) => [
        ...prev,
        { role: "bot", text: "❌ Error: Could not connect to chatbot." },
      ]);
    }

    setLoading(false);
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") handleSubmit();
  };

  return (
    <div className="p-4 border-t bg-white shadow-inner mt-6">
      <h2 className="text-lg font-bold mb-2">💬 Chatbot Assistant</h2>

      <div className="h-48 overflow-y-auto bg-gray-100 p-3 rounded mb-3 text-sm">
        {chatHistory.map((msg, i) => (
          <div
            key={i}
            className={`mb-2 ${msg.role === "user" ? "text-blue-700 font-medium" : "text-gray-800"}`}
          >
            <strong>{msg.role === "user" ? "You" : "Bot"}:</strong> {msg.text}
          </div>
        ))}
        {loading && <div className="text-gray-500 italic">Bot is typing...</div>}
      </div>

      <input
        className="border rounded w-full p-2 text-sm"
        type="text"
        placeholder="Ask: 'Explain question 2' or 'Show question 1'"
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        onKeyDown={handleKeyDown}
      />

      <button
        onClick={handleSubmit}
        disabled={loading}
        className="mt-2 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
      >
        Send
      </button>
    </div>
  );
}
