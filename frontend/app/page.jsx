"use client";

import { useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function Home() {
  const [question, setQuestion] = useState("");
  const [email, setEmail] = useState("");
  const [messages, setMessages] = useState([
    { role: "assistant", text: "Hi! I'm SupportPilot. How can I help you today?" },
  ]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function sendMessage(event) {
    event.preventDefault();
    const cleanQuestion = question.trim();
    if (!cleanQuestion || loading) return;

    setMessages((items) => [...items, { role: "user", text: cleanQuestion }]);
    setQuestion("");
    setError("");
    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question: cleanQuestion,
          customer_email: email.trim() || null,
        }),
      });
      if (!response.ok) throw new Error("The support service is unavailable. Please try again.");
      const data = await response.json();
      setMessages((items) => [
        ...items,
        { role: "assistant", text: data.answer },
      ]);
    } catch (err) {
      setError(err.message || "Could not connect to SupportPilot.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <header className="topbar">
        <a className="brand" href="/">SupportPilot<span>AI</span></a>
        <span className="status"><i /> Demo assistant</span>
      </header>

      <section className="hero">
        <p className="eyebrow">CUSTOMER SUPPORT, SIMPLIFIED</p>
        <h1>Answers that keep<br /><em>business moving.</em></h1>
        <p className="intro">A helpful support assistant for common questions, with a human handoff when a verified answer is not available.</p>
      </section>

      <section className="chatCard" aria-label="Support chat">
        <div className="chatHeader">
          <div className="avatar">SP</div>
          <div><strong>SupportPilot Assistant</strong><small>Typically replies instantly</small></div>
          <span className="online">● Online</span>
        </div>

        <div className="messages" aria-live="polite">
          {messages.map((message, index) => (
            <div className={`message ${message.role}`} key={index}>
              {message.text}
            </div>
          ))}
          {loading && <div className="message assistant">Checking the knowledge base…</div>}
        </div>

        <form className="composer" onSubmit={sendMessage}>
          <label htmlFor="email">Email (optional)</label>
          <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" />
          <label htmlFor="question">Your question</label>
          <div className="sendRow">
            <input id="question" value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Ask about shipping, returns, or support…" maxLength={2000} />
            <button disabled={loading || !question.trim()} type="submit">{loading ? "…" : "Send"}</button>
          </div>
          {error && <p className="error">{error}</p>}
          <p className="fineprint">Demo only. Do not submit passwords, payment details, or sensitive personal information.</p>
        </form>
      </section>
      <footer>© {new Date().getFullYear()} SupportPilot AI · Built for better customer experiences</footer>
    </main>
  );
}
