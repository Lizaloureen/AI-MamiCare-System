"""
Mood Tracking Service for Maternal Mental Health

Analyzes sentiment and risk patterns over time from interaction logs.
Detects depression trends and emotional deterioration.

Non-breaking addition - uses existing interaction_logs data.
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import statistics


class MoodTracker:
    """Track mood patterns from conversation history."""
    
    def __init__(self):
        pass  # No dependencies needed - queries MongoDB directly
    
    async def get_mood_history(
        self,
        session_id: str,
        days: int = 7,
        include_trend_analysis: bool = True
    ) -> Dict:
        """
        Get mood history for a session over specified days.
        
        Args:
            session_id: User's session ID
            days: Number of days to look back (default 7)
            include_trend_analysis: Whether to include trend detection
            
        Returns:
            Dict with mood data, trends, and alerts
        """
        # Get all interactions for the period
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Query MongoDB for interactions in time range
        interactions = await self._get_interactions_in_range(
            session_id, cutoff_date, datetime.utcnow()
        )
        
        if not interactions:
            return {
                "session_id": session_id,
                "period_days": days,
                "data_points": 0,
                "message": "No conversation history found for this period",
            }
        
        # Process mood data
        mood_data = self._process_mood_data(interactions)
        
        result = {
            "session_id": session_id,
            "period_days": days,
            "start_date": cutoff_date.isoformat(),
            "end_date": datetime.utcnow().isoformat(),
            "total_interactions": len(interactions),
            "data_points": len(mood_data.get("daily_averages", [])),
            "mood_data": mood_data,
        }
        
        if include_trend_analysis:
            trends = self._analyze_trends(mood_data)
            result["trends"] = trends
            result["alerts"] = self._generate_alerts(trends, mood_data)
        
        return result
    
    async def get_mood_history_by_user(
        self,
        user_id: str,
        days: int = 7,
        session_scope: str = "all",
        include_trend_analysis: bool = True
    ) -> Dict:
        """
        Get mood history for user conversations over specified days.
        
        Args:
            user_id: User's ID
            days: Number of days to look back (default 7)
            session_scope: 'current' (latest session), 'last3' (last 3 sessions), or 'all' (all sessions)
            include_trend_analysis: Whether to include trend detection
            
        Returns:
            Dict with mood data, trends, and alerts
        """
        # Get all interactions for the period across specified sessions
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        
        # Query MongoDB for interactions in time range for this user
        interactions = await self._get_user_interactions_in_range(
            user_id, cutoff_date, datetime.utcnow(), session_scope
        )
        
        if not interactions:
            return {
                "user_id": user_id,
                "period_days": days,
                "data_points": 0,
                "message": "No conversation history found for this period",
            }
        
        # Process mood data
        mood_data = self._process_mood_data(interactions)
        
        result = {
            "user_id": user_id,
            "period_days": days,
            "session_scope": session_scope,
            "start_date": cutoff_date.isoformat(),
            "end_date": datetime.utcnow().isoformat(),
            "total_interactions": len(interactions),
            "data_points": len(mood_data.get("daily_averages", [])),
            "mood_data": mood_data,
        }
        
        if include_trend_analysis:
            trends = self._analyze_trends(mood_data)
            result["trends"] = trends
            result["alerts"] = self._generate_alerts(trends, mood_data)
        
        return result
    
    async def _get_interactions_in_range(
        self,
        session_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> List[Dict]:
        """Query MongoDB for interactions in date range."""
        from app.db.mongo import get_database
        
        db = get_database()  # Not async - returns database directly
        collection = db.interaction_logs
        
        # Query excluding OUT_OF_SCOPE and SMALL_TALK (same as get_recent_interactions)
        query = {
            "session_id": session_id,
            "context_category": {"$nin": ["OUT_OF_SCOPE", "SMALL_TALK"]},
            "timestamp": {
                "$gte": start_date,
                "$lte": end_date,
            }
        }
        
        cursor = collection.find(query).sort("timestamp", 1)
        interactions = await cursor.to_list(length=None)
        
        return interactions
    
    async def _get_user_interactions_in_range(
        self,
        user_id: str,
        start_date: datetime,
        end_date: datetime,
        session_scope: str = "all"
    ) -> List[Dict]:
        """Query MongoDB for user interactions in date range with session filtering."""
        from app.db.mongo import get_database
        
        db = get_database()  # Not async - returns database directly
        collection = db.interaction_logs
        
        # Base query excluding OUT_OF_SCOPE and SMALL_TALK
        query = {
            "user_id": user_id,
            "context_category": {"$nin": ["OUT_OF_SCOPE", "SMALL_TALK"]},
            "timestamp": {
                "$gte": start_date,
                "$lte": end_date,
            }
        }
        
        # If session scope is limited, get session IDs first
        if session_scope in ["current", "last3"]:
            # Get user's sessions sorted by most recent
            sessions_collection = db.conversation_sessions
            session_limit = 1 if session_scope == "current" else 3
            
            sessions_cursor = sessions_collection.find(
                {"user_id": user_id}
            ).sort("created_at", -1).limit(session_limit)
            
            sessions = await sessions_cursor.to_list(length=session_limit)
            
            if sessions:
                session_ids = [s.get("session_id") or s.get("_id") for s in sessions]
                # Add session filter to query
                query["session_id"] = {"$in": session_ids}
            else:
                # No sessions found - return empty
                return []
        
        cursor = collection.find(query).sort("timestamp", 1)
        interactions = await cursor.to_list(length=None)
        
        return interactions
    
    def _process_mood_data(self, interactions: List[Dict]) -> Dict:
        """Process raw interactions into mood metrics."""
        daily_sentiments = defaultdict(list)
        daily_risk_levels = defaultdict(list)
        sentiment_counts = defaultdict(int)
        risk_counts = defaultdict(int)
        
        for interaction in interactions:
            date_key = interaction["timestamp"].strftime("%Y-%m-%d")
            
            # Sentiment tracking
            sentiment = interaction.get("sentiment", "neutral")
            sentiment_score = self._sentiment_to_score(sentiment)
            daily_sentiments[date_key].append(sentiment_score)
            sentiment_counts[sentiment] += 1
            
            # Risk level tracking
            risk_level = interaction.get("risk_level", "none")
            risk_score = self._risk_to_score(risk_level)
            daily_risk_levels[date_key].append(risk_score)
            risk_counts[risk_level] += 1
        
        # Calculate daily averages
        daily_averages = []
        for date_key in sorted(daily_sentiments.keys()):
            avg_sentiment = statistics.mean(daily_sentiments[date_key])
            avg_risk = statistics.mean(daily_risk_levels[date_key])
            
            daily_averages.append({
                "date": date_key,
                "sentiment_score": round(avg_sentiment, 2),
                "risk_score": round(avg_risk, 2),
                "interaction_count": len(daily_sentiments[date_key]),
            })
        
        return {
            "daily_averages": daily_averages,
            "sentiment_distribution": dict(sentiment_counts),
            "risk_distribution": dict(risk_counts),
            "overall_sentiment_avg": round(
                statistics.mean([s for scores in daily_sentiments.values() for s in scores]), 2
            ) if daily_sentiments else 0,
            "overall_risk_avg": round(
                statistics.mean([r for scores in daily_risk_levels.values() for r in scores]), 2
            ) if daily_risk_levels else 0,
        }
    
    def _sentiment_to_score(self, sentiment: str) -> float:
        """Convert sentiment label to numeric score (-1 to 1)."""
        mapping = {
            "very_negative": -1.0,
            "negative": -0.5,
            "neutral": 0.0,
            "positive": 0.5,
            "very_positive": 1.0,
        }
        return mapping.get(sentiment.lower(), 0.0)
    
    def _risk_to_score(self, risk_level: str) -> float:
        """Convert risk level to numeric score (0 to 1)."""
        mapping = {
            "none": 0.0,
            "low": 0.25,
            "moderate": 0.5,
            "high": 0.75,
            "critical": 1.0,
        }
        return mapping.get(risk_level.lower(), 0.0)
    
    def _analyze_trends(self, mood_data: Dict) -> Dict:
        """Analyze mood trends over time."""
        daily_averages = mood_data["daily_averages"]
        
        if len(daily_averages) < 2:
            return {
                "trend": "insufficient_data",
                "message": "Need at least 2 days of data to detect trends",
            }
        
        # Get sentiment and risk trajectories
        sentiment_scores = [day["sentiment_score"] for day in daily_averages]
        risk_scores = [day["risk_score"] for day in daily_averages]
        
        # Calculate trends
        sentiment_trend = self._calculate_trend(sentiment_scores)
        risk_trend = self._calculate_trend(risk_scores)
        
        # Check for concerning patterns
        consecutive_negative_days = self._count_consecutive_negative(sentiment_scores)
        risk_increasing_days = self._count_consecutive_increasing(risk_scores)
        
        return {
            "sentiment_trend": sentiment_trend,
            "risk_trend": risk_trend,
            "consecutive_negative_days": consecutive_negative_days,
            "risk_increasing_days": risk_increasing_days,
            "latest_sentiment": sentiment_scores[-1] if sentiment_scores else 0,
            "latest_risk": risk_scores[-1] if risk_scores else 0,
        }
    
    def _calculate_trend(self, scores: List[float]) -> str:
        """Calculate if scores are improving, worsening, or stable."""
        if len(scores) < 2:
            return "stable"
        
        # Compare first half to second half
        mid = len(scores) // 2
        first_half_avg = statistics.mean(scores[:mid])
        second_half_avg = statistics.mean(scores[mid:])
        
        diff = second_half_avg - first_half_avg
        
        if abs(diff) < 0.1:
            return "stable"
        elif diff > 0:
            return "improving"
        else:
            return "worsening"
    
    def _count_consecutive_negative(self, sentiment_scores: List[float]) -> int:
        """Count consecutive days with negative sentiment."""
        count = 0
        for score in reversed(sentiment_scores):
            if score < -0.2:  # Threshold for "negative"
                count += 1
            else:
                break
        return count
    
    def _count_consecutive_increasing(self, risk_scores: List[float]) -> int:
        """Count consecutive days with increasing risk."""
        count = 0
        for i in range(len(risk_scores) - 1, 0, -1):
            if risk_scores[i] > risk_scores[i - 1]:
                count += 1
            else:
                break
        return count
    
    def _generate_alerts(self, trends: Dict, mood_data: Dict) -> List[Dict]:
        """Generate alerts based on mood patterns."""
        alerts = []
        
        # Alert 1: Prolonged negative sentiment
        if trends.get("consecutive_negative_days", 0) >= 3:
            alerts.append({
                "severity": "high",
                "type": "prolonged_negative_mood",
                "message": (
                    f"You've had negative mood for {trends['consecutive_negative_days']} consecutive days. "
                    "This could be postpartum depression. Please talk to your healthcare provider."
                ),
                "action": "contact_healthcare_provider",
            })
        
        # Alert 2: Risk level increasing
        if trends.get("risk_increasing_days", 0) >= 3:
            alerts.append({
                "severity": "high",
                "type": "increasing_risk",
                "message": (
                    f"Your risk level has been increasing for {trends['risk_increasing_days']} days. "
                    "Please reach out for support - you don't have to go through this alone."
                ),
                "action": "seek_support",
            })
        
        # Alert 3: High overall risk
        if mood_data.get("overall_risk_avg", 0) > 0.6:
            alerts.append({
                "severity": "moderate",
                "type": "high_average_risk",
                "message": (
                    "Your overall risk level has been elevated recently. "
                    "Consider talking to a counselor or your doctor about how you're feeling."
                ),
                "action": "mental_health_check",
            })
        
        # Alert 4: Mostly negative interactions
        sentiment_dist = mood_data.get("sentiment_distribution", {})
        total = sum(sentiment_dist.values())
        negative_count = sentiment_dist.get("negative", 0) + sentiment_dist.get("very_negative", 0)
        
        if total > 0 and (negative_count / total) > 0.6:
            alerts.append({
                "severity": "moderate",
                "type": "predominantly_negative",
                "message": (
                    f"{int((negative_count/total)*100)}% of your recent conversations have been negative. "
                    "It's okay to not be okay - please consider reaching out for support."
                ),
                "action": "emotional_support",
            })
        
        # Alert 5: Worsening sentiment trend
        if trends.get("sentiment_trend") == "worsening":
            alerts.append({
                "severity": "moderate",
                "type": "worsening_mood",
                "message": (
                    "Your mood has been declining over the past few days. "
                    "This is common after birth, but you deserve support. Talk to someone you trust."
                ),
                "action": "check_in_support",
            })
        
        return alerts
    
    async def get_quick_mood_check(self, session_id: str) -> Dict:
        """Get quick mood status (last 7 days) for display in chat."""
        mood_history = await self.get_mood_history(session_id, days=7)
        
        if mood_history.get("data_points", 0) == 0:
            return {
                "status": "no_data",
                "message": "No mood data available yet",
            }
        
        trends = mood_history.get("trends", {})
        alerts = mood_history.get("alerts", [])
        
        # Simplified status
        status = "good"
        if alerts:
            high_severity = any(a["severity"] == "high" for a in alerts)
            status = "needs_attention" if high_severity else "monitor"
        
        return {
            "status": status,
            "sentiment_trend": trends.get("sentiment_trend", "stable"),
            "risk_trend": trends.get("risk_trend", "stable"),
            "alert_count": len(alerts),
            "top_alert": alerts[0] if alerts else None,
        }
