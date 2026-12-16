import asyncio
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import retrieval
import server


class RetrievalSourceTests(unittest.TestCase):
    def test_formats_source_metadata_with_matching_citation_ids(self):
        hits = [
            {
                "fields": {
                    "chunk_text": "Transfer tracker instructions.",
                    "source": "How do I check my transfer status.pdf",
                    "page": 2.0,
                }
            },
            {
                "fields": {
                    "chunk_text": "Payment arrival details.",
                    "source": "When will my money arrive.pdf",
                    "page": 4,
                }
            },
        ]

        context, sources = retrieval._format_hits_and_sources(hits)

        self.assertIn("[Source 1 | How do I check my transfer status.pdf | page 2]", context)
        self.assertIn("[Source 2 | When will my money arrive.pdf | page 4]", context)
        self.assertEqual([source["id"] for source in sources], [1, 2])
        self.assertEqual(sources[0]["snippet"], "Transfer tracker instructions.")
        self.assertEqual(sources[0]["page"], 2)

    def test_insufficient_evidence_returns_no_sources(self):
        with (
            patch.object(retrieval, "load_dotenv"),
            patch.object(retrieval.os, "getenv", return_value="test-key"),
            patch.object(retrieval, "search_similar_chunks", return_value=[]),
        ):
            answer, sources = retrieval.answer_fintech_support_question_with_sources(
                "Question without indexed evidence",
            )

        self.assertEqual(answer, retrieval.INSUFFICIENT_EVIDENCE)
        self.assertEqual(sources, [])

    def test_model_insufficient_evidence_discards_retrieved_sources(self):
        hit = {
            "fields": {
                "chunk_text": "A source that does not answer the question.",
                "source": "policy.pdf",
                "page": 1,
            }
        }
        patcher = patch.object(retrieval.genai, "Client")
        with (
            patch.object(retrieval, "load_dotenv"),
            patch.object(retrieval.os, "getenv", return_value="test-key"),
            patch.object(retrieval, "search_similar_chunks", return_value=[hit]),
            patcher as client_mock,
        ):
            client_mock.return_value.models.generate_content.return_value.text = (
                retrieval.INSUFFICIENT_EVIDENCE
            )
            answer, sources = retrieval.answer_fintech_support_question_with_sources(
                "Question not answered by the source",
            )

        self.assertEqual(answer, retrieval.INSUFFICIENT_EVIDENCE)
        self.assertEqual(sources, [])

    def test_grounded_answer_returns_sources_and_requests_inline_citations(self):
        hit = {
            "fields": {
                "chunk_text": "Use the tracker in the account activity list.",
                "source": "How do I check my transfer status.pdf",
                "page": 3,
            }
        }
        with (
            patch.object(retrieval, "load_dotenv"),
            patch.object(retrieval.os, "getenv", return_value="test-key"),
            patch.object(retrieval, "search_similar_chunks", return_value=[hit]),
            patch.object(retrieval.genai, "Client") as client_mock,
        ):
            client_mock.return_value.models.generate_content.return_value.text = (
                "Open your account activity list [Source 1]."
            )
            answer, sources = retrieval.answer_fintech_support_question_with_sources(
                "How do I check my transfer status?",
            )

        self.assertIn("[Source 1]", answer)
        self.assertEqual(sources[0]["source"], "How do I check my transfer status.pdf")
        self.assertIn(
            "cite every factual claim inline using [Source X]",
            client_mock.return_value.models.generate_content.call_args.kwargs[
                "config"
            ].system_instruction,
        )

    def test_stream_yields_answer_tokens_then_matching_sources(self):
        hit = {
            "fields": {
                "chunk_text": "Use the tracker in your account.",
                "source": "transfer-status.pdf",
                "page": 3,
            }
        }
        with (
            patch.object(retrieval, "load_dotenv"),
            patch.object(retrieval.os, "getenv", return_value="test-key"),
            patch.object(retrieval, "search_similar_chunks", return_value=[hit]),
            patch.object(retrieval.genai, "Client") as client_mock,
        ):
            client_mock.return_value.models.generate_content_stream.return_value = iter(
                [
                    SimpleNamespace(text="Check your tracker "),
                    SimpleNamespace(text="[Source 1]."),
                ]
            )
            events = list(
                retrieval.stream_fintech_support_question_with_sources(
                    "How do I check status?",
                )
            )

        self.assertEqual(
            events,
            [
                {"type": "token", "text": "Check your tracker "},
                {"type": "token", "text": "[Source 1]."},
                {
                    "type": "done",
                    "sources": [
                        {
                            "id": 1,
                            "source": "transfer-status.pdf",
                            "page": 3,
                            "snippet": "Use the tracker in your account.",
                        }
                    ],
                },
            ],
        )

    def test_stream_without_context_emits_insufficient_evidence_and_no_sources(self):
        with (
            patch.object(retrieval, "load_dotenv"),
            patch.object(retrieval.os, "getenv", return_value="test-key"),
            patch.object(retrieval, "search_similar_chunks", return_value=[]),
        ):
            events = list(
                retrieval.stream_fintech_support_question_with_sources("No matching policy"),
            )

        self.assertEqual(events[0]["text"], retrieval.INSUFFICIENT_EVIDENCE)
        self.assertEqual(events[1], {"type": "done", "sources": []})


class QuestionEndpointTests(unittest.TestCase):
    def test_returns_answer_and_sources(self):
        sources = [{"id": 1, "source": "policy.pdf", "page": 2, "snippet": "Details"}]
        with patch.object(
            server,
            "answer_fintech_support_question_with_sources",
            return_value=("Answer [Source 1]", sources),
        ):
            payload = server.question_handler(server.promptSchema(prompt="Question"))

        self.assertEqual(payload, {"response": "Answer [Source 1]", "sources": sources})

    def test_returns_empty_sources_for_insufficient_evidence(self):
        with patch.object(
            server,
            "answer_fintech_support_question_with_sources",
            return_value=(retrieval.INSUFFICIENT_EVIDENCE, []),
        ):
            payload = server.question_handler(server.promptSchema(prompt="Question"))

        self.assertEqual(payload["response"], retrieval.INSUFFICIENT_EVIDENCE)
        self.assertEqual(payload["sources"], [])

    def test_stream_endpoint_encodes_server_sent_events(self):
        events = [
            {"type": "token", "text": "Hello "},
            {"type": "token", "text": "[Source 1]."},
            {"type": "done", "sources": []},
        ]
        with patch.object(
            server,
            "stream_fintech_support_question_with_sources",
            return_value=iter(events),
        ):
            response = server.question_stream_handler(server.promptSchema(prompt="Question"))

            async def read_body():
                return b"".join([part async for part in response.body_iterator])

            body = asyncio.run(read_body()).decode("utf-8")
        self.assertEqual(response.media_type, "text/event-stream")
        self.assertIn('data: {"type": "token", "text": "Hello "}\n\n', body)
        self.assertIn('data: {"type": "done", "sources": []}\n\n', body)


if __name__ == "__main__":
    unittest.main()