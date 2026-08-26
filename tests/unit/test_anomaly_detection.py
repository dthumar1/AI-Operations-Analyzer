import pytest
import numpy as np
from app.analytics.anomaly_detection import AnomalyDetection
from app.core.exceptions import AnomalyDetectionException


class TestAnomalyDetection:
    """Test anomaly detection algorithms."""
    
    def test_detect_zscore_anomalies_normal(self):
        """Test Z-score anomaly detection with normal data."""
        detector = AnomalyDetection(zscore_threshold=3.0)
        normal_data = [10.0, 11.0, 10.5, 9.8, 10.2, 10.7, 9.9, 10.1]
        anomalies = detector.detect_zscore_anomalies(normal_data)
        assert len(anomalies) == 0
    
    def test_detect_zscore_anomalies_with_outliers(self):
        """Test Z-score anomaly detection with outliers."""
        detector = AnomalyDetection(zscore_threshold=2.0)
        data_with_outliers = [10.0, 11.0, 10.5, 9.8, 10.2, 25.0, 9.9, 10.1]  # 25.0 is an outlier
        anomalies = detector.detect_zscore_anomalies(data_with_outliers)
        assert len(anomalies) > 0
        assert anomalies[0][1] == 25.0  # Check the outlier value
    
    def test_detect_zscore_insufficient_data(self):
        """Test Z-score detection with insufficient data."""
        detector = AnomalyDetection()
        with pytest.raises(AnomalyDetectionException):
            detector.detect_zscore_anomalies([1.0, 2.0])
    
    def test_detect_iqr_anomalies_normal(self):
        """Test IQR anomaly detection with normal data."""
        detector = AnomalyDetection(iqr_multiplier=1.5)
        normal_data = [10.0, 11.0, 10.5, 9.8, 10.2, 10.7, 9.9, 10.1, 10.3, 10.4]
        anomalies = detector.detect_iqr_anomalies(normal_data)
        assert len(anomalies) == 0
    
    def test_detect_iqr_anomalies_with_outliers(self):
        """Test IQR anomaly detection with outliers."""
        detector = AnomalyDetection(iqr_multiplier=1.5)
        data_with_outliers = [10.0, 11.0, 10.5, 9.8, 10.2, 10.7, 9.9, 10.1, 25.0, 2.0]
        anomalies = detector.detect_iqr_anomalies(data_with_outliers)
        assert len(anomalies) > 0
    
    def test_detect_iqr_insufficient_data(self):
        """Test IQR detection with insufficient data."""
        detector = AnomalyDetection()
        with pytest.raises(AnomalyDetectionException):
            detector.detect_iqr_anomalies([1.0, 2.0, 3.0])
    
    def test_detect_rolling_average_anomalies(self):
        """Test rolling average anomaly detection."""
        detector = AnomalyDetection()
        data = [10.0, 10.5, 10.2, 10.8, 10.3, 25.0, 10.1, 10.4]  # Sudden spike
        anomalies = detector.detect_rolling_average_anomalies(data, window_size=3)
        assert len(anomalies) > 0
    
    def test_classify_severity_high(self):
        """Test severity classification for high values."""
        detector = AnomalyDetection(zscore_threshold=3.0)
        severity = detector._classify_severity(9.0, 3.0)  # 3x threshold
        assert severity == "CRITICAL"
    
    def test_classify_severity_medium(self):
        """Test severity classification for medium values."""
        detector = AnomalyDetection(zscore_threshold=3.0)
        severity = detector._classify_severity(5.0, 3.0)  # ~1.67x threshold
        assert severity == "HIGH"
    
    def test_classify_severity_low(self):
        """Test severity classification for low values."""
        detector = AnomalyDetection(zscore_threshold=3.0)
        severity = detector._classify_severity(3.5, 3.0)  # Just above threshold
        assert severity == "MEDIUM"
    
    def test_calculate_expected_value_mean(self):
        """Test expected value calculation using mean."""
        detector = AnomalyDetection()
        values = [10.0, 12.0, 8.0, 14.0, 6.0]
        expected = detector.calculate_expected_value(values, method="mean")
        assert expected == 10.0
    
    def test_calculate_expected_value_median(self):
        """Test expected value calculation using median."""
        detector = AnomalyDetection()
        values = [10.0, 12.0, 8.0, 14.0, 6.0]
        expected = detector.calculate_expected_value(values, method="median")
        assert expected == 10.0
    
    def test_calculate_deviation_percent(self):
        """Test percentage deviation calculation."""
        detector = AnomalyDetection()
        deviation = detector.calculate_deviation_percent(110.0, 100.0)
        assert deviation == 10.0
    
    def test_calculate_deviation_percent_zero_expected(self):
        """Test percentage deviation with zero expected value."""
        detector = AnomalyDetection()
        with pytest.raises(AnomalyDetectionException):
            detector.calculate_deviation_percent(110.0, 0.0)
