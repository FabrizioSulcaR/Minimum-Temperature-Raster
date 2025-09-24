# 🧊 Peru Frost Risk Analysis

## Evidence-Based Public Policy for Climate Risk Management

A comprehensive analysis of Peru's minimum temperature (Tmin) data to identify frost risk areas and propose evidence-based public policies. This project delivers a public Streamlit app for interactive exploration of climate risks and policy recommendations.

## 📋 Project Overview

This repository contains a complete frost risk analysis system that:

- **Analyzes** minimum temperature raster data across Peru's districts
- **Calculates** comprehensive zonal statistics with 7+ metrics
- **Identifies** high-risk areas for frost and cold surges
- **Generates** evidence-based public policy recommendations
- **Provides** an interactive web application for exploration

## 🎯 Key Features

### Data Analysis
- ✅ Multiband raster support (handles different time periods)
- ✅ District-level administrative boundaries
- ✅ Comprehensive zonal statistics (mean, min, max, std, p10, p90, custom frost risk index)
- ✅ Proper CRS handling and data scaling detection

### Visualizations
- ✅ Distribution plots (histogram + KDE)
- ✅ Ranking plots (top 15 highest/lowest risk districts)
- ✅ Static choropleth maps with professional styling
- ✅ Regional analysis and risk category distributions

### Public Policy
- ✅ 3 prioritized policy measures with detailed cost-benefit analysis
- ✅ Target population and territory identification
- ✅ Specific KPIs and success metrics
- ✅ Implementation timeline and budget allocation

### Streamlit Application
- ✅ Interactive dashboard with filters and controls
- ✅ Real-time data visualization
- ✅ Downloadable results and reports
- ✅ Comprehensive policy recommendations section

## 🏗️ Project Structure

```
peru-frost-risk-app/
├── 🌐 app/                          # Streamlit web application
│   └── main.py                     # Main dashboard application
├── 📊 data/                         # Data files and analysis outputs
│   ├── tmin_raster.tif            # Temperature raster data (5 bands)
│   ├── DISTRITOS/                 # Administrative boundaries
│   ├── peru_districts.gpkg        # Processed boundaries (1,873 districts)
│   ├── zonal_statistics_results.csv # Analysis results (1,789 districts)
│   ├── POLITICAS_PUBLICAS_HELADAS_README.md # Policy recommendations
│   ├── zonal_stats.py             # Zonal statistics calculation
│   └── plots/                     # Generated visualizations (6 files)
├── 📚 notebooks/                   # EDA analysis scripts
│   ├── 00_run_all_analysis.py    # Master script (runs all analysis)
│   ├── 01_data_preparation.py     # Data preparation & validation
│   ├── 02_zonal_statistics_analysis.py # Statistical analysis
│   ├── 03_visualization_analysis.py # Visualization generation
│   ├── 04_public_policy.py        # Policy analysis & recommendations
│   └── README.md                  # Notebooks documentation
├── 📋 requirements.txt             # Python dependencies
├── 🔧 .streamlit/config.toml      # Streamlit configuration
├── 🧪 test_streamlit.py           # App testing script
└── 📖 README.md                   # This file
```

## 🛠️ Technical Requirements

### System Requirements
- Python 3.10+
- 4GB+ RAM (for raster processing)
- 2GB+ disk space

### Python Dependencies
```
streamlit>=1.28.0
geopandas>=0.14.0
rasterio>=1.3.0
rasterstats>=0.19.0
rioxarray>=0.15.0
shapely>=2.0.0
pyproj>=3.6.0
matplotlib>=3.7.0
seaborn>=0.12.0
plotly>=5.17.0
pandas>=2.0.0
numpy>=1.24.0
xarray>=2023.1.0
folium>=0.14.0
requests>=2.31.0
jupyter>=1.0.0
ipykernel>=6.25.0
```

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd peru-frost-risk-app
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Complete Analysis
```bash
cd notebooks/
python 00_run_all_analysis.py
```

This single command runs all analysis steps:
- ✅ Data preparation and validation
- ✅ Zonal statistics calculation (8 metrics)
- ✅ Visualization generation (6 plots)
- ✅ Policy analysis and recommendations

### 4. Launch Streamlit App
```bash
streamlit run app/main.py
```

The app will be available at `http://localhost:8501`

### 5. Test the Application
```bash
python test_streamlit.py
```

## 📊 Data Sources

### Required Data
1. **Minimum Temperature Raster**: `data/tmin_raster.tif`
   - GeoTIFF format
   - Single or multiband (months/years)
   - Preferably in EPSG:4326 or compatible CRS

2. **Administrative Boundaries**: `data/peru_districts.gpkg`
   - District-level boundaries (preferred)
   - Fields: NAME (uppercase, no diacritics), UBIGEO (6 digits), REGION
   - Compatible CRS (will be reprojected if needed)

### Data Preparation
The `data_prep.py` script will:
- Create sample district boundaries if real data is not available
- Process and validate the Tmin raster
- Handle multiband rasters (Band 1 = 2020, etc.)
- Detect data scaling (e.g., °C × 10) and apply corrections
- Validate spatial compatibility between raster and boundaries

## 📈 Analysis Workflow

### 1. Zonal Statistics (7+ Metrics)
- **count**: Number of valid pixels per district
- **mean**: Mean minimum temperature
- **min**: Minimum temperature (coldest point)
- **max**: Maximum temperature
- **std**: Standard deviation (temperature variability)
- **percentile_10**: 10th percentile (coldest 10% of pixels)
- **percentile_90**: 90th percentile (warmest 10% of pixels)
- **frost_risk_index**: Custom metric (1-5 scale based on temperature thresholds and variability)

### 2. Risk Categorization
- **Very High Risk**: Tmin < -5°C
- **High Risk**: -5°C ≤ Tmin < -2°C
- **Medium Risk**: -2°C ≤ Tmin < 0°C
- **Low Risk**: Tmin ≥ 0°C

### 3. Target Areas
- **High-Andean Regions**: Puno, Cusco, Ayacucho, Huancavelica, Pasco
- **Amazon Regions**: Loreto, Ucayali, Madre de Dios
- **Priority Districts**: Those with Tmin ≤ 10th percentile

## 🏛️ Public Policy Recommendations

### Policy Measure 1: Thermal Housing Improvement Program (ISUR)
- **Objective**: Reduce respiratory infections and improve thermal comfort
- **Target**: Households in districts with Tmin ≤ -2°C
- **Budget**: S/ 8,000 per household
- **KPI**: -30% ARI cases in ESSALUD/MINSA reports

### Policy Measure 2: Anti-Frost Agricultural Protection Program
- **Objective**: Protect agricultural livelihoods from frost events
- **Target**: Smallholder farmers in districts with Tmin ≤ -5°C
- **Budget**: S/ 2,500 per farming household
- **KPI**: -40% agricultural losses during frost events

### Policy Measure 3: Educational Continuity During Cold Periods
- **Objective**: Maintain school attendance during extreme cold
- **Target**: Schools in districts with frost risk
- **Budget**: S/ 50,000 per school + S/ 200 per student
- **KPI**: +15% school attendance during cold months

## 🌐 Streamlit Application

### Features
- **Interactive Dashboard**: Real-time filtering and visualization
- **Multi-tab Interface**: Overview, Map, Analysis, Data, Policy
- **Download Functionality**: CSV exports for all results
- **Policy Recommendations**: Detailed cost-benefit analysis
- **Responsive Design**: Works on desktop and mobile devices

### Navigation
1. **Overview Tab**: Key metrics and risk distribution
2. **Map Tab**: Interactive choropleth map
3. **Analysis Tab**: Distribution and ranking plots
4. **Data Tab**: Detailed results table with filtering
5. **Policy Tab**: Evidence-based recommendations

## 🚀 Deployment to Streamlit Community Cloud

### Prerequisites
1. GitHub repository with the project
2. Streamlit Community Cloud account
3. All data files committed to repository

### Deployment Steps

#### 1. Prepare Repository
```bash
# Ensure all files are committed
git add .
git commit -m "Prepare for deployment"
git push origin main
```

#### 2. Deploy to Streamlit Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click "New app"
3. Connect your GitHub repository
4. Set the following configuration:
   - **Repository**: `your-username/peru-frost-risk-app`
   - **Branch**: `main`
   - **Main file path**: `app/main.py`
   - **Python version**: `3.10`

#### 3. Environment Configuration
Create a `.streamlit/secrets.toml` file (if needed):
```toml
[general]
app_name = "Peru Frost Risk Analysis"
```

#### 4. Deploy
Click "Deploy" and wait for the build to complete.

### Deployment URL
Once deployed, your app will be available at:
```
https://your-app-name.streamlit.app
```

## 📊 Analysis Results

### Data Quality
- **Districts Analyzed**: 1,789 districts across Peru
- **Regions Covered**: 25 administrative regions
- **Data Completeness**: 100% (complete coverage)
- **Boundaries Processed**: 1,873 districts with proper regional attribution

### Risk Distribution
- **High Risk Districts**: 342 districts (19.1%)
- **Very High Risk**: 92 districts (5.1%)
- **Temperature Range**: -5.2°C to +23.0°C
- **Frost Threshold**: 241 districts below 0°C (13.5%)

### Key Findings
- **Coldest Region**: PUNO (1.1°C average, -5.2°C minimum)
- **Target Areas**: 110 districts with Tmin ≤ p10 (1.1°C)
- **High-Andean Focus**: PUNO, CUSCO, AYACUCHO, HUANCAVELICA, PASCO
- **Amazon Regions**: LORETO, UCAYALI, MADRE DE DIOS

### Policy Impact
- **Total Investment**: S/ 3,945,525,000
- **Total Beneficiaries**: 230,400 people
- **Implementation Period**: 48 months
- **Expected Health Benefits**: 40% reduction in respiratory infections
- **Expected Agricultural Benefits**: 50% reduction in crop losses

## 🔧 Troubleshooting

### Common Issues

#### 1. Data Loading Errors
```bash
# Check if data files exist
ls -la data/
# Run data preparation
python data/data_prep.py
```

#### 2. Memory Issues
```bash
# Reduce raster resolution or use subset
# Check available memory
free -h
```

#### 3. CRS Mismatch
```python
# The scripts automatically handle CRS reprojection
# Check CRS information in data_prep.py output
```

#### 4. Streamlit Deployment Issues
- Ensure all dependencies are in `requirements.txt`
- Check file paths are relative (not absolute)
- Verify data files are committed to repository

### Performance Optimization
- Use smaller raster files for testing
- Implement data caching in Streamlit
- Consider using raster tiles for large datasets

## 📚 Additional Resources

### Documentation
- [Streamlit Documentation](https://docs.streamlit.io/)
- [GeoPandas Documentation](https://geopandas.org/)
- [Rasterio Documentation](https://rasterio.readthedocs.io/)

### Data Sources
- [INEI Peru](https://www.inei.gob.pe/) - Administrative boundaries
- [SENAMHI Peru](https://www.senamhi.gob.pe/) - Meteorological data
- [WorldClim](https://www.worldclim.org/) - Climate raster data

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For questions or issues:
1. Check the troubleshooting section
2. Review the Jupyter notebook for examples
3. Open an issue in the repository

---

**🧊 Peru Frost Risk Analysis** - Evidence-based public policy for climate risk management in Peru.
