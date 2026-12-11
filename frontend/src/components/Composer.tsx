import { useState, type FormEvent, type KeyboardEvent } from "react";

type ComposerProps = {
  disabled: boolean;
  onSend: (question: string) => void;
};

export default function Composer({ disabled, onSend }: ComposerProps) {
  const [value, setValue] = useState("");

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const question = value.trim();
    if (!question || disabled) return;
    onSend(question);
    setValue("");
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      event.currentTarget.form?.requestSubmit();
    }
  }

  return (
    <form className="composer" onSubmit={submit}>
      <textarea
        aria-label="Ask a support question"
        placeholder="Ask anything about transfers, payments, or policies..."
        value={value}
        onChange={(event) => setValue(event.target.value)}
        onKeyDown={handleKeyDown}
        rows={1}
        disabled={disabled}
      />
      <div className="composer-footer">
        <span className="composer-hint">
          <kbd>↵</kbd> to send <span className="hint-divider">·</span> <kbd>shift</kbd> + <kbd>↵</kbd> for a new line
        </span>
        <button
          className="send-button"
          type="submit"
          disabled={disabled || !value.trim()}
          aria-label="Send question"
        >
          <span>{disabled ? "Thinking" : "Ask Finch"}</span>
          <svg viewBox="0 0 20 20" aria-hidden="true">
            <path d="M4 10h11M10 5l5 5-5 5" />
          </svg>
        </button>
      </div>
    </form>
  );
}
