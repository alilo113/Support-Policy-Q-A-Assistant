import ReactMarkdown from "react-markdown";
import type { ChatMessage as ChatMessageType } from "../types";

type ChatMessageProps = {
  message: ChatMessageType;
};

function cleanSourceTitle(source: string): string {
  return source
    .replace(/\.pdf$/i, "")
    .replace(/\s*[_-]\s*[_-]\s*Wise Help Centre.*$/i, "")
    .replace(/\s*[-|]\s*Wise Help Centre.*$/i, "")
    .trim();
}

function formatAssistantContent(content: string): string {
  return content
    .replace(/[ \t]+(?=\[Source\s+\d+\])/g, " ")
    .replace(/\[Source\s+(\d+)\]/g, "[$&](#citation-$1)");
}

export default function ChatMessage({ message }: ChatMessageProps) {
  const isAssistant = message.role === "assistant";
  const citedIds = new Set(
    Array.from(message.content.matchAll(/\[Source\s+(\d+)\]/g), (match) => Number(match[1])),
  );
  const citedSources = isAssistant
    ? (message.sources ?? []).filter((source) => citedIds.has(source.id))
    : [];
  const uniqueCitedSources = citedSources.filter(
    (source, index, sources) =>
      sources.findIndex((candidate) =>
        candidate.source === source.source && candidate.page === source.page,
      ) === index,
  );

  return (
    <article className={`message-row ${isAssistant ? "assistant-row" : "user-row"}`}>
      {isAssistant && <div className="message-avatar" aria-hidden="true">f.</div>}
      <div className="message-content">
        <div className="message-author">{isAssistant ? "Finch" : "You"}</div>
        {Boolean(message.content) && (
          <div className={`message-bubble ${isAssistant ? "assistant-bubble" : "user-bubble"}`}>
            {isAssistant ? (
              <ReactMarkdown
                components={{
                  a: ({ href, children }) =>
                    /^#citation-\d+$/.test(href ?? "") ? (
                      <span className="citation-pill">{children}</span>
                    ) : (
                      <a href={href} target="_blank" rel="noreferrer">{children}</a>
                    ),
                }}
              >
                {formatAssistantContent(message.content)}
              </ReactMarkdown>
            ) : (
              message.content.split("\n").map((line, index, lines) => (
                <span key={`${message.id}-${index}`}>
                  {line || "\u00a0"}
                  {index < lines.length - 1 && <br />}
                </span>
              ))
            )}
          </div>
        )}
        {uniqueCitedSources.length > 0 && (
          <section className="sources-footer" aria-label="Sources">
            <h3>Sources</h3>
            <ul>
              {uniqueCitedSources.map((source) => (
                <li key={`${source.source}-${source.page ?? "unknown"}`}>
                  <span className="source-document">{cleanSourceTitle(source.source)}</span>
                  {source.page !== null && (
                    <span className="source-page">Page {source.page}</span>
                  )}
                </li>
              ))}
            </ul>
          </section>
        )}
      </div>
      {!isAssistant && <div className="user-avatar" aria-hidden="true">A</div>}
    </article>
  );
}
