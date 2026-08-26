import numpy as np
from typing import List, Tuple, Optional
from app.core.exceptions import AnomalyDetectionException
from app.config import settings


class AnomalyDetection:
    """Deterministic anomaly detection algorithms."""
    
    def __init__(self, zscore_threshold: Optional[float] = None, iqr_multiplier: Optional[float] = None):
        self.zscore_threshold = zscore_threshold or settings.anomaly_zscore_threshold
        self.iqr_multiplier = iqr_multiplier or settings.anomaly_iqr_multiplier
    
    def detect_zscore_anomalies(self, values: List[float]) -> List[Tuple[int, float, float, str]]:
        """
        Detect anomalies using Z-score method.
        
        Returns: List of (index, value, zscore, severity)
        """
        if len(values) < 3:
            raise AnomalyDetectionException("Z-score detection requires at least 3 data points")
        
        values_array = np.array(values)
        mean = np.mean(values_array)
        std = np.std(values_array)
        
        if std == 0:
            raise AnomalyDetectionException("Standard deviation is zero, cannot detect anomalies")
        
        anomalies = []
        for i, value in enumerate(values):
            if value is None or np.isnan(value):
                continue
            
            zscore = abs((value - mean) / std)
            if zscore > self.zscore_threshold:
                severity = self._classify_severity(zscore, self.zscore_threshold)
                anomalies.append((i, value, zscore, severity))
        
        return anomalies
    
    def detect_iqr_anomalies(self, values: List[float]) -> List[Tuple[int, float, float, str]]:
        """
        Detect anomalies using IQR (Interquartile Range) method.
        
        Returns: List of (index, value, iqr_distance, severity)
        """
        if len(values) < 4:
            raise AnomalyDetectionException("IQR detection requires at least 4 data points")
        
        values_array = np.array(values)
        q1 = np.percentile(values_array, 25)
        q3 = np.percentile(values_array, 75)
        iqr = q3 - q1
        
        if iqr == 0:
            raise AnomalyDetectionException("IQR is zero, cannot detect anomalies")
        
        lower_bound = q1 - (self.iqr_multiplier * iqr)
        upper_bound = q3 + (self.iqr_multiplier * iqr)
        
        anomalies = []
        for i, value in enumerate(values):
            if value is None or np.isnan(value):
                continue
            
            if value < lower_bound or value > upper_bound:
                distance = max(abs(value - lower_bound), abs(value - upper_bound)) / iqr
                severity = self._classify_severity(distance, self.iqr_multiplier)
                anomalies.append((i, value, distance, severity))
        
        return anomalies
    
    def detect_rolling_average_anomalies(
        self, 
        values: List[float], 
        window_size: int = 5,
        threshold_multiplier: float = 2.0
    ) -> List[Tuple[int, float, float, str]]:
        """
        Detect anomalies using rolling average deviation.
        
        Returns: List of (index, value, deviation, severity)
        """
        if len(values) < window_size + 1:
            raise AnomalyDetectionException(f"Rolling average requires at least {window_size + 1} data points")
        
        values_array = np.array(values)
        anomalies = []
        
        for i in range(window_size, len(values)):
            window = values_array[i - window_size:i]
            rolling_mean = np.mean(window)
            rolling_std = np.std(window)
            
            if rolling_std == 0:
                continue
            
            value = values_array[i]
            if value is None or np.isnan(value):
                continue
            
            deviation = abs((value - rolling_mean) / rolling_std)
            if deviation > threshold_multiplier:
                severity = self._classify_severity(deviation, threshold_multiplier)
                anomalies.append((i, value, deviation, severity))
        
        return anomalies
    
    def _classify_severity(self, score: float, threshold: float) -> str:
        """
        Classify anomaly severity based on score.
        """
        if score >= threshold * 3:
            return "CRITICAL"
        elif score >= threshold * 2:
            return "HIGH"
        elif score >= threshold * 1.5:
            return "MEDIUM"
        else:
            return "LOW"
    
    def calculate_expected_value(self, values: List[float], method: str = "mean") -> float:
        """
        Calculate expected value using specified method.
        """
        values_array = np.array([v for v in values if v is not None and not np.isnan(v)])
        
        if len(values_array) == 0:
            raise AnomalyDetectionException("No valid values to calculate expected value")
        
        if method == "mean":
            return float(np.mean(values_array))
        elif method == "median":
            return float(np.median(values_array))
        elif method == "mode":
            from scipy import stats
            return float(stats.mode(values_array)[0])
        else:
            return float(np.mean(values_array))
    
    def calculate_deviation_percent(self, actual: float, expected: float) -> float:
        """
        Calculate percentage deviation from expected value.
        """
        if expected == 0:
            raise AnomalyDetectionException("Cannot calculate deviation: expected value is zero")
        
        return ((actual - expected) / expected) * 100
