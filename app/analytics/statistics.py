import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta


class Statistics:
    """Statistical analysis and trend calculations."""
    
    @staticmethod
    def calculate_moving_average(values: List[float], window_size: int = 5) -> List[float]:
        """
        Calculate moving average with specified window size.
        """
        if len(values) < window_size:
            return []
        
        moving_avg = []
        for i in range(len(values) - window_size + 1):
            window = values[i:i + window_size]
            valid_values = [v for v in window if v is not None and not np.isnan(v)]
            if valid_values:
                moving_avg.append(np.mean(valid_values))
            else:
                moving_avg.append(np.nan)
        
        return moving_avg
    
    @staticmethod
    def calculate_percent_change(current: float, previous: float) -> float:
        """
        Calculate percentage change between two values.
        """
        if previous == 0:
            return 0.0
        return ((current - previous) / previous) * 100
    
    @staticmethod
    def calculate_trend_direction(values: List[float]) -> str:
        """
        Determine trend direction: increasing, decreasing, or stable.
        """
        if len(values) < 2:
            return "stable"
        
        valid_values = [v for v in values if v is not None and not np.isnan(v)]
        if len(valid_values) < 2:
            return "stable"
        
        # Calculate linear regression slope
        x = np.arange(len(valid_values))
        y = np.array(valid_values)
        
        try:
            slope = np.polyfit(x, y, 1)[0]
            
            # Determine significance (5% threshold)
            mean_value = np.mean(valid_values)
            threshold = mean_value * 0.05
            
            if slope > threshold:
                return "increasing"
            elif slope < -threshold:
                return "decreasing"
            else:
                return "stable"
        except:
            return "stable"
    
    @staticmethod
    def calculate_aggregate_by_interval(
        data: List[Dict[str, Any]],
        value_field: str,
        timestamp_field: str = "timestamp",
        interval: str = "daily"
    ) -> List[Dict[str, Any]]:
        """
        Aggregate data by time interval (daily, weekly, monthly).
        """
        if not data:
            return []
        
        aggregated = {}
        
        for record in data:
            timestamp = record.get(timestamp_field)
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            
            if interval == "daily":
                key = timestamp.strftime("%Y-%m-%d")
            elif interval == "weekly":
                week_start = timestamp - timedelta(days=timestamp.weekday())
                key = week_start.strftime("%Y-%W")
            elif interval == "monthly":
                key = timestamp.strftime("%Y-%m")
            else:
                key = timestamp.strftime("%Y-%m-%d")
            
            if key not in aggregated:
                aggregated[key] = {
                    "period": key,
                    "sum": 0.0,
                    "count": 0,
                    "values": []
                }
            
            value = record.get(value_field)
            if value is not None and not np.isnan(value):
                aggregated[key]["sum"] += value
                aggregated[key]["count"] += 1
                aggregated[key]["values"].append(value)
        
        result = []
        for key, data in aggregated.items():
            result.append({
                "period": key,
                "value": data["sum"] / data["count"] if data["count"] > 0 else 0,
                "sum": data["sum"],
                "count": data["count"],
                "min": min(data["values"]) if data["values"] else None,
                "max": max(data["values"]) if data["values"] else None
            })
        
        return sorted(result, key=lambda x: x["period"])
    
    @staticmethod
    def calculate_baseline_comparison(
        current_values: List[float],
        baseline_values: List[float]
    ) -> Dict[str, Any]:
        """
        Compare current values against baseline values.
        """
        if not current_values or not baseline_values:
            return {}
        
        current_mean = np.mean([v for v in current_values if v is not None and not np.isnan(v)])
        baseline_mean = np.mean([v for v in baseline_values if v is not None and not np.isnan(v)])
        
        if baseline_mean == 0:
            percent_diff = 0.0
        else:
            percent_diff = ((current_mean - baseline_mean) / baseline_mean) * 100
        
        return {
            "current_mean": current_mean,
            "baseline_mean": baseline_mean,
            "absolute_difference": current_mean - baseline_mean,
            "percent_difference": percent_diff,
            "trend": "above_baseline" if current_mean > baseline_mean else "below_baseline"
        }
    
    @staticmethod
    def calculate_percentile(values: List[float], percentile: float) -> float:
        """
        Calculate value at specified percentile.
        """
        valid_values = [v for v in values if v is not None and not np.isnan(v)]
        if not valid_values:
            return 0.0
        
        return float(np.percentile(valid_values, percentile))
    
    @staticmethod
    def calculate_correlation(x_values: List[float], y_values: List[float]) -> float:
        """
        Calculate correlation coefficient between two sets of values.
        """
        if len(x_values) != len(y_values) or len(x_values) < 2:
            return 0.0
        
        valid_pairs = [(x, y) for x, y in zip(x_values, y_values) 
                      if x is not None and y is not None and not np.isnan(x) and not np.isnan(y)]
        
        if len(valid_pairs) < 2:
            return 0.0
        
        x_clean = [pair[0] for pair in valid_pairs]
        y_clean = [pair[1] for pair in valid_pairs]
        
        try:
            return float(np.corrcoef(x_clean, y_clean)[0, 1])
        except:
            return 0.0
