"""
Peru Frost Risk Analysis - Streamlit App
Comprehensive dashboard for frost risk analysis and policy recommendations
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import geopandas as gpd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import base64
from io import BytesIO
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Peru Frost Risk Analysis",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .policy-card {
        background-color: #fff7e6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff7f0e;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .risk-high {
        background-color: #ffe6e6;
        border-left-color: #d62728;
    }
    .risk-medium {
        background-color: #fff2cc;
        border-left-color: #ff7f0e;
    }
    .risk-low {
        background-color: #e6ffe6;
        border-left-color: #2ca02c;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #f0f2f6;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-left: 20px;
        padding-right: 20px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1f77b4;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load all analysis data with caching."""
    try:
        # Load zonal statistics results
        results_df = pd.read_csv('data/zonal_statistics_results.csv')
        
        # Load boundaries for mapping
        boundaries_gdf = gpd.read_file('data/peru_districts.gpkg')
        
        # Merge results with boundaries
        gdf_results = boundaries_gdf.merge(
            results_df, 
            left_on='NAME', 
            right_on='name', 
            how='inner'
        )
        
        return results_df, boundaries_gdf, gdf_results
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None, None, None

@st.cache_data
def load_policy_readme():
    """Load policy recommendations README."""
    try:
        with open('data/POLITICAS_PUBLICAS_HELADAS_README.md', 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        st.error(f"Error loading policy document: {e}")
        return None

def create_download_link(df, filename, link_text):
    """Create download link for DataFrame."""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}">{link_text}</a>'
    return href

def create_plot_download_link(fig, filename):
    """Create download link for plotly figure."""
    img_bytes = fig.to_image(format="png", width=800, height=600, scale=2)
    b64 = base64.b64encode(img_bytes).decode()
    href = f'<a href="data:image/png;base64,{b64}" download="{filename}">📥 Download {filename}</a>'
    return href

def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">❄️ Peru Frost Risk Analysis</h1>', unsafe_allow_html=True)
    st.markdown("### Comprehensive Analysis of Frost Risk and Policy Recommendations")
    
    # Load data
    results_df, boundaries_gdf, gdf_results = load_data()
    
    if results_df is None:
        st.error("❌ Unable to load data. Please ensure all analysis files are present.")
        return
    
    # Simple sidebar with just essential filters
    st.sidebar.header("🔍 Quick Filters")
    
    # Simple view selector
    view_mode = st.sidebar.selectbox(
        "What would you like to see?",
        options=["All Districts", "High-Risk Areas Only", "Coldest Regions"],
        index=1,  # Default to High-Risk Areas
        help="Choose your focus area"
    )
    
    # Apply simple filters based on view
    if view_mode == "All Districts":
        selected_regions = sorted(results_df['region'].unique())
        temp_range = (float(results_df['mean'].min()), float(results_df['mean'].max()))
        selected_risks = results_df['risk_category'].unique().tolist()
        
    elif view_mode == "High-Risk Areas Only":
        # Focus on high-risk areas only
        high_risk_regions = ['PUNO', 'CUSCO', 'AYACUCHO', 'HUANCAVELICA', 'PASCO']
        selected_regions = [r for r in high_risk_regions if r in results_df['region'].unique()]
        temp_range = (float(results_df['mean'].min()), 5.0)
        selected_risks = ['High', 'Very High']
        
    else:  # Coldest Regions
        # Show coldest regions
        coldest_regions = ['PUNO', 'TACNA', 'MOQUEGUA', 'AREQUIPA', 'CUSCO']
        selected_regions = [r for r in coldest_regions if r in results_df['region'].unique()]
        temp_range = (float(results_df['mean'].min()), 10.0)
        selected_risks = results_df['risk_category'].unique().tolist()
    
    # Optional: Show advanced filters if user wants more control
    if st.sidebar.checkbox("⚙️ Show Advanced Filters", value=False):
        st.sidebar.subheader("Advanced Options")
        
        # Region selection
        regions = sorted(results_df['region'].unique())
        selected_regions = st.sidebar.multiselect(
            "Select Regions:",
            options=regions,
            default=selected_regions,
            help="Choose specific regions"
        )
        
        # Temperature range
        min_temp = results_df['mean'].min()
        max_temp = results_df['mean'].max()
        temp_range = st.sidebar.slider(
            "Temperature Range (°C):",
            min_value=float(min_temp),
            max_value=float(max_temp),
            value=temp_range,
            step=1.0,
            help="Filter by temperature"
        )
        
        # Risk levels
        risk_categories = results_df['risk_category'].unique()
        selected_risks = st.sidebar.multiselect(
            "Risk Levels:",
            options=risk_categories,
            default=selected_risks,
            help="Choose risk categories"
        )
    
    # Apply filters
    filtered_df = results_df[
        (results_df['region'].isin(selected_regions)) &
        (results_df['mean'] >= temp_range[0]) &
        (results_df['mean'] <= temp_range[1]) &
        (results_df['risk_category'].isin(selected_risks))
    ]
    
    # Show current view
    st.info(f"📊 **Viewing**: {view_mode} | 📍 **{len(selected_regions)} regions** | 🌡️ **{temp_range[0]:.1f}°C to {temp_range[1]:.1f}°C**")
    
    # Simplified tabs - only 4 main sections
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Overview", 
        "🗺️ Maps", 
        "🏛️ Policy", 
        "📥 Download"
    ])
    
    with tab1:
        st.header("📊 Overview")
        
        if len(filtered_df) == 0:
            st.warning("⚠️ No districts match your current filter. Try adjusting the view in the sidebar.")
            return
        
        # Simple key metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_districts = len(filtered_df)
            st.metric(
                label="📍 Districts",
                value=f"{total_districts:,}",
                help="Number of districts in current view"
            )
        
        with col2:
            high_risk = len(filtered_df[filtered_df['risk_category'].isin(['High', 'Very High'])])
            st.metric(
                label="⚠️ High-Risk Areas",
                value=f"{high_risk:,}",
                help="Districts with high or very high frost risk"
            )
        
        with col3:
            avg_temp = filtered_df['mean'].mean() if total_districts > 0 else 0
            st.metric(
                label="🌡️ Average Temperature",
                value=f"{avg_temp:.1f}°C",
                help="Mean temperature across selected districts"
            )
        
        # Simple risk overview
        st.subheader("🧊 Risk Overview")
        
        risk_counts = filtered_df['risk_category'].value_counts()
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Simple pie chart
            fig_pie = px.pie(
                values=risk_counts.values,
                names=risk_counts.index,
                title="Risk Distribution",
                color_discrete_map={
                    'Low': '#2ca02c',
                    'Medium': '#ff7f0e', 
                    'High': '#d62728',
                    'Very High': '#8b0000'
                }
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            st.write("**Risk Breakdown:**")
            for category in ['Very High', 'High', 'Medium', 'Low']:
                if category in risk_counts:
                    count = risk_counts[category]
                    percentage = count / len(filtered_df) * 100
                    color = '🔴' if category == 'Very High' else '🟠' if category == 'High' else '🟡' if category == 'Medium' else '🟢'
                    st.write(f"{color} {category}: {count:,} ({percentage:.1f}%)")
            
            # Quick alert
            high_risk_total = risk_counts.get('Very High', 0) + risk_counts.get('High', 0)
            if high_risk_total > 0:
                st.error(f"⚠️ {high_risk_total} districts need attention!")
        
        # Top 10 coldest districts
        st.subheader("🥶 Coldest Districts")
        
        top_districts = filtered_df.nsmallest(10, 'mean')[['name', 'region', 'mean', 'risk_category']]
        top_districts = top_districts.rename(columns={
            'name': 'District',
            'region': 'Region', 
            'mean': 'Temperature (°C)',
            'risk_category': 'Risk'
        })
        top_districts['Temperature (°C)'] = top_districts['Temperature (°C)'].round(1)
        
        st.dataframe(top_districts, use_container_width=True)
        
        # Simple insights
        if len(top_districts) > 0:
            coldest = top_districts.iloc[0]
            st.info(f"🥶 **Coldest**: {coldest['District']} in {coldest['Region']} at {coldest['Temperature (°C)']}°C")
    
    with tab2:
        st.header("🗺️ Maps")
        
        if len(filtered_df) > 0 and gdf_results is not None:
            # Filter geodataframe for mapping and reduce data size
            filtered_gdf = gdf_results[gdf_results['name'].isin(filtered_df['name'])]
            
            # Reduce data size by simplifying geometries and limiting districts
            if len(filtered_gdf) > 500:
                # For large datasets, show only top 500 districts by risk
                filtered_gdf = filtered_gdf.nlargest(500, 'frost_risk_index')
                st.info(f"📊 Showing top 500 highest-risk districts (out of {len(gdf_results[gdf_results['name'].isin(filtered_df['name'])])} total)")
            
            # Map type selector
            map_type = st.selectbox(
                "Choose map view:",
                options=["Temperature Map", "Risk Level Map"],
                index=0,
                help="Select what to display on the map"
            )
            
            # Create the map with simplified data
            if map_type == "Temperature Map":
                fig_map = px.choropleth_mapbox(
                    filtered_gdf,
                    geojson=filtered_gdf.geometry,
                    locations=filtered_gdf.index,
                    color='mean',
                    color_continuous_scale='RdYlBu_r',
                    range_color=(filtered_gdf['mean'].min(), filtered_gdf['mean'].max()),
                    mapbox_style="open-street-map",
                    zoom=5,
                    center={"lat": -12, "lon": -75},
                    opacity=0.7,
                    labels={'mean': 'Temperature (°C)'},
                    title="Temperature by District"
                )
            else:  # Risk Level Map
                risk_colors = {'Low': '#2ca02c', 'Medium': '#ff7f0e', 'High': '#d62728', 'Very High': '#8b0000'}
                fig_map = px.choropleth_mapbox(
                    filtered_gdf,
                    geojson=filtered_gdf.geometry,
                    locations=filtered_gdf.index,
                    color='risk_category',
                    color_discrete_map=risk_colors,
                    mapbox_style="open-street-map",
                    zoom=5,
                    center={"lat": -12, "lon": -75},
                    opacity=0.7,
                    title="Risk Level by District"
                )
            
            fig_map.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
            
            # Use a more efficient rendering method
            try:
                st.plotly_chart(fig_map, use_container_width=True, theme="streamlit")
            except Exception as e:
                st.error(f"Map rendering error: {str(e)}")
                st.info("💡 Try selecting a smaller subset of regions in the sidebar to reduce map complexity.")
            
            # Simple regional comparison
            st.subheader("🏔️ Regional Comparison")
            
            regional_stats = filtered_df.groupby('region')['mean'].agg(['mean', 'count']).round(1)
            regional_stats.columns = ['Avg Temperature (°C)', 'Districts']
            regional_stats = regional_stats.sort_values('Avg Temperature (°C)')
            
            # Simple bar chart
            fig_bar = px.bar(
                regional_stats,
                y='Avg Temperature (°C)',
                title="Average Temperature by Region",
                color='Avg Temperature (°C)',
                color_continuous_scale='RdYlBu_r'
            )
            fig_bar.add_hline(y=0, line_dash="dash", line_color="red", 
                            annotation_text="Frost Threshold", annotation_position="right")
            fig_bar.update_xaxes(tickangle=45)
            st.plotly_chart(fig_bar, use_container_width=True)
            
            # Regional summary
            st.write("**Regional Summary:**")
            st.dataframe(regional_stats, use_container_width=True)
        
        else:
            st.warning("⚠️ No map data available. Please adjust your filters.")
    
    with tab3:
        st.header("🏛️ Policy Recommendations")
        
        # Load and display policy content
        policy_content = load_policy_readme()
        
        if policy_content:
            # Simple policy summary
            st.subheader("🎯 Key Policy Recommendations")
            
            # Policy cards
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                **🏠 Thermal Housing Program**
                - **Investment**: S/ 3.1 billion
                - **Target**: 123,500 households
                - **Goal**: 40% reduction in respiratory infections
                - **Priority**: Critical
                """)
            
            with col2:
                st.markdown("""
                **🌾 Anti-Frost Agriculture**
                - **Investment**: S/ 840 million
                - **Target**: 98,800 farming households
                - **Goal**: 50% reduction in crop losses
                - **Priority**: High
                """)
            
            st.markdown("""
            **🎓 Educational Continuity**
            - **Investment**: S/ 18 million
            - **Target**: 405 schools
            - **Goal**: 55% reduction in school absence
            - **Priority**: Medium
            """)
            
            # Budget summary
            st.subheader("💰 Investment Summary")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Investment", "S/ 3.9 billion")
            with col2:
                st.metric("Total Beneficiaries", "230,400")
            with col3:
                st.metric("Implementation", "48 months")
            
            # Show full policy document
            with st.expander("📖 View Complete Policy Analysis"):
                st.markdown(policy_content)
        else:
            st.warning("⚠️ Policy recommendations not available.")
    
    with tab4:
        st.header("📥 Download Data")
        
        st.write("Download the analysis results and data files:")
        
        # Download options
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Data Files")
            
            # Filtered results
            if len(filtered_df) > 0:
                csv = filtered_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Current View (CSV)",
                    data=csv,
                    file_name='frost_risk_analysis.csv',
                    mime='text/csv'
                )
            
            # Full results
            csv_full = results_df.to_csv(index=False)
            st.download_button(
                label="📥 Download Complete Dataset (CSV)",
                data=csv_full,
                file_name='complete_frost_risk_analysis.csv',
                mime='text/csv'
            )
        
        with col2:
            st.subheader("📋 Reports")
            
            # Policy document
            if policy_content:
                st.download_button(
                    label="📥 Download Policy Analysis (MD)",
                    data=policy_content,
                    file_name='policy_recommendations.md',
                    mime='text/markdown'
                )
            
            # Summary statistics
            if len(filtered_df) > 0:
                summary_data = {
                    'Metric': ['Districts', 'High-Risk Areas', 'Average Temperature', 'Coldest Temperature'],
                    'Value': [
                        f"{len(filtered_df):,}",
                        f"{len(filtered_df[filtered_df['risk_category'].isin(['High', 'Very High'])]):,}",
                        f"{filtered_df['mean'].mean():.1f}°C",
                        f"{filtered_df['mean'].min():.1f}°C"
                    ]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_csv = summary_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Summary (CSV)",
                    data=summary_csv,
                    file_name='analysis_summary.csv',
                    mime='text/csv'
                )
        
        # Quick stats
        if len(filtered_df) > 0:
            st.subheader("📈 Quick Statistics")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Districts", f"{len(filtered_df):,}")
            with col2:
                st.metric("High-Risk Areas", f"{len(filtered_df[filtered_df['risk_category'].isin(['High', 'Very High'])]):,}")
            with col3:
                # Fix: Use the correct filtered data for average temperature
                avg_temp = filtered_df['mean'].mean()
                st.metric("Average Temp", f"{avg_temp:.1f}°C")
            with col4:
                st.metric("Coldest Temp", f"{filtered_df['mean'].min():.1f}°C")
    
    # End of main tabs

if __name__ == "__main__":
    main()