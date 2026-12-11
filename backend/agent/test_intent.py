import json
import unittest
from unittest.mock import Mock

from groq import APIError

from agent.answer import CardioGraphAgent
from agent.intent_classifier import IntentClassifier
from agent.safety_gate import SafetyGate


class StubAPIError(APIError):
    def __init__(self):
        Exception.__init__(self, "test API failure")


INTENT_CASES = [
    ("Hi", "greeting"),
    ("Hello", "greeting"),
    ("How are you?", "greeting"),
    ("Thank you", "gratitude"),
    ("What is todays date?", "date"),
    ("What is today's date?", "date"),
    ("What time is it?", "time"),
    ("Who are you?", "identity"),
    ("What can you do?", "capabilities"),
    ("Where is India?", "unknown"),
    ("Who is the prime minister?", "out_of_domain"),
    ("Write a Python program", "out_of_domain"),
    ("What is the Avengers movie release date?", "out_of_domain"),
    ("What is type 2 diabetes?", "medical"),
    ("What is hypertension?", "medical"),
    ("How is diabetes related to CKD?", "medical"),
    ("Can cricket affect blood pressure?", "medical"),
]


class IntentClassifierTests(unittest.TestCase):
    def setUp(self):
        self.classifier = IntentClassifier()

    def test_classifies_known_intents(self):
        for question, expected in INTENT_CASES:
            with self.subTest(question=question):
                self.assertEqual(
                    self.classifier.classify(question),
                    expected
                )


class UnknownIntentClassificationTests(unittest.TestCase):
    def setUp(self):
        self.agent = CardioGraphAgent.__new__(
            CardioGraphAgent
        )
        self.agent.model = "test-model"
        self.agent.client = Mock()

    def set_response(self, content):
        choice = Mock()
        choice.message.content = content
        response = Mock()
        response.choices = [choice]
        self.agent.client.chat.completions.create.return_value = (
            response
        )

    def test_returns_valid_medical_classification(self):
        self.set_response('{"intent":"medical"}')

        result = self.agent.classify_unknown_intent(
            "Tell me about a newly described health condition"
        )

        self.assertEqual(result, "medical")
        call = self.agent.client.chat.completions.create.call_args
        self.assertEqual(
            call.kwargs["response_format"],
            {"type": "json_object"}
        )
        self.assertIn(
            "newly described health condition",
            call.kwargs["messages"][1]["content"]
        )

    def test_invalid_classifier_output_is_uncertain(self):
        for content in (
            "not json",
            '{"intent":"unrecognized"}',
            '{"intent":[]}',
            "[]"
        ):
            with self.subTest(content=content):
                self.set_response(content)
                self.assertEqual(
                    self.agent.classify_unknown_intent(
                        "A question with unfamiliar wording"
                    ),
                    "uncertain"
                )


class IntentRoutingTests(unittest.TestCase):
    def make_agent(self):
        agent = CardioGraphAgent.__new__(CardioGraphAgent)
        agent.safety = SafetyGate()
        agent.intent_classifier = IntentClassifier()
        agent.retriever = Mock()
        return agent

    def test_safety_response_precedes_intent_classification(self):
        agent = self.make_agent()
        agent.intent_classifier = Mock()

        result = agent.ask("I have severe chest pain")

        self.assertEqual(result["status"], "safety_response")
        agent.intent_classifier.classify.assert_not_called()
        agent.retriever.retrieve.assert_not_called()

    def test_greeting_returns_without_retrieval(self):
        agent = self.make_agent()

        result = agent.ask("Hello")

        self.assertEqual(result["intent"], "greeting")
        self.assertEqual(result["status"], "direct_response")
        self.assertEqual(result["mode"], "none")
        self.assertEqual(result["sources"], [])
        agent.retriever.retrieve.assert_not_called()

    def test_unknown_intent_uses_llm_classification(self):
        agent = self.make_agent()
        agent.classify_unknown_intent = Mock(
            return_value="out_of_domain"
        )

        with self.assertLogs(
            "cardiograph",
            level="INFO"
        ) as captured:
            result = agent.ask("Where is India?")

        self.assertEqual(result["intent"], "out_of_domain")
        self.assertEqual(result["status"], "out_of_domain")
        self.assertIn(
            "Classified intent: out_of_domain",
            captured.output[0]
        )
        agent.classify_unknown_intent.assert_called_once_with(
            "Where is India?"
        )
        agent.retriever.retrieve.assert_not_called()

    def test_groq_failure_logs_and_returns_uncertain(self):
        agent = self.make_agent()
        agent.classify_unknown_intent = Mock(
            side_effect=StubAPIError()
        )

        with self.assertLogs(
            "cardiograph",
            level="ERROR"
        ) as captured:
            result = agent.ask("Where is India?")

        self.assertEqual(result["intent"], "uncertain")
        self.assertEqual(result["status"], "intent_uncertain")
        self.assertIn(
            "LLM intent classification failed",
            captured.output[0]
        )
        agent.retriever.retrieve.assert_not_called()


class AnswerStatusTests(unittest.TestCase):
    def setUp(self):
        self.agent = CardioGraphAgent.__new__(
            CardioGraphAgent
        )
        self.agent.safety = SafetyGate()
        self.agent.intent_classifier = IntentClassifier()
        self.agent.retriever = Mock()
        self.agent.retriever.retrieve.return_value = {
            "mode": "hybrid",
            "routing_reason": "test",
            "paths": [],
            "graph_results": [],
            "shared_neighbors": [],
            "vector_results": [],
            "entities": [],
            "fallback_used": False
        }
        self.agent.prepare_evidence = Mock(
            return_value=(
                [{"source_id": "S1", "text": "evidence"}],
                [{"id": "S1", "name": "Source", "url": "https://example.test"}]
            )
        )
        self.agent.model = "test-model"
        self.agent.client = Mock()

    def set_response(self, content):
        choice = Mock()
        choice.finish_reason = "stop"
        choice.message.content = content
        completion = Mock()
        completion.choices = [choice]
        completion.usage = None
        self.agent.client.chat.completions.create.return_value = (
            completion
        )

    def test_insufficient_evidence_clears_sources(self):
        self.set_response(json.dumps({
            "paragraphs": [],
            "insufficient_evidence": True
        }))

        result = self.agent.ask("What is diabetes?")

        self.assertEqual(
            result["status"],
            "insufficient_evidence"
        )
        self.assertEqual(result["sources"], [])

    def test_invalid_structured_answer_has_citation_failure_status(self):
        self.set_response(json.dumps({
            "paragraphs": [],
            "insufficient_evidence": False
        }))

        result = self.agent.ask("What is diabetes?")

        self.assertEqual(
            result["status"],
            "citation_validation_failed"
        )
        self.assertIn("valid supporting citations", result["answer"])


if __name__ == "__main__":
    unittest.main()
