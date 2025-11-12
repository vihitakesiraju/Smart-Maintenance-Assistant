"""
Metrics Service - Track KPIs
- Top-k hit rate ≥85%
- Answer latency ≤1.5s
- MTTR reduction ↓20%
- Model hallucination rate <3%
"""
from typing import List, Dict
from collections import deque
import time

class MetricsService:
    def __init__(self):
        self.queries = deque(maxlen=1000)  # Store last 1000 queries
        self.latencies = deque(maxlen=1000)
        self.source_counts = deque(maxlen=1000)
        self.has_answer = deque(maxlen=1000)
        self.total_queries = 0
        
        # Baseline MTTR (Mean Time To Repair) - hypothetical baseline
        self.baseline_mttr = 120.0  # minutes (2 hours)
        self.resolved_issues = []
        self.predicted_failures = 0
        self.avg_failure_risk = 0.0
        self.avg_lead_time = 0.0
        self.prediction_timestamp: float = time.time()
        self.downtime_reduction = 0.0
        self.troubleshooting_reduction = 0.0
        self.feedback_entries: List[Dict] = []
        self.feedback_positive = 0
        self.feedback_total = 0
    
    def record_feedback(self, conversation_id: str, is_helpful: bool, comment: str = ""):
        entry = {
            "conversation_id": conversation_id,
            "is_helpful": is_helpful,
            "comment": comment,
            "timestamp": time.time()
        }
        self.feedback_entries.append(entry)
        self.feedback_total += 1
        if is_helpful:
            self.feedback_positive += 1
    
    def record_predictions(self, predictions: List[Dict]):
        if not predictions:
            self.predicted_failures = 0
            self.avg_failure_risk = 0.0
            self.avg_lead_time = 0.0
            self.downtime_reduction = 0.0
            self.troubleshooting_reduction = 0.0
            return
        
        critical = [p for p in predictions if p.get("status") == "critical"]
        warning = [p for p in predictions if p.get("status") == "warning"]
        self.prediction_timestamp = time.time()
        self.predicted_failures = len(critical)
        risks = [p.get("risk_score", 0.0) for p in predictions]
        self.avg_failure_risk = sum(risks) / len(risks)
        
        lead_times = [
            p["time_to_failure_hours"]
            for p in predictions
            if p.get("time_to_failure_hours") is not None
        ]
        if lead_times:
            self.avg_lead_time = sum(lead_times) / len(lead_times)
        else:
            self.avg_lead_time = 0.0
        
        risk_factor = sum(risks) / len(predictions)
        high_priority_assets = len(critical) + len(warning) * 0.5
        coverage_factor = min(1.0, high_priority_assets / max(len(predictions), 1))
        self.downtime_reduction = round(18.0 * risk_factor * coverage_factor, 2)
        self.troubleshooting_reduction = round(40.0 * risk_factor * coverage_factor, 2)
    
    def record_query(self, query: str, latency: float, has_answer: bool, sources_count: int):
        """Record a query and its metrics"""
        self.queries.append(query)
        self.latencies.append(latency)
        self.source_counts.append(sources_count)
        self.has_answer.append(has_answer)
        self.total_queries += 1
    
    def record_issue_resolution(self, issue_time: float):
        """Record time to resolve an issue (in minutes)"""
        self.resolved_issues.append(issue_time)
    
    def get_metrics(self) -> Dict:
        """Calculate and return all KPI metrics"""
        if self.latencies:
            top_k_hit_rate = sum(1 for count in self.source_counts if count > 0) / len(self.source_counts) * 100
            avg_latency = sum(self.latencies) / len(self.latencies)
        else:
            top_k_hit_rate = 0.0
            avg_latency = 0.0
        
        # MTTR reduction: calculate based on resolved issues
        if self.resolved_issues:
            current_mttr = sum(self.resolved_issues) / len(self.resolved_issues)
            mttr_reduction = ((self.baseline_mttr - current_mttr) / self.baseline_mttr) * 100
        else:
            # Estimate based on latency improvement (proxy metric)
            # Lower latency = faster issue resolution
            target_latency = 1.5
            latency_improvement = max(0, (target_latency - avg_latency) / target_latency)
            mttr_reduction = latency_improvement * 20  # Estimate 20% reduction
        
        # Hallucination rate: queries with no sources but still answered
        # This is a proxy - in production, you'd use more sophisticated detection
        no_source_but_answered = sum(
            1 for i in range(len(self.has_answer))
            if self.has_answer[i] and self.source_counts[i] == 0
        )
        hallucination_rate = (no_source_but_answered / len(self.has_answer) * 100) if self.has_answer else 0.0
        helpful_rate = (
            (self.feedback_positive / self.feedback_total) * 100
            if self.feedback_total
            else 0.0
        )
        
        return {
            "top_k_hit_rate": round(top_k_hit_rate, 2),
            "avg_latency": round(avg_latency, 3),
            "mttr_reduction": round(mttr_reduction, 2),
            "hallucination_rate": round(hallucination_rate, 2),
            "total_queries": self.total_queries,
            "predicted_failures_24h": self.predicted_failures,
            "avg_failure_risk": round(self.avg_failure_risk, 3),
            "avg_lead_time_hours": round(self.avg_lead_time, 2),
            "downtime_reduction": round(self.downtime_reduction, 2),
            "troubleshooting_time_reduction": round(self.troubleshooting_reduction, 2),
            "prediction_timestamp": self.prediction_timestamp,
            "feedback_total": self.feedback_total,
            "feedback_positive": self.feedback_positive,
            "feedback_helpful_rate": round(helpful_rate, 2)
        }
    
    def reset(self):
        """Reset all metrics"""
        self.queries.clear()
        self.latencies.clear()
        self.source_counts.clear()
        self.has_answer.clear()
        self.total_queries = 0
        self.resolved_issues.clear()
        self.predicted_failures = 0
        self.avg_failure_risk = 0.0
        self.avg_lead_time = 0.0
        self.downtime_reduction = 0.0
        self.troubleshooting_reduction = 0.0
        self.prediction_timestamp = time.time()
        self.feedback_entries.clear()
        self.feedback_positive = 0
        self.feedback_total = 0

