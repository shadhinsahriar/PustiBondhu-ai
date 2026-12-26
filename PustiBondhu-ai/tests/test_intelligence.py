import unittest

from intelligence.analytics.trend_forecaster import forecast_next
from intelligence.documents.lab_report_parser import parse_report
from intelligence.llm.ollama_client import OllamaClient
from intelligence.pipelines.rag_pipeline import RagPipeline
from intelligence.retrieval.food_retriever import FoodRetriever
from intelligence.vision.image_extractor import parse_items


class IntelligenceTests(unittest.TestCase):
    def test_report(self):
        self.assertEqual(parse_report("Hemoglobin: 11.2 g/dL (12.0 - 15.5)")[0]["status"], "Low")

    def test_forecast(self):
        self.assertAlmostEqual(forecast_next([1, 2, 3]), 4)

    def test_image_reply(self):
        self.assertEqual(parse_items("1. rice\n- fish\n"), ["rice", "fish"])

    def test_offline_fallback(self):
        result = RagPipeline(FoodRetriever(), OllamaClient(host="http://127.0.0.1:1")).ask("koi fish")
        self.assertFalse(result["generated"])
        self.assertTrue(result["sources"])


if __name__ == "__main__":
    unittest.main()
