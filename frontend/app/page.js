"use client";

import styles from "./page.module.css";
import { Search } from "lucide-react";
import ReactMarkdown from "react-markdown";
import { useState } from "react";

export default function Home() {
  const [query, setQuery] = useState("");
  const [messages, setMessages] = useState([]);
  const [threadId, setThreadId] = useState(null);
  const [error, setError] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  async function sendMessage(question = query) {
    const cleanQuestion = question.trim();

    if (!cleanQuestion || isLoading) {
      return;
    }

    setQuery("");
    setError("");
    setIsLoading(true);

    setMessages((prev) => [
      ...prev,
      {
        role: "user",
        content: cleanQuestion,
      },
    ]);

    try {
      const response = await fetch("http://localhost:8000/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: cleanQuestion,
          thread_id: threadId,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || data.error || "Erreur backend");
      }

      setThreadId(data.thread_id);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
        },
      ]);
    } catch (err) {
      setError("Le backend n'est pas disponible pour le moment.");
    } finally {
      setIsLoading(false);
    }
  }

  function handleSubmit(event) {
    event.preventDefault();
    sendMessage();
  }

  return (
    <section className={styles.formations} id="assistant">
      <h5>FIND YOUR PASSWORD</h5>

      <div className={styles.formationTextSlot}>
        {messages.length > 0 ? (
          <div className={styles.formationMarkdown}>
            {messages.map((message, index) => (
              <div key={index} className={styles.bulle}>
                <strong>
                  {message.role === "user" ? "Vous" : "Agent"} :
                </strong>

                <ReactMarkdown>{message.content}</ReactMarkdown>
              </div>
            ))}

            {isLoading && (
              <p className={styles.formationMainAnswer}>Un instant...</p>
            )}

            {error && <p className={styles.formationMainAnswer}>{error}</p>}
          </div>
        ) : (
          <p
            className={
              isLoading || error ? styles.formationMainAnswer : undefined
            }
          >
            {isLoading && "Un instant..."}
            {error && error}
            {!isLoading && !error && "Écris un message pour commencer."}
          </p>
        )}
      </div>

      <div className={styles.formationActions}>
        <form className={styles.inputContainer} onSubmit={handleSubmit}>
          <input
            type="text"
            value={query}
            placeholder="Écris ton message..."
            onChange={(event) => setQuery(event.target.value)}
            disabled={isLoading}
          />

          <button type="submit" aria-label="Envoyer" disabled={isLoading}>
            <Search size={20} color="white" />
          </button>
        </form>
      </div>
    </section>
  );
}