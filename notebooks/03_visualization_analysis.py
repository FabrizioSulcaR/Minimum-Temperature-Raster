"""
03 - Visualization Analysis
Peru Frost Risk Analysis - EDA Notebook 3

This script generates comprehensive visualizations and performs
visual analysis of the frost risk data.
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

def create_distribution_analysis(results_df):
    """Create comprehensive distribution analysis."""
    
    print("📊 Creating distribution analysis...")
    
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig.suptitle('Peru Frost Risk - Distribution Analysis', fontsize=16, fontweight='bold')
    
    # 1. Mean temperature histogram
    axes[0, 0].hist(results_df['mean'], bins=20, alpha=0.7, color='skyblue', edgecolor='black')
    axes[0, 0].axvline(results_df['mean'].mean(), color='red', linestyle='--', 
                       label=f'Mean: {results_df["mean"].mean():.1f}°C')
    axes[0, 0].axvline(0, color='orange', linestyle='-', linewidth=2, label='Frost threshold (0°C)')
    axes[0, 0].set_xlabel('Mean Minimum Temperature (°C)')
    axes[0, 0].set_ylabel('Number of Districts')
    axes[0, 0].set_title('Distribution of District Mean Tmin')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # 2. KDE plot
    results_df['mean'].plot.kde(ax=axes[0, 1], color='blue', linewidth=2)
    axes[0, 1].axvline(results_df['mean'].mean(), color='red', linestyle='--',
                       label=f'Mean: {results_df["mean"].mean():.1f}°C')
    axes[0, 1].axvline(0, color='orange', linestyle='-', linewidth=2, label='Frost threshold (0°C)')
    axes[0, 1].set_xlabel('Mean Minimum Temperature (°C)')
    axes[0, 1].set_ylabel('Density')
    axes[0, 1].set_title('Kernel Density of District Mean Tmin')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # 3. Risk category distribution
    risk_counts = results_df['risk_category'].value_counts()
    colors = ['green', 'yellow', 'orange', 'red']
    bars = axes[1, 0].bar(risk_counts.index, risk_counts.values, color=colors, alpha=0.7, edgecolor='black')
    axes[1, 0].set_xlabel('Risk Category')
    axes[1, 0].set_ylabel('Number of Districts')
    axes[1, 0].set_title('Distribution of Frost Risk Categories')
    axes[1, 0].grid(True, alpha=0.3)
    
    # Add value labels
    for bar, count in zip(bars, risk_counts.values):
        axes[1, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                        f'{count}', ha='center', va='bottom', fontweight='bold')
    
    # 4. Frost risk index distribution
    axes[1, 1].hist(results_df['frost_risk_index'], bins=15, alpha=0.7, color='purple', edgecolor='black')
    axes[1, 1].axvline(results_df['frost_risk_index'].mean(), color='red', linestyle='--',
                       label=f'Mean: {results_df["frost_risk_index"].mean():.1f}')
    axes[1, 1].set_xlabel('Frost Risk Index')
    axes[1, 1].set_ylabel('Number of Districts')
    axes[1, 1].set_title('Distribution of Frost Risk Index')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('../data/plots/distribution_analysis.png', dpi=300, bbox_inches='tight')
    #plt.show()
    
    print("✅ Distribution analysis saved to: ../data/plots/distribution_analysis.png")

def create_ranking_analysis(results_df):
    """Create ranking analysis visualizations."""
    
    print("📈 Creating ranking analysis...")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 10))
    fig.suptitle('Peru Frost Risk - District Rankings', fontsize=16, fontweight='bold')
    
    # 1. Lowest temperatures (highest frost risk)
    lowest_tmin = results_df.nsmallest(15, 'mean')[['name', 'region', 'mean']]
    bars1 = ax1.barh(range(len(lowest_tmin)), lowest_tmin['mean'], 
                     color='darkblue', alpha=0.8, edgecolor='black')
    ax1.set_yticks(range(len(lowest_tmin)))
    ax1.set_yticklabels([f"{row['name']} ({row['region']})" for _, row in lowest_tmin.iterrows()])
    ax1.set_xlabel('Mean Minimum Temperature (°C)')
    ax1.set_title('Top 15 Districts with Lowest Tmin\n(Highest Frost Risk)')
    ax1.axvline(0, color='red', linestyle='--', alpha=0.8, label='Frost threshold')
    ax1.legend()
    ax1.grid(True, alpha=0.3, axis='x')
    
    # Add value labels
    for i, (_, row) in enumerate(lowest_tmin.iterrows()):
        ax1.text(row['mean'] + 0.1, i, f"{row['mean']:.1f}°C", 
                 va='center', fontweight='bold', fontsize=9)
    
    # 2. Highest temperatures (lowest frost risk)
    highest_tmin = results_df.nlargest(15, 'mean')[['name', 'region', 'mean']]
    bars2 = ax2.barh(range(len(highest_tmin)), highest_tmin['mean'], 
                     color='darkgreen', alpha=0.8, edgecolor='black')
    ax2.set_yticks(range(len(highest_tmin)))
    ax2.set_yticklabels([f"{row['name']} ({row['region']})" for _, row in highest_tmin.iterrows()])
    ax2.set_xlabel('Mean Minimum Temperature (°C)')
    ax2.set_title('Top 15 Districts with Highest Tmin\n(Lowest Frost Risk)')
    ax2.axvline(0, color='red', linestyle='--', alpha=0.8, label='Frost threshold')
    ax2.legend()
    ax2.grid(True, alpha=0.3, axis='x')
    
    # Add value labels
    for i, (_, row) in enumerate(highest_tmin.iterrows()):
        ax2.text(row['mean'] + 0.1, i, f"{row['mean']:.1f}°C", 
                 va='center', fontweight='bold', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('../data/plots/ranking_analysis.png', dpi=300, bbox_inches='tight')
    #plt.show()
    
    print("✅ Ranking analysis saved to: ../data/plots/ranking_analysis.png")

def create_regional_analysis(results_df):
    """Create regional analysis visualizations."""
    
    print("🏔️ Creating regional analysis...")
    
    # Regional statistics
    regional_stats = results_df.groupby('region').agg({
        'mean': 'mean',
        'min': 'min',
        'frost_risk_index': 'mean',
        'name': 'count'
    }).round(2)
    regional_stats.columns = ['avg_tmin', 'min_tmin', 'avg_risk_index', 'district_count']
    regional_stats = regional_stats.sort_values('avg_tmin')
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
    fig.suptitle('Peru Frost Risk - Regional Analysis', fontsize=16, fontweight='bold')
    
    # 1. Average temperature by region
    colors = plt.cm.RdYlBu_r(regional_stats['avg_tmin'] / regional_stats['avg_tmin'].max())
    bars = ax1.bar(range(len(regional_stats)), regional_stats['avg_tmin'], 
                   color=colors, alpha=0.8, edgecolor='black')
    ax1.set_xticks(range(len(regional_stats)))
    ax1.set_xticklabels(regional_stats.index, rotation=45, ha='right')
    ax1.axhline(0, color='red', linestyle='--', alpha=0.8, label='Frost threshold')
    ax1.set_xlabel('Region')
    ax1.set_ylabel('Average Minimum Temperature (°C)')
    ax1.set_title('Average Minimum Temperature by Region')
    ax1.legend()
    ax1.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for i, (region, row) in enumerate(regional_stats.iterrows()):
        ax1.text(i, row['avg_tmin'] + 0.2, f"{row['avg_tmin']:.1f}°C\n({row['district_count']} districts)", 
                 ha='center', va='bottom', fontweight='bold', fontsize=9)
    
    # 2. Risk index by region
    bars2 = ax2.bar(range(len(regional_stats)), regional_stats['avg_risk_index'], 
                    color='orange', alpha=0.8, edgecolor='black')
    ax2.set_xticks(range(len(regional_stats)))
    ax2.set_xticklabels(regional_stats.index, rotation=45, ha='right')
    ax2.set_xlabel('Region')
    ax2.set_ylabel('Average Frost Risk Index')
    ax2.set_title('Average Frost Risk Index by Region')
    ax2.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for i, (region, row) in enumerate(regional_stats.iterrows()):
        ax2.text(i, row['avg_risk_index'] + 0.05, f"{row['avg_risk_index']:.1f}", 
                 ha='center', va='bottom', fontweight='bold', fontsize=9)
    
    plt.tight_layout()
    plt.savefig('../data/plots/regional_analysis.png', dpi=300, bbox_inches='tight')
    #plt.show()
    
    print("✅ Regional analysis saved to: ../data/plots/regional_analysis.png")

def create_correlation_analysis(results_df):
    """Create correlation analysis."""
    
    print("🔗 Creating correlation analysis...")
    
    # Select numeric columns for correlation
    numeric_cols = ['mean', 'min', 'max', 'std', 'frost_risk_index', 'temperature_range', 
                   'cold_days_potential', 'extreme_cold_days']
    
    # Create correlation matrix
    corr_matrix = results_df[numeric_cols].corr()
    
    # Create heatmap
    plt.figure(figsize=(12, 10))
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    sns.heatmap(corr_matrix, mask=mask, annot=True, cmap='RdYlBu_r', center=0,
                square=True, linewidths=0.5, cbar_kws={"shrink": .8})
    plt.title('Correlation Matrix - Temperature and Risk Variables', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('../data/plots/correlation_analysis.png', dpi=300, bbox_inches='tight')
    #plt.show()
    
    print("✅ Correlation analysis saved to: ../data/plots/correlation_analysis.png")

def create_simple_map_visualization(results_df):
    """Create a simple map visualization if boundaries are available."""
    
    print("🗺️ Attempting to create map visualization...")
    
    try:
        # Try to load boundaries
        boundaries_path = '../data/peru_districts.gpkg'
        if Path(boundaries_path).exists():
            boundaries = gpd.read_file(boundaries_path)
            
            # Merge with results
            map_data = boundaries.merge(results_df, left_on='NAME', right_on='name', how='inner')
            
            # Create map
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))
            fig.suptitle('Peru Frost Risk - Spatial Analysis', fontsize=16, fontweight='bold')
            
            # Temperature map
            map_data.plot(column='mean', cmap='RdYlBu_r', legend=True, ax=ax1,
                         edgecolor='black', linewidth=0.5)
            ax1.set_title('Mean Minimum Temperature by District')
            ax1.axis('off')
            
            # Risk category map
            risk_colors = {'Low': 'green', 'Medium': 'yellow', 'High': 'orange', 'Very High': 'red'}
            for risk, color in risk_colors.items():
                subset = map_data[map_data['risk_category'] == risk]
                if not subset.empty:
                    subset.plot(ax=ax2, color=color, alpha=0.7, edgecolor='black', 
                               linewidth=0.5, label=risk)
            
            ax2.set_title('Frost Risk Categories by District')
            ax2.legend()
            ax2.axis('off')
            
            plt.tight_layout()
            plt.savefig('../data/plots/spatial_analysis.png', dpi=300, bbox_inches='tight')
            #plt.show()
            
            print("✅ Spatial analysis saved to: ../data/plots/spatial_analysis.png")
        
        else:
            print("⚠️ Boundary data not found, skipping map visualization")
            
    except Exception as e:
        print(f"⚠️ Could not create map visualization: {e}")

def main():
    """Main visualization analysis function."""
    
    try:
        print("📊 Peru Frost Risk Analysis - Visualization")
        print("=" * 60)
        
        # 1. Load data
        print("🚀 Step 1: Loading zonal statistics results...")
        results_file = '../data/zonal_statistics_results.csv'
        
        if not Path(results_file).exists():
            raise FileNotFoundError("Zonal statistics results not found. Run analysis step 2 first.")
        
        results_df = pd.read_csv(results_file)
        print(f"✅ Loaded results for {len(results_df)} districts")
        
        # Create plots directory
        plots_dir = Path('../data/plots')
        plots_dir.mkdir(exist_ok=True)
        
        # 2. Generate all visualizations
        print(f"\n📊 Step 2: Generating visualizations...")
        
        # Distribution analysis
        create_distribution_analysis(results_df)
        
        # Ranking analysis
        create_ranking_analysis(results_df)
        
        # Regional analysis
        create_regional_analysis(results_df)
        
        # Correlation analysis
        create_correlation_analysis(results_df)
        
        # Simple map visualization (if possible)
        create_simple_map_visualization(results_df)
        
        # 3. Summary statistics
        print("\n📈 Step 3: Visualization summary...")
        
        # Check generated plots
        plot_files = list(plots_dir.glob('*.png'))
        print(f"✅ Generated {len(plot_files)} visualization files:")
        for plot_file in sorted(plot_files):
            print(f"   - {plot_file.name}")
        
        # Key insights
        print(f"\n🔍 Key visualization insights:")
        
        # Temperature distribution insights
        mean_temp = results_df['mean'].mean()
        below_zero = (results_df['mean'] < 0).sum()
        print(f"   - Average district temperature: {mean_temp:.1f}°C")
        print(f"   - Districts below 0°C: {below_zero} ({below_zero/len(results_df)*100:.1f}%)")
        
        # Risk distribution insights
        high_risk = results_df[results_df['risk_category'].isin(['High', 'Very High'])]
        print(f"   - High-risk districts: {len(high_risk)} ({len(high_risk)/len(results_df)*100:.1f}%)")
        
        # Regional insights
        coldest_region = results_df.groupby('region')['mean'].mean().idxmin()
        coldest_temp = results_df.groupby('region')['mean'].mean().min()
        print(f"   - Coldest region: {coldest_region} ({coldest_temp:.1f}°C)")
        
        print(f"✅ Visualization analysis completed successfully!")
        
        print(f"\n🎉 Visualization analysis completed successfully!")
        print(f"📁 Ready for policy analysis...")
        
        return results_df
        
    except FileNotFoundError as e:
        print(f"❌ Required data file not found: {e}")
        print("   Make sure zonal statistics have been calculated first.")
        return None
        
    except Exception as e:
        print(f"❌ Visualization analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    results_df = main()