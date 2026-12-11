import { useEffect, useRef } from "react";
import type { ChatMessage as ChatMessageType } from "../types";
import ChatMessage from "./ChatMessage";
import Composer from "./Composer";
import WelcomePanel from "./WelcomePanel";

type ChatPanelProps = {
  messages: ChatMessageType[];
  isLoading: boolean;
  error: string | null;
  onSend: (question: string) => void;
};

export default function ChatPanel({ messages, isLoading, error, onSend }: ChatPanelProps) {
  const endOfMessages = useRef<HTMLDivElement>(null);
  const lastMessage = messages[messages.length - 1];
  const isWaitingForFirstToken = isLoading && lastMessage?.role === "assistant" && !lastMessage.content;

  useEffect(() => {
    endOfMessages.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, isLoading]);

  return (
    <main className="chat-main" id="assistant">
      <div className="chat-scroll-area">
        {messages.length === 0 ? (
          <WelcomePanel onSelectQuestion={onSend} />
        ) : (
          <section className="conversation" aria-label="Conversation">
            <div className="conversation-date">TODAY</div>
            {messages
              .filter((message) => message.role !== "assistant" || Boolean(message.content))
              .map((message) => <ChatMessage key={message.id} message={message} />)}
            {isWaitingForFirstToken && (
              <div className="message-row assistant-row" role="status" aria-label="Finch is responding">
                <div className="message-avatar" aria-hidden="true">f.</div>
                <div className="message-content">
                  <div className="message-author">Finch</div>
                  <div className="typing-indicator"><i /><i /><i /></div>
                </div>
              </div>
            )}
            {error && <div className="error-banner" role="alert">{error}</div>}
            <div ref={endOfMessages} />
          </section>
        )}
      </div>
      <div className="composer-area">
        <Composer disabled={isLoading} onSend={onSend} />
        <p className="disclaimer">
          Finch can make mistakes. Check important information against the relevant policy.
        </p>
      </div>
    </main>
  );
}
