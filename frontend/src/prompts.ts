export type SuggestedPrompt = {
  title: string;
  question: string;
  icon: string;
};

export const suggestedQuestions: SuggestedPrompt[] = [
  {
    title: "Transfer status",
    question: "How do I check the status of a transfer?",
    icon: "↗",
  },
  {
    title: "Arrival time",
    question: "When will my money arrive?",
    icon: "◷",
  },
  {
    title: "Payment limits",
    question: "What are the limits for my transfers?",
    icon: "≡",
  },
];
