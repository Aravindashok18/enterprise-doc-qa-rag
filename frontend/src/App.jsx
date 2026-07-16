import { useState } from "react";

const API_BASE = "/api";

export default function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleSubmit(e) {
    e.preventDefault();
    const trimmed = question.trim();
    if (!trimmed || loading) return;

    setMessages((prev) => [...prev, { role: "user", text: trimmed }]);
    setQuestion("");
    setLoading(true);
    setError(null);

    try {
      const res = await fetch(`${API_BASE}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: trimmed }),
      });

      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || `Request failed (${res.status})`);
      }

      const data = await res.json();
      setMessages((prev) => [
        ...prev,
        { role: "assistant", text: data.answer, citations: data.citations },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <header>
        <h1>Enterprise Document Q&amp;A</h1>
        <p>Ask a question about the indexed policy documents.</p>
      </header>

      <main className="chat">
        {messages.map((m, i) => (
          <div key={i} className={`bubble ${m.role}`}>
            <p>{m.text}</p>
            {m.citations && m.citations.length > 0 && (
              <ul className="citations">
                {m.citations.map((c, j) => (
                  <li key={j}>
                    <strong>{c.source_file}</strong> (page {c.page}) &mdash;{" "}
                    <span>{c.excerpt.slice(0, 140)}...</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        ))}
        {loading && <div className="bubble assistant pending">Thinking...</div>}
        {error && <div className="bubble error">{error}</div>}
      </main>

      <form onSubmit={handleSubmit} className="composer">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="e.g. How many vacation days do I accrue per year?"
        />
        <button type="submit" disabled={loading}>
          Ask
        </button>
      </form>
    </div>
  );
}
