import { suggestedQuestions } from "../data/prompts";

type WelcomePanelProps = {
  onSelectQuestion: (question: string) => void;
};

export default function WelcomePanel({ onSelectQuestion }: WelcomePanelProps) {
  return (
    <section className="welcome-panel" aria-labelledby="welcome-title">
      <div className="welcome-orbit orbit-one" />
      <div className="welcome-orbit orbit-two" />
      <div className="welcome-content">
        <div className="eyebrow"><span /> YOUR SUPPORT SIDEKICK</div>
        <h1 id="welcome-title">Support, made <em>clear.</em></h1>
        <p className="welcome-description">
          Get straightforward answers about transfers, payments, and policies —
          all grounded in your trusted support resources.
        </p>
        <div className="suggestion-grid">
          {suggestedQuestions.map((item) => (
            <button
              className="suggestion-card"
              key={item.title}
              onClick={() => onSelectQuestion(item.question)}
            >
              <span className="suggestion-icon" aria-hidden="true">{item.icon}</span>
              <span className="suggestion-copy">
                <strong>{item.title}</strong>
                <small>{item.question}</small>
              </span>
              <span className="suggestion-arrow" aria-hidden="true">↗</span>
            </button>
          ))}
        </div>
      </div>
      <div className="welcome-art" aria-hidden="true">
        <div className="art-ring ring-back" />
        <div className="art-ring ring-front" />
        <div className="art-card">
          <span className="art-card-label">TRANSFER STATUS</span>
          <div className="art-card-check">✓</div>
          <strong>On its way</strong>
          <span className="art-card-line" />
          <span className="art-card-small">Everything is looking good</span>
        </div>
        <span className="art-spark spark-a">✳</span>
        <span className="art-spark spark-b">✦</span>
      </div>
    </section>
  );
}
