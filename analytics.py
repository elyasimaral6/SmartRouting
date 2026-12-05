from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from ai.config import config


@dataclass
class RouteMetrics:
    algorithm: str
    length: float = 0.0
    travel_time: float = 0.0
    cost: float = 0.0
    execution_time: float = 0.0
    node_count: int = 0
    success: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "algorithm": self.algorithm,
            "length": round(self.length, 2),
            "travel_time": round(self.travel_time, 2),
            "cost": round(self.cost, 2),
            "execution_time": round(self.execution_time, 4),
            "node_count": self.node_count,
            "success": self.success
        }


class RouteAnalytics:
    def __init__(self) -> None:
        self._results: List[RouteMetrics] = []
        self._rankings: List[Any] = []

    def add_result(self, result: Dict[str, Any]) -> None:
        metrics = RouteMetrics(
            algorithm=result.get("algorithm", "Unknown"),
            length=result.get("length", 0.0),
            travel_time=result.get("travel_time", 0.0),
            cost=result.get("cost", 0.0),
            execution_time=result.get("execution_time", 0.0),
            node_count=len(result.get("route", [])),
            success=result.get("success", False)
        )
        self._results.append(metrics)

    def add_results(self, results: List[Dict[str, Any]]) -> None:
        for result in results:
            self.add_result(result)

    def calculate_smart_score(self, metrics: RouteMetrics) -> float:
        if not metrics.success:
            return float('inf')

        max_length = 5000.0
        max_time = 30.0
        max_cost = 1000.0
        max_exec = 2.0

        normalized_length = min(metrics.length / max_length, 1.0)
        normalized_time = min(metrics.travel_time / max_time, 1.0)
        normalized_cost = min(metrics.cost / max_cost, 1.0)
        normalized_exec = min(metrics.execution_time / max_exec, 1.0)

        score = (
                normalized_length * 0.35 +
                normalized_time * 0.30 +
                normalized_cost * 0.25 +
                normalized_exec * 0.10
        )

        return score * 100.0

    def rank_algorithms(self) -> List[Any]:
        rankings = []
        for metrics in self._results:
            score = self.calculate_smart_score(metrics)
            rankings.append({
                "algorithm": metrics.algorithm,
                "score": score,
                "metrics": metrics
            })
        rankings.sort(key=lambda x: x["score"])
        for i, ranking in enumerate(rankings):
            ranking["rank"] = i + 1
        self._rankings = rankings
        return rankings

    def get_best_algorithm(self) -> Optional[Dict[str, Any]]:
        if not self._results:
            return None
        rankings = self.rank_algorithms()
        return rankings[0] if rankings else None

    def get_comparison_table(self) -> List[Dict[str, Any]]:
        rankings = self.rank_algorithms()
        table = []
        for ranking in rankings:
            metrics = ranking["metrics"]
            table.append({
                "rank": ranking.get("rank", 0),
                "algorithm": metrics.algorithm,
                "length": round(metrics.length, 2),
                "travel_time": round(metrics.travel_time, 2),
                "cost": round(metrics.cost, 2),
                "execution_time": round(metrics.execution_time, 4),
                "nodes": metrics.node_count,
                "score": round(ranking["score"], 2),
                "success": metrics.success,
                "is_best": ranking.get("rank", 0) == 1
            })
        return table

    def get_best_route_data(self) -> Dict[str, Any]:
        best = self.get_best_algorithm()
        if not best:
            return {"algorithm": "Unknown", "score": 0, "metrics": None}
        return {
            "algorithm": best["algorithm"],
            "score": round(best["score"], 2),
            "metrics": best["metrics"].to_dict() if best["metrics"] else None,
            "rank": best.get("rank", 0)
        }

    def get_statistics(self) -> Dict[str, Any]:
        if not self._results:
            return {
                "total_results": 0,
                "algorithms": [],
                "success_count": 0,
                "failure_count": 0,
                "success_rate": 0.0,
                "avg_length": 0.0,
                "avg_travel_time": 0.0,
                "avg_cost": 0.0,
                "avg_execution_time": 0.0
            }

        algorithms = list(set(r.algorithm for r in self._results))
        success_count = sum(1 for r in self._results if r.success)
        successful = [r for r in self._results if r.success]

        if successful:
            avg_length = sum(r.length for r in successful) / len(successful)
            avg_time = sum(r.travel_time for r in successful) / len(successful)
            avg_cost = sum(r.cost for r in successful) / len(successful)
            avg_exec = sum(r.execution_time for r in successful) / len(successful)
        else:
            avg_length = avg_time = avg_cost = avg_exec = 0.0

        return {
            "total_results": len(self._results),
            "algorithms": algorithms,
            "success_count": success_count,
            "failure_count": len(self._results) - success_count,
            "success_rate": success_count / len(self._results) if self._results else 0.0,
            "avg_length": round(avg_length, 2),
            "avg_travel_time": round(avg_time, 2),
            "avg_cost": round(avg_cost, 2),
            "avg_execution_time": round(avg_exec, 4)
        }

    def generate_report(self) -> Dict[str, Any]:
        best = self.get_best_algorithm()
        stats = self.get_statistics()
        table = self.get_comparison_table()

        return {
            "statistics": stats,
            "best_algorithm": best["algorithm"] if best else "Unknown",
            "best_score": round(best["score"], 2) if best else 0,
            "comparison_table": table,
            "total_algorithms": len(self._results)
        }

    def clear(self) -> None:
        self._results = []
        self._rankings = []

    def has_results(self) -> bool:
        return len(self._results) > 0
