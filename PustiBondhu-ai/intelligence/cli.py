import argparse
from pathlib import Path

from .analytics.food_ranker import top_foods
from .analytics.trend_forecaster import forecast_next
from .documents.lab_report_parser import parse_report
from .evaluation.retrieval_metrics import hit_rate
from .llm.ollama_client import LLMUnavailable
from .pipelines.context_builder import describe
from .pipelines.meal_image_pipeline import analyse_meal
from .pipelines.rag_pipeline import RagPipeline
from .retrieval.food_retriever import FoodRetriever


def main():
    parser = argparse.ArgumentParser(prog="intelligence")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("ask", help="question answering over the food table").add_argument("question")
    commands.add_parser("search", help="search foods").add_argument("query")
    commands.add_parser("image", help="find foods in a photo").add_argument("path")
    commands.add_parser("report", help="parse a lab report text file").add_argument("path")
    commands.add_parser("top", help="rank foods by a nutrient").add_argument("nutrient")
    commands.add_parser("forecast", help="next value of a series").add_argument("values", nargs="+", type=float)
    commands.add_parser("evaluate", help="retrieval hit rate")
    args = parser.parse_args()

    if args.command == "ask":
        result = RagPipeline().ask(args.question)
        print(result["answer"], *result["sources"], sep="\n")
    elif args.command == "search":
        print(*map(describe, FoodRetriever().search(args.query)), sep="\n")
    elif args.command == "image":
        try:
            print(*analyse_meal(args.path), sep="\n")
        except LLMUnavailable as error:
            print(error)
    elif args.command == "report":
        print(*parse_report(Path(args.path).read_text(encoding="utf-8")), sep="\n")
    elif args.command == "top":
        print(*map(describe, top_foods(FoodRetriever().foods, args.nutrient)), sep="\n")
    elif args.command == "forecast":
        print(round(forecast_next(args.values), 2))
    else:
        print(f"hit rate@5: {hit_rate(FoodRetriever()):.2f}")


if __name__ == "__main__":
    main()
