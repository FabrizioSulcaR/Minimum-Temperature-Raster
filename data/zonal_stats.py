"""
Zonal Statistics Calculation for Peru Frost Risk Analysis
"""

import geopandas as gpd
import rasterio
from rasterio.mask import mask
import numpy as np
import pandas as pd
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

def calculate_zonal_statistics(raster_path, boundaries_path, scale_factor=1.0):
    """Calculate zonal statistics for temperature data."""
    print("📊 Calculating zonal statistics...")
    
    # Load boundaries
    gdf = gpd.read_file(boundaries_path)
    print(f"   - Loaded {len(gdf)} districts")
    
    # Open raster
    with rasterio.open(raster_path) as src:
        # Reproject boundaries to match raster CRS if needed
        if gdf.crs != src.crs:
            gdf = gdf.to_crs(src.crs)
            print("   - Reprojected boundaries to match raster CRS")
        
        results = []
        
        for idx, district in gdf.iterrows():
            try:
                # Mask raster with district geometry
                geometry = [district.geometry.__geo_interface__]
                masked_data, masked_transform = mask(src, geometry, crop=True, nodata=np.nan)
                
                # Handle multiband data (take mean across bands)
                if masked_data.ndim == 3:
                    # Average across all bands/years
                    district_data = np.nanmean(masked_data, axis=0)
                else:
                    district_data = masked_data[0]  # Single band
                
                # Apply scaling
                district_data = district_data * scale_factor
                
                # Remove nodata values
                valid_data = district_data[~np.isnan(district_data)]
                
                if len(valid_data) > 0:
                    stats = {
                        'name': district['NAME'],
                        'region': district['REGION'],
                        'ubigeo': district['UBIGEO'],
                        'mean': np.mean(valid_data),
                        'min': np.min(valid_data),
                        'max': np.max(valid_data),
                        'std': np.std(valid_data),
                        'median': np.median(valid_data),
                        'q25': np.percentile(valid_data, 25),
                        'q75': np.percentile(valid_data, 75),
                        'pixel_count': len(valid_data)
                    }
                    
                    # Calculate derived metrics
                    stats['temperature_range'] = stats['max'] - stats['min']
                    stats['frost_risk_index'] = calculate_frost_risk_index(
                        stats['mean'], stats['min'], stats['std']
                    )
                    stats['cold_days_potential'] = calculate_cold_days_potential(stats['mean'])
                    stats['extreme_cold_days'] = 100 if stats['min'] < -5 else 50 if stats['min'] < 0 else 20
                    stats['risk_category'] = categorize_risk(stats['frost_risk_index'])
                    
                    results.append(stats)
                    
            except Exception as e:
                print(f"⚠️ Error processing district {district.get('NAME', idx)}: {e}")
                continue
        
        return pd.DataFrame(results)

def calculate_frost_risk_index(mean_temp, min_temp, std_temp):
    """Calculate a composite frost risk index."""
    # Normalize components (lower temperatures = higher risk)
    mean_risk = max(0, (10 - mean_temp) / 10) * 40  # 40% weight
    min_risk = max(0, (5 - min_temp) / 10) * 35     # 35% weight  
    var_risk = min(std_temp / 5, 1) * 25            # 25% weight (higher variability = higher risk)
    
    return mean_risk + min_risk + var_risk

def calculate_cold_days_potential(mean_temp):
    """Estimate potential for cold days based on mean temperature."""
    if mean_temp < 0:
        return 90  # Very high potential
    elif mean_temp < 5:
        return 70  # High potential
    elif mean_temp < 10:
        return 40  # Moderate potential
    elif mean_temp < 15:
        return 15  # Low potential
    else:
        return 5   # Very low potential

def categorize_risk(frost_risk_index):
    """Categorize frost risk based on index value."""
    if frost_risk_index >= 75:
        return 'Very High'
    elif frost_risk_index >= 50:
        return 'High' 
    elif frost_risk_index >= 25:
        return 'Moderate'
    else:
        return 'Low'

def main():
    """Main zonal statistics workflow."""
    data_dir = Path(__file__).parent
    
    # Load validation report to get parameters
    validation_file = data_dir / 'data_validation_report.csv'
    if validation_file.exists():
        validation_df = pd.read_csv(validation_file)
        scale_factor = validation_df['scale_factor'].iloc[0]
        raster_path = validation_df['raster_path'].iloc[0]
        boundaries_path = validation_df['boundaries_path'].iloc[0]
    else:
        print("❌ Validation report not found")
        return
    
    # Calculate statistics
    results_df = calculate_zonal_statistics(raster_path, boundaries_path, scale_factor)
    
    if len(results_df) > 0:
        # Save results
        output_path = data_dir / 'zonal_statistics_results.csv'
        results_df.to_csv(output_path, index=False)
        print(f"✅ Zonal statistics saved to: {output_path}")
        print(f"   - Processed {len(results_df)} districts")
    else:
        print("❌ No valid zonal statistics calculated")

if __name__ == "__main__":
    main()