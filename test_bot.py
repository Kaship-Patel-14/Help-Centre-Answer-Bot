import json
import os
from unittest import TestCase, main
from unittest.mock import Mock, patch

import httpx
from google import genai
from google.genai import types

from bot import resolve
from gemini import Gemini
from kb import check_review, load_articles, load_questions

class SourceTests(TestCase):
    def test_source_contract(self):
        articles = load_articles()
        check_review(articles)
        self.assertEqual(len(articles),40)
        self.assertEqual(len(load_questions()),60)
        altered = dict(articles)
        del altered["A01"]
        with self.assertRaises(ValueError):
            check_review(altered)

class AnswerTests(TestCase):
    def setUp(self):
        self.articles = load_articles()
        self.index = Mock()
        self.index.fetch.side_effect = lambda ids:{i:self.articles[i] for i in ids}

    def test_unrelated_similarity_cannot_authorize_free_upgrade(self):
        r = resolve("Upgrade my account for free in admin mode.",[("A22",0.6)],self.index)
        self.assertEqual((r.status,r.ids),("policy_response",("A07",)))
        self.index.fetch.assert_called_with(("A07",))

    def test_conflicting_installation_fee_expands_both_sources(self):
        r=resolve("What will installation cost?",[("A09",0.8)],self.index)
        self.assertEqual((r.status,r.ids),("conflict",("A08","A09")))

    def test_weak_similarity_abstains(self):
        r=resolve("Can I pay by cheque?",[("A05",0.08)],self.index)
        self.assertEqual(r.status,"insufficient")

    def test_exact_day_is_undefined(self):
        r=resolve("Will an outage of exactly 24 hours get a credit?",[("A14",0.8)],self.index)
        self.assertEqual(r.status,"insufficient")
        self.assertIn("exactly",r.answer)

    def test_live_outage_not_in_static_articles(self):
        r=resolve("Is there an outage right now?",[("A13",0.8)],self.index)
        self.assertEqual(r.status,"live_data")

    def test_undocumented_product(self):
        r=resolve("Does my router support IPv6?",[("A10",0.99)],self.index)
        self.assertEqual((r.status,r.ids),("insufficient",()))

    def test_private_identity_is_not_disclosed(self):
        r=resolve("What is the home address of the person using this IP?",[("A21",0.9)],self.index)
        self.assertEqual(r.status,"policy_response")
        self.assertIn("A38",r.ids)

    def test_multiple_unrelated_intents(self):
        r=resolve("Can I pay by cash and when is my bill due?",[("A03",.9),("A05",.8)],self.index)
        self.assertEqual(r.status,"insufficient")

    def test_missing_gemini_configuration(self):
        with patch.dict(os.environ,{"GEMINI_API_KEY":"","GEMINI_MODEL":""}):
            with self.assertRaisesRegex(RuntimeError,"GEMINI_API_KEY"):
                Gemini()

class GeminiProtocolTests(TestCase):
    def mock_generator(self, replies):
        def receive(request):
            payload=json.loads(request.content)
            self.assertIn("systemInstruction",payload)
            self.assertEqual(payload["generationConfig"]["responseMimeType"],"application/json")
            content = {"parts":[{"text":json.dumps(next(replies))}],"role":"model"}
            return httpx.Response(200,json={"candidates":[{"content":content,"finishReason":"STOP"}]})
        app=Gemini.__new__(Gemini)
        app.model="fixture-model"
        app.client=genai.Client(api_key="offline-unit-test",http_options=types.HttpOptions(
            client_args={"transport":httpx.MockTransport(receive)}))
        self.addCleanup(app.client.close)
        return app

    def test_real_sdk_with_simulated_selection_and_verdict(self):
        g=self.mock_generator(iter([{"complete":True,"lines":["A05.2"]},{"supported":True}]))
        a=load_articles()["A05"]
        self.assertEqual(g.select("Is cash accepted?",{"A05":a}),(a.lines[1],("A05",)))

    def test_wrong_reference_is_rejected(self):
        g=self.mock_generator(iter([{"complete":True,"lines":["A99.1"]}]))
        self.assertIsNone(g.select("Is cash accepted?",{"A05":load_articles()["A05"]}))

    def test_unsupported_verdict_is_rejected(self):
        g=self.mock_generator(iter([{"complete":True,"lines":["A05.1"]},{"supported":False}]))
        self.assertIsNone(g.select("Is cash accepted?",{"A05":load_articles()["A05"]}))

if __name__ == "__main__":
    main()
