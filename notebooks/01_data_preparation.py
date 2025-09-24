"""
001_data_preparation.py
Data Preparation Script for Peru Frost Risk Analysis
Downloads and prepares administrative boundaries and processes Tmin raster data.
"""

import os
import requests
import zipfile
import geopandas as gpd
import rasterio
import numpy as np
import pandas as pd
from pathlib import Path
import warnings
import unicodedata
warnings.filterwarnings('ignore')

def normalize_text(text):
    """
    Remove diacritics and convert to uppercase.
    """
    if pd.isna(text):
        return text
    # Normalize unicode characters and remove diacritics
    text = str(text)
    normalized = unicodedata.normalize('NFD', text)
    without_diacritics = ''.join(char for char in normalized if unicodedata.category(char) != 'Mn')
    return without_diacritics.upper().strip()

def load_district_boundaries(data_dir):
    """
    Load district boundaries from DISTRITOS shapefile and prepare for analysis.
    Ensures NAME/UBIGEO fields are uppercase and without diacritics.
    """
    print("📥 Loading district boundaries from DISTRITOS.shp...")
    
    districts_path = data_dir / 'DISTRITOS/DISTRITOS.shp'
    
    if not districts_path.exists():
        print(f"❌ DISTRITOS.shp not found at: {districts_path}")
        print("   Please ensure DISTRITOS shapefile is in the data/ directory")
        return None
    
    # Load the shapefile
    try:
        districts = gpd.read_file(districts_path)
        print(f"✅ Loaded {len(districts)} districts")
        print(f"   - Original columns: {list(districts.columns)}")
        
        # Rename IDDIST to UBIGEO as specified
        if 'IDDIST' in districts.columns:
            districts = districts.rename({'IDDIST': 'UBIGEO'}, axis=1)
            print("   - Renamed IDDIST to UBIGEO")
        
        # Process UBIGEO field
        if 'UBIGEO' in districts.columns:
            # Convert UBIGEO to string and then to integer as specified
            districts['UBIGEO'] = districts['UBIGEO'].astype(str).astype(int)
            print(f"   - Processed UBIGEO field: {districts['UBIGEO'].dtype}")
        else:
            print("⚠️  UBIGEO field not found, creating placeholder")
            districts['UBIGEO'] = range(1, len(districts) + 1)
        
        # Process NAME field (normalize text)
        name_candidates = ['NOMBDIST', 'DISTRITO', 'NAME', 'NOMBRE']
        name_field = None
        for candidate in name_candidates:
            if candidate in districts.columns:
                name_field = candidate
                break
        
        if name_field:
            districts['NAME'] = districts[name_field].apply(normalize_text)
            print(f"   - Created NAME field from {name_field} (normalized)")
        else:
            print("⚠️  District name field not found, creating placeholder")
            districts['NAME'] = [f"DISTRICT_{i}" for i in range(len(districts))]
        
        # Process REGION field - check for DEPARTAMEN first (most common in Peru data)
        region_candidates = ['DEPARTAMEN', 'DEPARTAMENTO', 'NOMBDEP', 'NOMBPROV', 'PROVINCIA', 'REGION']
        region_field = None
        for candidate in region_candidates:
            if candidate in districts.columns:
                region_field = candidate
                break
        
        if region_field:
            districts['REGION'] = districts[region_field].apply(normalize_text)
            print(f"   - Created REGION field from {region_field} (normalized)")
            
            # Show unique regions found
            unique_regions = districts['REGION'].unique()
            print(f"   - Found {len(unique_regions)} unique regions: {', '.join(unique_regions[:10])}{'...' if len(unique_regions) > 10 else ''}")
        else:
            print("⚠️  Region field not found, creating placeholder")
            districts['REGION'] = 'PERU'
        
        # Keep only essential columns
        essential_cols = ['NAME', 'REGION', 'UBIGEO', 'geometry']
        districts = districts[essential_cols]
        
        # Save processed boundaries
        output_path = data_dir / 'peru_districts.gpkg'
        districts.to_file(output_path, driver='GPKG')
        print(f"✅ Processed boundaries saved to: {output_path}")
        
        # Display sample data
        print("\n📋 Sample district data:")
        print(districts[['NAME', 'REGION', 'UBIGEO']].head(10))
        
        return output_path
        
    except Exception as e:
        print(f"❌ Error loading district boundaries: {e}")
        return None

def process_tmin_raster(raster_path):
    """
    Process the Tmin raster data.
    Check CRS, scaling, multiband handling, and iterate over bands.
    """
    print(f"🔍 Processing Tmin raster: {raster_path}")
    
    if not os.path.exists(raster_path):
        print(f"❌ Raster file not found: {raster_path}")
        return None
    
    # Open and inspect raster
    with rasterio.open(raster_path) as src:
        print(f"📊 Raster info:")
        print(f"   - Shape: {src.shape}")
        print(f"   - Bands: {src.count}")
        print(f"   - CRS: {src.crs}")
        print(f"   - Bounds: {src.bounds}")
        print(f"   - Data type: {src.dtypes[0]}")
        
        # Handle multiband rasters (iterate over all bands)
        band_info = []
        if src.count > 1:
            print(f"🔄 Multiband raster detected ({src.count} bands)")
            print("   - Iterating over all bands (assuming Band 1 = 2020, Band 2 = 2021, etc.)")
            
            # Iterate over all bands
            for band_idx in range(1, src.count + 1):
                print(f"   - Processing Band {band_idx}...")
                
                # Read full band for analysis
                band_data = src.read(band_idx)
                
                # Calculate statistics
                valid_data = band_data[~np.isnan(band_data)]
                if len(valid_data) > 0:
                    band_range = (np.min(valid_data), np.max(valid_data))
                    band_mean = np.mean(valid_data)
                    scaled = np.max(valid_data) > 50
                else:
                    band_range = (np.nan, np.nan)
                    band_mean = np.nan
                    scaled = False
                
                band_info.append({
                    'band': band_idx,
                    'year': 2019 + band_idx,  # Assume Band 1 = 2020, etc.
                    'range': band_range,
                    'mean': band_mean,
                    'scaled': scaled
                })
                
                print(f"     - Year {2019 + band_idx}: Range {band_range[0]:.2f} to {band_range[1]:.2f}°C, Mean: {band_mean:.2f}°C")
        else:
            # Single band raster
            print("   - Single band raster detected")
            band_data = src.read(1)
            valid_data = band_data[~np.isnan(band_data)]
            
            if len(valid_data) > 0:
                band_range = (np.min(valid_data), np.max(valid_data))
                band_mean = np.mean(valid_data)
                scaled = np.max(valid_data) > 50
            else:
                band_range = (np.nan, np.nan)
                band_mean = np.nan
                scaled = False
            
            band_info = [{
                'band': 1,
                'year': 2020,  # Default year for single band
                'range': band_range,
                'mean': band_mean,
                'scaled': scaled
            }]
            print(f"   - Range: {band_range[0]:.2f} to {band_range[1]:.2f}°C, Mean: {band_mean:.2f}°C")
        
        # Determine scaling factor based on data range
        if band_info and len(band_info) > 0:
            max_value = max([info['range'][1] for info in band_info if not np.isnan(info['range'][1])])
            scaled = max_value > 50
        else:
            scaled = False
        
        if scaled:
            print("⚠️  Data appears to be scaled (likely °C × 10 or × 100)")
            print("   - Will apply scaling factor during analysis")
            scale_factor = 0.1 if max_value < 500 else 0.01
        else:
            print("✅ Data appears to be in actual °C")
            scale_factor = 1.0
        
        return {
            'path': raster_path,
            'crs': src.crs,
            'bounds': src.bounds,
            'shape': src.shape,
            'band_count': src.count,
            'scaled': scaled,
            'scale_factor': scale_factor,
            'band_info': band_info,
            'is_multiband': src.count > 1
        }

def validate_data_compatibility(raster_info, boundaries_path):
    """
    Validate that raster and boundaries are compatible for analysis.
    """
    print("🔍 Validating data compatibility...")
    
    # Load boundaries
    gdf = gpd.read_file(boundaries_path)
    print(f"📊 Boundaries info:")
    print(f"   - CRS: {gdf.crs}")
    print(f"   - Number of features: {len(gdf)}")
    print(f"   - Columns: {list(gdf.columns)}")
    
    # Check CRS compatibility
    if gdf.crs != raster_info['crs']:
        print(f"⚠️  CRS mismatch:")
        print(f"   - Raster: {raster_info['crs']}")
        print(f"   - Boundaries: {gdf.crs}")
        print("   - Will reproject boundaries to match raster CRS during analysis")
    else:
        print("✅ CRS compatibility confirmed")
    
    # Check spatial overlap
    bounds_gdf = gdf.total_bounds
    bounds_raster = raster_info['bounds']
    
    print(f"📐 Spatial bounds:")
    print(f"   - Boundaries: {bounds_gdf}")
    print(f"   - Raster: {bounds_raster}")
    
    # Simple overlap check
    if (bounds_gdf[0] < bounds_raster[2] and bounds_gdf[2] > bounds_raster[0] and
        bounds_gdf[1] < bounds_raster[3] and bounds_gdf[3] > bounds_raster[1]):
        print("✅ Spatial overlap confirmed")
    else:
        print("⚠️  Potential spatial overlap issues detected")
        print("   - This may affect zonal statistics calculation")
    
    return True

def main():
    """
    Main data preparation workflow.
    """
    print("🚀 Starting Peru Frost Risk Data Preparation...")
    
    # Set up paths - script is in notebooks/, data files are in ../data/
    script_dir = Path(__file__).parent  # This is the notebooks/ directory
    data_dir = script_dir.parent / 'data'  # This is the data/ directory
    
    # Ensure data directory exists
    data_dir.mkdir(exist_ok=True)
    
    # Set paths to files
    raster_path = data_dir / 'tmin_raster.tif'
    
    # 1. Load and process district boundaries
    print("\n🗺️  Step 1: Loading district boundaries...")
    boundaries_path = load_district_boundaries(data_dir)
    
    if boundaries_path is None:
        print("❌ Failed to load district boundaries")
        return
    
    # 2. Process Tmin raster
    print(f"\n🌡️  Step 2: Processing temperature raster...")
    raster_info = process_tmin_raster(raster_path)
    if raster_info is None:
        print("❌ Raster processing failed")
        return
    
    # 3. Validate compatibility
    print(f"\n🔍 Step 3: Validating data compatibility...")
    validate_data_compatibility(raster_info, boundaries_path)

    # 4. Summary
    print(f"\n💾 Step 5: Data preparation summary...")
    
    print("✅ Data preparation completed!")
    print(f"📁 Data files ready:")
    print(f"   - Raster: {raster_path}")
    print(f"   - Boundaries: {boundaries_path}")
    
    return {
        'raster_path': str(raster_path),
        'boundaries_path': str(boundaries_path),
        'raster_info': raster_info
    }

if __name__ == "__main__":
    main()
