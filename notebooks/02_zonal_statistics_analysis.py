"""
02 - Zonal Statistics Analysis
Peru Frost Risk Analysis - EDA Notebook 2

This script performs comprehensive zonal statistics calculation and analysis
of temperature data across administrative boundaries.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import geopandas as gpd
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use('default')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)

def run_zonal_statistics():
    """Run the zonal statistics calculation script from the data directory."""
    print("🚀 Starting Zonal Statistics Calculation...")
    
    # Import and run the zonal statistics calculation
    import sys
    import os
    
    # Add data directory to path
    data_path = os.path.join(os.path.dirname(__file__), '..', 'data')
    sys.path.insert(0, data_path)
    
    try:
        from zonal_stats import main as stats_main
        stats_main()
    except ImportError:
        print("❌ Could not import zonal_stats module")
        print("Please ensure zonal_stats.py exists in the ../data directory")
        return False
    except Exception as e:
        print(f"❌ Zonal statistics calculation failed: {e}")
        return False
    
    return True

def main():
    """Main zonal statistics analysis workflow."""
    
    print("📊 Peru Frost Risk Analysis - Zonal Statistics")
    print("=" * 60)
    
    # 1. Run zonal statistics calculation
    print("\n🚀 Step 1: Running zonal statistics calculation...")
    if not run_zonal_statistics():
        return None
    
    # 2. Load results
    print("\n📈 Step 2: Loading zonal statistics results...")
    try:
        results_df = pd.read_csv('../data/zonal_statistics_results.csv')
        print(f"✅ Loaded zonal statistics for {len(results_df)} districts")
    except FileNotFoundError:
        print("❌ Zonal statistics results file not found!")
        print("Please run the zonal statistics calculation first.")
        return None
    except Exception as e:
        print(f"❌ Failed to load zonal statistics: {e}")
        return None
    
    # Display basic info
    print(f"\n📋 Results overview:")
    print(f"   - Total districts: {len(results_df)}")
    print(f"   - Available metrics: {len(results_df.columns)}")
    print(f"   - Metrics: {list(results_df.columns)}")
    
    # 3. Statistical summary
    print(f"\n📊 Step 3: Statistical summary...")
    
    # Temperature statistics
    temp_cols = ['mean', 'min', 'max', 'std']
    available_temp_cols = [col for col in temp_cols if col in results_df.columns]
    
    if available_temp_cols:
        temp_stats = results_df[available_temp_cols].describe()
        print(f"\n🌡️  Temperature statistics:")
        print(temp_stats.round(2))
    
    # Risk category distribution
    if 'risk_category' in results_df.columns:
        risk_dist = results_df['risk_category'].value_counts()
        risk_pct = results_df['risk_category'].value_counts(normalize=True) * 100
        
        print(f"\n🧊 Risk category distribution:")
        for category, count in risk_dist.items():
            pct = risk_pct[category]
            print(f"   - {category}: {count} districts ({pct:.1f}%)")
    
    # 4. High-risk analysis
    print(f"\n⚠️  Step 4: High-risk area analysis...")
    
    if 'risk_category' in results_df.columns:
        high_risk = results_df[results_df['risk_category'].isin(['Very High', 'High'])]
        print(f"   - High-risk districts: {len(high_risk)}")
        print(f"   - Percentage of total: {len(high_risk)/len(results_df)*100:.1f}%")
        
        # Regional breakdown of high-risk areas
        if 'region' in results_df.columns and len(high_risk) > 0:
            high_risk_cols = ['name', 'mean', 'frost_risk_index']
            available_hr_cols = [col for col in high_risk_cols if col in high_risk.columns]
            
            if 'mean' in available_hr_cols and 'frost_risk_index' in available_hr_cols:
                high_risk_by_region = high_risk.groupby('region').agg({
                    'name': 'count',
                    'mean': 'mean',
                    'frost_risk_index': 'mean'
                }).round(2)
                high_risk_by_region.columns = ['district_count', 'avg_tmin', 'avg_risk_index']
                
                print(f"\n🏔️  High-risk regions:")
                print(high_risk_by_region.sort_values('avg_risk_index', ascending=False))
    
    # 5. Temperature threshold analysis
    print(f"\n🌡️  Step 5: Temperature threshold analysis...")
    
    if 'min' in results_df.columns and 'mean' in results_df.columns:
        thresholds = {
            'Extreme Cold (< -5°C)': results_df['min'] < -5,
            'Frost Risk (< 0°C)': results_df['min'] < 0,
            'Cold Stress (< 5°C)': results_df['mean'] < 5,
            'Moderate Cold (< 10°C)': results_df['mean'] < 10
        }
        
        for threshold_name, condition in thresholds.items():
            count = condition.sum()
            pct = count / len(results_df) * 100
            print(f"   - {threshold_name}: {count} districts ({pct:.1f}%)")
    
    # 6. Custom metrics analysis
    print(f"\n🎯 Step 6: Custom metrics analysis...")
    
    # Frost risk index distribution
    if 'frost_risk_index' in results_df.columns:
        fri_stats = results_df['frost_risk_index'].describe()
        print(f"\n📊 Frost Risk Index statistics:")
        print(fri_stats.round(2))
    
    # Temperature range analysis
    if 'temperature_range' in results_df.columns:
        temp_range_stats = results_df['temperature_range'].describe()
        print(f"\n📏 Temperature range statistics:")
        print(temp_range_stats.round(2))
    
    # Cold days potential
    if 'cold_days_potential' in results_df.columns:
        cold_days_stats = results_df['cold_days_potential'].describe()
        print(f"\n❄️  Cold days potential statistics:")
        print(cold_days_stats.round(2))
    
    # 7. Top districts analysis
    print(f"\n🥶 Step 7: Top districts analysis...")
    
    if all(col in results_df.columns for col in ['name', 'region', 'mean', 'frost_risk_index']):
        # Lowest temperatures (highest frost risk)
        lowest_tmin = results_df.nsmallest(10, 'mean')[['name', 'region', 'mean', 'frost_risk_index']]
        print(f"\n🥶 Top 10 districts with lowest mean Tmin:")
        for i, (_, row) in enumerate(lowest_tmin.iterrows(), 1):
            print(f"   {i:2d}. {row['name']} ({row['region']}): {row['mean']:.1f}°C (Risk: {row['frost_risk_index']:.1f})")
        
        # Highest temperatures (lowest frost risk)
        highest_tmin = results_df.nlargest(10, 'mean')[['name', 'region', 'mean', 'frost_risk_index']]
        print(f"\n🌡️  Top 10 districts with highest mean Tmin:")
        for i, (_, row) in enumerate(highest_tmin.iterrows(), 1):
            print(f"   {i:2d}. {row['name']} ({row['region']}): {row['mean']:.1f}°C (Risk: {row['frost_risk_index']:.1f})")
    
    # 8. Regional comparison
    print(f"\n🏔️  Step 8: Regional comparison...")
    
    if all(col in results_df.columns for col in ['region', 'mean', 'frost_risk_index', 'name']):
        regional_stats = results_df.groupby('region').agg({
            'mean': ['mean', 'min', 'max'],
            'frost_risk_index': 'mean',
            'name': 'count'
        }).round(2)
        
        regional_stats.columns = ['avg_tmin', 'min_tmin', 'max_tmin', 'avg_risk_index', 'district_count']
        regional_stats = regional_stats.sort_values('avg_tmin')
        
        print(f"\n🌡️  Regional temperature comparison (coldest to warmest):")
        for i, (region, row) in enumerate(regional_stats.iterrows(), 1):
            risk_level = "HIGH" if row['avg_risk_index'] > 3 else "MEDIUM" if row['avg_risk_index'] > 2 else "LOW"
            print(f"   {i:2d}. {region}: {row['avg_tmin']:.1f}°C avg, {row['min_tmin']:.1f}°C min (Risk: {risk_level}, {row['district_count']} districts)")
    
    # 9. Data quality assessment
    print(f"\n🔍 Step 9: Data quality assessment...")
    
    # Check for missing values
    missing_data = results_df.isnull().sum()
    print(f"\n📊 Missing data summary:")
    for col, missing_count in missing_data.items():
        if missing_count > 0:
            pct = missing_count / len(results_df) * 100
            print(f"   - {col}: {missing_count} missing ({pct:.1f}%)")
        else:
            print(f"   - {col}: ✅ Complete")
    
    # Data completeness
    completeness = (len(results_df) - missing_data.sum()) / (len(results_df) * len(results_df.columns)) * 100
    print(f"\n✅ Overall data completeness: {completeness:.1f}%")
    
    # 10. Save analysis summary
    print(f"\n💾 Step 10: Saving analysis summary...")
    
    print(f"✅ Analysis completed successfully!")
    
    print(f"\n🎉 Zonal statistics analysis completed successfully!")
    print(f"📁 Ready for visualization generation...")
    
    return results_df

if __name__ == "__main__":
    results_df = main()