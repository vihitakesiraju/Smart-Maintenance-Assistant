"""
MongoDB Database Service
Handles connection and operations for storing feedback, metrics, and hallucination scores
"""
import os
from typing import Optional, Dict, List
from datetime import datetime
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError, DuplicateKeyError
import logging
import hashlib
import secrets

logger = logging.getLogger(__name__)


class DatabaseService:
    """MongoDB service for storing metrics, feedback, and hallucination scores"""
    
    def __init__(self):
        # MongoDB connection environment variables
        self.mongodb_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        self.mongodb_database = os.getenv("MONGODB_DATABASE", "smart_maintenance")
        self.mongodb_username = os.getenv("MONGODB_USERNAME", "")
        self.mongodb_password = os.getenv("MONGODB_PASSWORD", "")
        self.mongodb_auth_source = os.getenv("MONGODB_AUTH_SOURCE", "admin")
        self.mongodb_connection_timeout = int(os.getenv("MONGODB_CONNECTION_TIMEOUT", "5000"))
        
        # Build connection string if username/password are provided
        if self.mongodb_username and self.mongodb_password:
            # Parse URI to inject credentials
            if "@" not in self.mongodb_uri:
                # Insert credentials into URI
                uri_parts = self.mongodb_uri.replace("mongodb://", "").split("/")
                host_part = uri_parts[0]
                db_part = uri_parts[1] if len(uri_parts) > 1 else ""
                self.mongodb_uri = f"mongodb://{self.mongodb_username}:{self.mongodb_password}@{host_part}"
                if db_part:
                    self.mongodb_uri += f"/{db_part}"
                if "?" in self.mongodb_uri:
                    self.mongodb_uri += f"&authSource={self.mongodb_auth_source}"
                else:
                    self.mongodb_uri += f"?authSource={self.mongodb_auth_source}"
        
        self.client: Optional[MongoClient] = None
        self.db = None
        self._initialize_connection()
    
    def _initialize_connection(self):
        """Initialize MongoDB connection"""
        try:
            self.client = MongoClient(
                self.mongodb_uri,
                serverSelectionTimeoutMS=self.mongodb_connection_timeout
            )
            # Test connection
            self.client.admin.command('ping')
            self.db = self.client[self.mongodb_database]
            
            # Create indexes for better query performance
            self._create_indexes()
            
            logger.info(f"Connected to MongoDB database: {self.mongodb_database}")
        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            print("could not connect to mongodb:", e)
            logger.warning(f"Could not connect to MongoDB: {e}")
            logger.warning("Metrics will not be persisted. Please check MongoDB connection settings.")
            self.client = None
            self.db = None
        except Exception as e:
            logger.error(f"Unexpected error connecting to MongoDB: {e}")
            self.client = None
            self.db = None
    
    def _create_indexes(self):
        """Create indexes for better query performance"""
        if self.db is None:
            return
        
        try:
            # Indexes for feedback collection
            self.db.feedback.create_index("conversation_id")
            self.db.feedback.create_index("timestamp")
            self.db.feedback.create_index([("conversation_id", 1), ("timestamp", -1)])
            
            # Indexes for query_metrics collection
            self.db.query_metrics.create_index("timestamp")
            self.db.query_metrics.create_index("conversation_id")
            self.db.query_metrics.create_index([("timestamp", -1)])
            
            # Indexes for predictions collection
            self.db.predictions.create_index("equipment_id")
            self.db.predictions.create_index("timestamp")
            self.db.predictions.create_index([("timestamp", -1)])
            
            # Indexes for hallucination_scores collection
            self.db.hallucination_scores.create_index("conversation_id")
            self.db.hallucination_scores.create_index("timestamp")
            self.db.hallucination_scores.create_index([("timestamp", -1)])
            
            # Indexes for users collection
            self.db.users.create_index("email", unique=True)
            self.db.users.create_index("created_at")
            
            logger.info("MongoDB indexes created successfully")
        except Exception as e:
            print("error in creating indexes")
            logger.warning(f"Error creating indexes: {e}")
    
    def is_connected(self) -> bool:
        """Check if MongoDB connection is active"""
        if self.client is None:
            return False
        try:
            self.client.admin.command('ping')
            return True
        except Exception:
            return False
    
    # Feedback operations
    def save_feedback(self, conversation_id: str, is_helpful: bool, comment: str = "") -> bool:
        """Save user feedback"""
        if self.db is None:
            return False
        
        try:
            feedback_doc = {
                "conversation_id": conversation_id,
                "is_helpful": is_helpful,
                "comment": comment,
                "timestamp": datetime.utcnow()
            }
            self.db.feedback.insert_one(feedback_doc)
            print("feedback saved")
            return True
        except Exception as e:
            print("error saving feedback:", e)
            logger.error(f"Error saving feedback: {e}")
            return False
    
    def get_feedback_stats(self) -> Dict:
        """Get feedback statistics"""
        if self.db is None:
            return {"total": 0, "positive": 0, "helpful_rate": 0.0}
        
        try:
            total = self.db.feedback.count_documents({})
            positive = self.db.feedback.count_documents({"is_helpful": True})
            helpful_rate = (positive / total * 100) if total > 0 else 0.0
            
            return {
                "total": total,
                "positive": positive,
                "helpful_rate": round(helpful_rate, 2)
            }
        except Exception as e:
            logger.error(f"Error getting feedback stats: {e}")
            return {"total": 0, "positive": 0, "helpful_rate": 0.0}
    
    # Query metrics operations
    def save_query_metric(
        self,
        query: str,
        latency: float,
        has_answer: bool,
        sources_count: int,
        conversation_id: Optional[str] = None
    ) -> bool:
        """Save query metric"""
        if self.db is None:
            return False
        
        try:
            metric_doc = {
                "query": query,
                "latency": latency,
                "has_answer": has_answer,
                "sources_count": sources_count,
                "conversation_id": conversation_id,
                "timestamp": datetime.utcnow()
            }
            self.db.query_metrics.insert_one(metric_doc)
            return True
        except Exception as e:
            logger.error(f"Error saving query metric: {e}")
            return False
    
    def get_query_metrics(self, limit: int = 1000) -> List[Dict]:
        """Get recent query metrics"""
        if self.db is None:
            return []
        
        try:
            cursor = self.db.query_metrics.find().sort("timestamp", -1).limit(limit)
            return list(cursor)
        except Exception as e:
            logger.error(f"Error getting query metrics: {e}")
            return []
    
    def get_query_stats(self) -> Dict:
        """Get aggregated query statistics"""
        if self.db is None:
            return {
                "total_queries": 0,
                "avg_latency": 0.0,
                "top_k_hit_rate": 0.0,
                "hallucination_rate": 0.0
            }
        
        try:
            total = self.db.query_metrics.count_documents({})
            
            if total == 0:
                return {
                    "total_queries": 0,
                    "avg_latency": 0.0,
                    "top_k_hit_rate": 0.0,
                    "hallucination_rate": 0.0
                }
            
            # Calculate average latency
            pipeline = [
                {"$group": {
                    "_id": None,
                    "avg_latency": {"$avg": "$latency"}
                }}
            ]
            latency_result = list(self.db.query_metrics.aggregate(pipeline))
            avg_latency = latency_result[0]["avg_latency"] if latency_result else 0.0
            
            # Calculate top-k hit rate (queries with sources > 0)
            with_sources = self.db.query_metrics.count_documents({"sources_count": {"$gt": 0}})
            top_k_hit_rate = (with_sources / total * 100) if total > 0 else 0.0
            
            # Calculate hallucination rate (has_answer=True but sources_count=0)
            hallucination_count = self.db.query_metrics.count_documents({
                "has_answer": True,
                "sources_count": 0
            })
            hallucination_rate = (hallucination_count / total * 100) if total > 0 else 0.0
            
            return {
                "total_queries": total,
                "avg_latency": round(avg_latency, 3),
                "top_k_hit_rate": round(top_k_hit_rate, 2),
                "hallucination_rate": round(hallucination_rate, 2)
            }
        except Exception as e:
            logger.error(f"Error getting query stats: {e}")
            return {
                "total_queries": 0,
                "avg_latency": 0.0,
                "top_k_hit_rate": 0.0,
                "hallucination_rate": 0.0
            }
    
    # Hallucination scores operations
    def save_hallucination_score(
        self,
        conversation_id: str,
        query: str,
        answer: str,
        sources_count: int,
        has_answer: bool,
        hallucination_score: float,
        metadata: Optional[Dict] = None
    ) -> bool:
        """Save hallucination score for a query"""
        if self.db is None:
            return False
        
        try:
            score_doc = {
                "conversation_id": conversation_id,
                "query": query,
                "answer": answer,
                "sources_count": sources_count,
                "has_answer": has_answer,
                "hallucination_score": hallucination_score,
                "metadata": metadata or {},
                "timestamp": datetime.utcnow()
            }
            self.db.hallucination_scores.insert_one(score_doc)
            return True
        except Exception as e:
            logger.error(f"Error saving hallucination score: {e}")
            return False
    
    def get_hallucination_scores(self, limit: int = 100) -> List[Dict]:
        """Get recent hallucination scores"""
        if self.db is None:
            return []
        
        try:
            cursor = self.db.hallucination_scores.find().sort("timestamp", -1).limit(limit)
            return list(cursor)
        except Exception as e:
            logger.error(f"Error getting hallucination scores: {e}")
            return []
    
    def get_avg_hallucination_score(self) -> float:
        """Get average hallucination score"""
        if self.db is None:
            return 0.0
        
        try:
            pipeline = [
                {"$group": {
                    "_id": None,
                    "avg_score": {"$avg": "$hallucination_score"}
                }}
            ]
            result = list(self.db.hallucination_scores.aggregate(pipeline))
            return round(result[0]["avg_score"], 3) if result else 0.0
        except Exception as e:
            logger.error(f"Error getting avg hallucination score: {e}")
            return 0.0
    
    # Predictions operations
    def save_predictions(self, predictions: List[Dict]) -> bool:
        """Save prediction data"""
        if self.db is None:
            return False
        
        try:
            if not predictions:
                return True
            
            prediction_docs = []
            for pred in predictions:
                doc = {
                    "equipment_id": pred.get("equipment_id"),
                    "timestamp": datetime.utcnow(),
                    "risk_score": pred.get("risk_score", 0.0),
                    "status": pred.get("status", "normal"),
                    "time_to_failure_hours": pred.get("time_to_failure_hours"),
                    "predicted_failure_time": pred.get("predicted_failure_time"),
                    "key_indicators": pred.get("key_indicators", {}),
                    "prediction_data": pred  # Store full prediction for reference
                }
                prediction_docs.append(doc)
            
            if prediction_docs:
                self.db.predictions.insert_many(prediction_docs)
            return True
        except Exception as e:
            logger.error(f"Error saving predictions: {e}")
            return False
    
    def get_latest_predictions(self) -> List[Dict]:
        """Get latest predictions"""
        if self.db is None:
            return []
        
        try:
            # Get most recent prediction for each equipment
            pipeline = [
                {"$sort": {"timestamp": -1}},
                {"$group": {
                    "_id": "$equipment_id",
                    "latest": {"$first": "$$ROOT"}
                }},
                {"$replaceRoot": {"newRoot": "$latest"}}
            ]
            return list(self.db.predictions.aggregate(pipeline))
        except Exception as e:
            logger.error(f"Error getting latest predictions: {e}")
            return []
    
    def get_prediction_stats(self) -> Dict:
        """Get prediction statistics"""
        if self.db is None:
            return {
                "predicted_failures_24h": 0,
                "avg_failure_risk": 0.0,
                "avg_lead_time_hours": 0.0
            }
        
        try:
            latest = self.get_latest_predictions()
            if not latest:
                return {
                    "predicted_failures_24h": 0,
                    "avg_failure_risk": 0.0,
                    "avg_lead_time_hours": 0.0
                }
            
            critical = [p for p in latest if p.get("status") == "critical"]
            risks = [p.get("risk_score", 0.0) for p in latest]
            lead_times = [
                p.get("time_to_failure_hours")
                for p in latest
                if p.get("time_to_failure_hours") is not None
            ]
            
            return {
                "predicted_failures_24h": len(critical),
                "avg_failure_risk": round(sum(risks) / len(risks), 3) if risks else 0.0,
                "avg_lead_time_hours": round(sum(lead_times) / len(lead_times), 2) if lead_times else 0.0
            }
        except Exception as e:
            logger.error(f"Error getting prediction stats: {e}")
            return {
                "predicted_failures_24h": 0,
                "avg_failure_risk": 0.0,
                "avg_lead_time_hours": 0.0
            }
    
    # Issue resolution operations
    def save_issue_resolution(self, issue_time: float) -> bool:
        """Save issue resolution time (in minutes)"""
        if self.db is None:
            return False
        
        try:
            doc = {
                "resolution_time_minutes": issue_time,
                "timestamp": datetime.utcnow()
            }
            self.db.issue_resolutions.insert_one(doc)
            return True
        except Exception as e:
            logger.error(f"Error saving issue resolution: {e}")
            return False
    
    def get_mttr_stats(self, baseline_mttr: float = 120.0) -> Dict:
        """Get MTTR (Mean Time To Repair) statistics"""
        if self.db is None:
            return {"mttr_reduction": 0.0}
        
        try:
            pipeline = [
                {"$group": {
                    "_id": None,
                    "avg_resolution_time": {"$avg": "$resolution_time_minutes"}
                }}
            ]
            result = list(self.db.issue_resolutions.aggregate(pipeline))
            
            if not result:
                return {"mttr_reduction": 0.0}
            
            current_mttr = result[0]["avg_resolution_time"]
            mttr_reduction = ((baseline_mttr - current_mttr) / baseline_mttr) * 100
            
            return {"mttr_reduction": round(mttr_reduction, 2)}
        except Exception as e:
            logger.error(f"Error getting MTTR stats: {e}")
            return {"mttr_reduction": 0.0}
    
    def reset_all_data(self):
        """Reset all data (for testing/development)"""
        if self.db is None:
            return
        
        try:
            self.db.feedback.delete_many({})
            self.db.query_metrics.delete_many({})
            self.db.hallucination_scores.delete_many({})
            self.db.predictions.delete_many({})
            self.db.issue_resolutions.delete_many({})
            logger.info("All MongoDB data reset")
        except Exception as e:
            logger.error(f"Error resetting data: {e}")
    
    # User operations
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256 with salt"""
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return f"{salt}:{password_hash}"
    
    def _verify_password(self, password: str, stored_hash: str) -> bool:
        """Verify password against stored hash"""
        try:
            salt, password_hash = stored_hash.split(":")
            computed_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            return computed_hash == password_hash
        except Exception:
            return False
    
    def create_user(
        self,
        email: str,
        password: str,
        company_name: str,
        location: str,
        phone_number: str,
        role: str
    ) -> Dict:
        """Create a new user account"""
        if self.db is None:
            return {"success": False, "error": "Database not connected"}
        
        try:
            # Check if user already exists
            existing_user = self.db.users.find_one({"email": email})
            if existing_user:
                return {"success": False, "error": "User with this email already exists"}
            
            # Hash password
            password_hash = self._hash_password(password)
            
            # Create user document
            user_doc = {
                "email": email,
                "password_hash": password_hash,
                "company_name": company_name,
                "location": location,
                "phone_number": phone_number,
                "role": role,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            result = self.db.users.insert_one(user_doc)
            
            # Return user without password
            user_doc.pop("password_hash", None)
            user_doc["_id"] = str(result.inserted_id)
            
            return {"success": True, "user": user_doc}
        except DuplicateKeyError:
            return {"success": False, "error": "User with this email already exists"}
        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return {"success": False, "error": str(e)}
    
    def authenticate_user(self, email: str, password: str) -> Dict:
        """Authenticate user and return user data"""
        if self.db is None:
            return {"success": False, "error": "Database not connected"}
        
        try:
            user = self.db.users.find_one({"email": email})
            if not user:
                return {"success": False, "error": "Invalid email or password"}
            
            # Verify password
            if not self._verify_password(password, user["password_hash"]):
                return {"success": False, "error": "Invalid email or password"}
            
            # Return user without password
            user_dict = {
                "_id": str(user["_id"]),
                "email": user["email"],
                "company_name": user.get("company_name", ""),
                "location": user.get("location", ""),
                "phone_number": user.get("phone_number", ""),
                "role": user.get("role", ""),
                "created_at": user.get("created_at").isoformat() if user.get("created_at") else None
            }
            
            return {"success": True, "user": user_dict}
        except Exception as e:
            logger.error(f"Error authenticating user: {e}")
            return {"success": False, "error": str(e)}
    
    def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        if self.db is None:
            return None
        
        try:
            from bson import ObjectId
            user = self.db.users.find_one({"_id": ObjectId(user_id)})
            if user:
                user["_id"] = str(user["_id"])
                user.pop("password_hash", None)
            return user
        except Exception as e:
            logger.error(f"Error getting user: {e}")
            return None
    
    def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")

