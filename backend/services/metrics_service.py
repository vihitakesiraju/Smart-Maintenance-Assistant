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
        if not self.latencies:
            return {
                "top_k_hit_rate": 0.0,
                "avg_latency": 0.0,
                "mttr_reduction": 0.0,
                "hallucination_rate": 0.0,
                "total_queries": 0
            }
        
        # Top-k hit rate: percentage of queries with at least one source
        top_k_hit_rate = sum(1 for count in self.source_counts if count > 0) / len(self.source_counts) * 100
        
        # Average latency
        avg_latency = sum(self.latencies) / len(self.latencies)
        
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
        
        return {
            "top_k_hit_rate": round(top_k_hit_rate, 2),
            "avg_latency": round(avg_latency, 3),
            "mttr_reduction": round(mttr_reduction, 2),
            "hallucination_rate": round(hallucination_rate, 2),
            "total_queries": self.total_queries
        }
    
    def reset(self):
        """Reset all metrics"""
        self.queries.clear()
        self.latencies.clear()
        self.source_counts.clear()
        self.has_answer.clear()
        self.total_queries = 0
        self.resolved_issues.clear()

