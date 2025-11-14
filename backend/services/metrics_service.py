"""
Metrics Service - Track KPIs
- Top-k hit rate ≥85%
- Answer latency ≤1.5s
- MTTR reduction ↓20%
- Model hallucination rate <3%
"""
from typing import List, Dict, Optional
from collections import deque
import time

from services.database import DatabaseService

class MetricsService:
    def __init__(self, database: Optional[DatabaseService] = None):
        # MongoDB database service
        self.db = database or DatabaseService()
        self.use_mongodb = self.db.is_connected()
        
        # In-memory fallback (for backward compatibility and when MongoDB is unavailable)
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
        # Save to MongoDB if available
        if self.use_mongodb:
            self.db.save_feedback(conversation_id, is_helpful, comment)
        
        # Also keep in-memory for backward compatibility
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
        # Save to MongoDB if available
        if self.use_mongodb:
            self.db.save_predictions(predictions)
        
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
    
    def record_query(self, query: str, latency: float, has_answer: bool, sources_count: int, conversation_id: Optional[str] = None):
        """Record a query and its metrics"""
        # Save to MongoDB if available
        if self.use_mongodb:
            self.db.save_query_metric(query, latency, has_answer, sources_count, conversation_id)
            
            # Calculate and save hallucination score
            hallucination_score = 1.0 if (has_answer and sources_count == 0) else 0.0
            if conversation_id:
                self.db.save_hallucination_score(
                    conversation_id=conversation_id,
                    query=query,
                    answer="",  # Answer not available here, will be updated if needed
                    sources_count=sources_count,
                    has_answer=has_answer,
                    hallucination_score=hallucination_score
                )
        
        # Also keep in-memory for backward compatibility
        self.queries.append(query)
        self.latencies.append(latency)
        self.source_counts.append(sources_count)
        self.has_answer.append(has_answer)
        self.total_queries += 1
    
    def record_issue_resolution(self, issue_time: float):
        """Record time to resolve an issue (in minutes)"""
        # Save to MongoDB if available
        if self.use_mongodb:
            self.db.save_issue_resolution(issue_time)
        
        # Also keep in-memory for backward compatibility
        self.resolved_issues.append(issue_time)
    
    def get_metrics(self) -> Dict:
        """Calculate and return all KPI metrics"""
        # Try to get metrics from MongoDB first, fallback to in-memory
        if self.use_mongodb:
            query_stats = self.db.get_query_stats()
            feedback_stats = self.db.get_feedback_stats()
            prediction_stats = self.db.get_prediction_stats()
            mttr_stats = self.db.get_mttr_stats(self.baseline_mttr)
            
            # Use MongoDB data if available
            top_k_hit_rate = query_stats.get("top_k_hit_rate", 0.0)
            avg_latency = query_stats.get("avg_latency", 0.0)
            hallucination_rate = query_stats.get("hallucination_rate", 0.0)
            total_queries = query_stats.get("total_queries", 0)
            
            feedback_total = feedback_stats.get("total", 0)
            feedback_positive = feedback_stats.get("positive", 0)
            helpful_rate = feedback_stats.get("helpful_rate", 0.0)
            
            predicted_failures_24h = prediction_stats.get("predicted_failures_24h", 0)
            avg_failure_risk = prediction_stats.get("avg_failure_risk", 0.0)
            avg_lead_time_hours = prediction_stats.get("avg_lead_time_hours", 0.0)
            
            mttr_reduction = mttr_stats.get("mttr_reduction", 0.0)
            
            # Calculate downtime and troubleshooting reduction from predictions
            if predicted_failures_24h > 0:
                risk_factor = avg_failure_risk
                coverage_factor = min(1.0, predicted_failures_24h / max(total_queries, 1))
                downtime_reduction = round(18.0 * risk_factor * coverage_factor, 2)
                troubleshooting_reduction = round(40.0 * risk_factor * coverage_factor, 2)
            else:
                downtime_reduction = 0.0
                troubleshooting_reduction = 0.0
        else:
            # Fallback to in-memory calculations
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
                target_latency = 1.5
                latency_improvement = max(0, (target_latency - avg_latency) / target_latency)
                mttr_reduction = latency_improvement * 20  # Estimate 20% reduction
            
            # Hallucination rate: queries with no sources but still answered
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
            
            total_queries = self.total_queries
            predicted_failures_24h = self.predicted_failures
            avg_failure_risk = self.avg_failure_risk
            avg_lead_time_hours = self.avg_lead_time
            downtime_reduction = self.downtime_reduction
            troubleshooting_reduction = self.troubleshooting_reduction
            feedback_total = self.feedback_total
            feedback_positive = self.feedback_positive
        
        return {
            "top_k_hit_rate": round(top_k_hit_rate, 2),
            "avg_latency": round(avg_latency, 3),
            "mttr_reduction": round(mttr_reduction, 2),
            "hallucination_rate": round(hallucination_rate, 2),
            "total_queries": total_queries,
            "predicted_failures_24h": predicted_failures_24h,
            "avg_failure_risk": round(avg_failure_risk, 3),
            "avg_lead_time_hours": round(avg_lead_time_hours, 2),
            "downtime_reduction": round(downtime_reduction, 2),
            "troubleshooting_time_reduction": round(troubleshooting_reduction, 2),
            "prediction_timestamp": self.prediction_timestamp,
            "feedback_total": feedback_total,
            "feedback_positive": feedback_positive,
            "feedback_helpful_rate": round(helpful_rate, 2)
        }
    
    def reset(self):
        """Reset all metrics"""
        # Reset MongoDB data if available
        if self.use_mongodb:
            self.db.reset_all_data()
        
        # Reset in-memory data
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

