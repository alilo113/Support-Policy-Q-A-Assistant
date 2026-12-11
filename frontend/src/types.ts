export type CitationSource = {
  id: number;
  source: string;
  page: number | string | null;
  snippet: string;
};

export type AssistantStreamEvent =
  | { type: "token"; text: string }
  | { type: "done"; sources: CitationSource[] }
  | { type: "error"; detail: string };

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: CitationSource[];
};
