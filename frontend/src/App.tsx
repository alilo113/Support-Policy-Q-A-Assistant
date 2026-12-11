import { useState } from "react";
import ChatPanel from "./components/ChatPanel";
import Sidebar from "./components/Sidebar";
import Topbar from "./components/Topbar";
import type { AssistantStreamEvent, ChatMessage } from "./types";

function parseServerEvent(frame: string): AssistantStreamEvent | null {
  const data = frame
    .split("\n")
    .filter((line) => line.startsWith("data:"))
    .map((line) => line.slice(5).trimStart())
    .join("\n");
  if (!data) return null;

  try {
    return JSON.parse(data) as AssistantStreamEvent;
  } catch {
    throw new Error("The support service sent an invalid streaming response.");
  }
}

export default function App() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function askQuestion(question: string) {
    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: question,
    };
    const assistantId = crypto.randomUUID();
    setMessages((current) => [
      ...current,
      userMessage,
      { id: assistantId, role: "assistant", content: "", sources: [] },
    ]);
    setIsLoading(true);
    setError(null);

    try {
      const result = await fetch("/question/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt: question }),
      });
      if (!result.ok) {
        const payload = (await result.json().catch(() => ({}))) as { detail?: string };
        throw new Error(payload.detail ?? "The support service could not answer right now.");
      }
      if (!result.body) {
        throw new Error("The support service did not open a response stream.");
      }

      const reader = result.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      let answer = "";
      let completed = false;

      function handleEvent(frame: string) {
        const event = parseServerEvent(frame);
        if (!event) return;

        if (event.type === "token") {
          answer += event.text;
          setMessages((current) =>
            current.map((message) =>
              message.id === assistantId ? { ...message, content: answer } : message,
            ),
          );
        } else if (event.type === "done") {
          if (!Array.isArray(event.sources)) {
            throw new Error("The support service did not include source details.");
          }
          completed = true;
          answer = answer.trim();
          setMessages((current) =>
            current.map((message) =>
              message.id === assistantId
                ? { ...message, content: answer, sources: event.sources }
                : message,
            ),
          );
        } else {
          throw new Error(event.detail || "The support service could not complete the answer.");
        }
      }

      while (true) {
        const { done, value } = await reader.read();
        buffer = (buffer + decoder.decode(value, { stream: !done })).replace(/\r\n/g, "\n");
        let frameEnd = buffer.indexOf("\n\n");
        while (frameEnd !== -1) {
          handleEvent(buffer.slice(0, frameEnd));
          buffer = buffer.slice(frameEnd + 2);
          frameEnd = buffer.indexOf("\n\n");
        }
        if (done) {
          if (buffer.trim()) handleEvent(buffer);
          break;
        }
      }

      if (!completed) {
        throw new Error("The support service ended the stream before completing the answer.");
      }
      if (!answer) {
        throw new Error("The support service returned an empty answer. Please try again.");
      }
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Something went wrong while contacting the support service.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  function startNewChat() {
    setMessages([]);
    setError(null);
    setIsLoading(false);
  }

  return (
    <div className="app-shell">
      <Sidebar onNewChat={startNewChat} />
      <div className="workspace">
        <Topbar />
        <ChatPanel messages={messages} isLoading={isLoading} error={error} onSend={askQuestion} />
      </div>
    </div>
  );
}
