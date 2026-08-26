import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import random


def generate_sample_operational_data(
    num_records: int = 1000,
    start_date: str = "2026-08-01",
    end_date: str = "2026-08-25",
    sites: list = None,
    departments: list = None,
    include_anomalies: bool = True
) -> pd.DataFrame:
    """
    Generate realistic sample operational data with normal patterns and anomalies.
    """
    if sites is None:
        sites = ["SITE-01", "SITE-02", "SITE-03"]
    
    if departments is None:
        departments = ["Inbound", "Outbound", "Quality", "Packing"]
    
    # Generate date range
    start = datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date)
    date_range = pd.date_range(start, end, freq='H')
    
    # Base parameters for normal operations
    base_throughput = 85.0  # units per hour
    base_error_rate = 2.0   # percent
    base_labor_hours = 8.0  # per record (8-hour shifts)
    
    data = []
    
    for i, timestamp in enumerate(date_range):
        if i >= num_records:
            break
        
        # Random site and department
        site = random.choice(sites)
        department = random.choice(departments)
        
        # Add some site-specific variation
        site_multiplier = 1.0
        if site == "SITE-01":
            site_multiplier = 1.1  # Higher performance
        elif site == "SITE-03":
            site_multiplier = 0.9  # Lower performance
        
        # Add department-specific variation
        dept_multiplier = 1.0
        if department == "Outbound":
            dept_multiplier = 1.05
        elif department == "Quality":
            dept_multiplier = 0.95
        
        # Generate normal performance with daily patterns
        hour = timestamp.hour
        time_multiplier = 1.0
        
        # Peak hours (9 AM - 4 PM)
        if 9 <= hour <= 16:
            time_multiplier = 1.2
        # Slow hours (early morning, late evening)
        elif hour < 6 or hour > 20:
            time_multiplier = 0.7
        
        # Calculate planned units
        planned_units = 1500 * site_multiplier * dept_multiplier * time_multiplier
        
        # Add some random variation
        variation = np.random.normal(0, 0.1)  # 10% standard deviation
        processed_units = planned_units * (1 + variation)
        
        # Ensure processed units is reasonable
        processed_units = max(100, min(2500, processed_units))
        
        # Calculate labor hours (typically 8-hour shifts)
        labor_hours = base_labor_hours + np.random.normal(0, 1.0)
        labor_hours = max(4.0, min(12.0, labor_hours))
        
        # Calculate errors based on volume
        base_errors = (processed_units * base_error_rate / 100)
        errors = int(max(0, base_errors + np.random.normal(0, 5)))
        
        # Calculate SLA target (typically 95%)
        sla_target = 95.0
        
        # Introduce anomalies if requested
        if include_anomalies and random.random() < 0.05:  # 5% chance of anomaly
            anomaly_type = random.choice(["throughput_drop", "error_spike", "labor_shortage"])
            
            if anomaly_type == "throughput_drop":
                processed_units *= 0.6  # 40% drop
            elif anomaly_type == "error_spike":
                errors = int(errors * 4)  # 4x error rate
            elif anomaly_type == "labor_shortage":
                labor_hours *= 0.7  # 30% labor reduction
        
        # Create record
        record = {
            "timestamp": timestamp.isoformat(),
            "site": site,
            "department": department,
            "processed_units": round(processed_units, 2),
            "planned_units": round(planned_units, 2),
            "labor_hours": round(labor_hours, 2),
            "errors": errors,
            "sla_target": sla_target
        }
        
        data.append(record)
    
    return pd.DataFrame(data)


def save_sample_data(output_path: str = "sample_data/operational_data.csv"):
    """
    Generate and save sample operational data.
    """
    import os
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Generate data with various scenarios
    print("Generating sample operational data...")
    
    # Normal operations
    normal_data = generate_sample_operational_data(
        num_records=800,
        start_date="2026-08-01",
        end_date="2026-08-20",
        include_anomalies=False
    )
    
    # Add anomaly period
    anomaly_data = generate_sample_operational_data(
        num_records=200,
        start_date="2026-08-21",
        end_date="2026-08-25",
        include_anomalies=True
    )
    
    # Combine data
    combined_data = pd.concat([normal_data, anomaly_data], ignore_index=True)
    
    # Save as CSV
    combined_data.to_csv(output_path, index=False)
    print(f"Saved {len(combined_data)} records to {output_path}")
    
    # Also save as JSON
    json_path = output_path.replace('.csv', '.json')
    combined_data.to_json(json_path, orient='records', indent=2)
    print(f"Saved {len(combined_data)} records to {json_path}")
    
    # Print statistics
    print("\nData Statistics:")
    print(f"Total records: {len(combined_data)}")
    print(f"Sites: {combined_data['site'].unique()}")
    print(f"Departments: {combined_data['department'].unique()}")
    print(f"Date range: {combined_data['timestamp'].min()} to {combined_data['timestamp'].max()}")
    print(f"Average throughput: {combined_data['processed_units'].mean() / combined_data['labor_hours'].mean():.2f} units/hour")
    print(f"Average error rate: {(combined_data['errors'].sum() / combined_data['processed_units'].sum()) * 100:.2f}%")
    
    return combined_data


if __name__ == "__main__":
    # Generate sample data
    data = save_sample_data("sample_data/operational_data.csv")
    
    print("\nSample data generation complete!")
    print("You can now upload the generated files to test the system.")
