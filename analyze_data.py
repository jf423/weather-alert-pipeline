"""
Weather Data Analysis Script
=============================

This script provides various analysis functions for exploring
the collected weather data.

Usage:
    python analyze_data.py [--days 30] [--export]
"""

import argparse
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set style for plots
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


class WeatherDataAnalyzer:
    """Analyze historical weather data."""
    
    def __init__(self, db_path: str = 'weather_data.db'):
        """Initialize analyzer with database connection."""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
    
    def __del__(self):
        """Close database connection."""
        if hasattr(self, 'conn'):
            self.conn.close()
    
    def load_data(self, days: int = 30) -> pd.DataFrame:
        """
        Load weather data for the specified number of days.
        
        Args:
            days: Number of days to load (default: 30)
            
        Returns:
            DataFrame with weather data
        """
        query = f"""
            SELECT * FROM weather_records 
            WHERE timestamp > datetime('now', '-{days} days')
            ORDER BY timestamp
        """
        
        df = pd.read_sql_query(query, self.conn)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['date'] = df['timestamp'].dt.date
        df['hour'] = df['timestamp'].dt.hour
        
        return df
    
    def summary_statistics(self, df: pd.DataFrame) -> Dict:
        """
        Calculate summary statistics.
        
        Args:
            df: DataFrame with weather data
            
        Returns:
            Dictionary with summary statistics
        """
        stats = {
            'total_records': len(df),
            'date_range': f"{df['timestamp'].min()} to {df['timestamp'].max()}",
            'temperature': {
                'mean': df['temperature'].mean(),
                'std': df['temperature'].std(),
                'min': df['temperature'].min(),
                'max': df['temperature'].max(),
                'median': df['temperature'].median()
            },
            'precipitation': {
                'total': df['precipitation'].sum(),
                'mean': df['precipitation'].mean(),
                'max': df['precipitation'].max(),
                'days_with_rain': (df['precipitation'] > 0).sum()
            },
            'wind': {
                'mean_speed': df['wind_speed'].mean(),
                'max_speed': df['wind_speed'].max(),
                'median_speed': df['wind_speed'].median()
            },
            'humidity': {
                'mean': df['humidity'].mean(),
                'min': df['humidity'].min(),
                'max': df['humidity'].max()
            }
        }
        
        return stats
    
    def plot_temperature_trend(self, df: pd.DataFrame, save: bool = False):
        """Plot temperature trend over time."""
        plt.figure(figsize=(14, 6))
        
        plt.plot(df['timestamp'], df['temperature'], 
                label='Temperature', linewidth=1, alpha=0.7)
        plt.plot(df['timestamp'], df['apparent_temperature'], 
                label='Feels Like', linewidth=1, alpha=0.7, linestyle='--')
        
        plt.title('Temperature Trend', fontsize=16, fontweight='bold')
        plt.xlabel('Date')
        plt.ylabel('Temperature (°C)')
        plt.legend()
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save:
            plt.savefig('temperature_trend.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_daily_precipitation(self, df: pd.DataFrame, save: bool = False):
        """Plot daily precipitation totals."""
        daily_precip = df.groupby('date')['precipitation'].sum().reset_index()
        
        plt.figure(figsize=(14, 6))
        plt.bar(daily_precip['date'], daily_precip['precipitation'], 
                color='steelblue', alpha=0.7)
        
        plt.title('Daily Precipitation', fontsize=16, fontweight='bold')
        plt.xlabel('Date')
        plt.ylabel('Precipitation (mm)')
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save:
            plt.savefig('daily_precipitation.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_wind_distribution(self, df: pd.DataFrame, save: bool = False):
        """Plot wind speed distribution."""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Histogram
        axes[0].hist(df['wind_speed'], bins=30, color='skyblue', 
                    edgecolor='black', alpha=0.7)
        axes[0].set_title('Wind Speed Distribution', fontweight='bold')
        axes[0].set_xlabel('Wind Speed (km/h)')
        axes[0].set_ylabel('Frequency')
        axes[0].axvline(df['wind_speed'].mean(), color='red', 
                       linestyle='--', label=f"Mean: {df['wind_speed'].mean():.1f} km/h")
        axes[0].legend()
        
        # Box plot by hour
        hourly_wind = df.groupby('hour')['wind_speed'].apply(list)
        axes[1].boxplot([hourly_wind[h] for h in range(24)], 
                       labels=range(24))
        axes[1].set_title('Wind Speed by Hour of Day', fontweight='bold')
        axes[1].set_xlabel('Hour')
        axes[1].set_ylabel('Wind Speed (km/h)')
        
        plt.tight_layout()
        
        if save:
            plt.savefig('wind_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_weather_conditions(self, df: pd.DataFrame, save: bool = False):
        """Plot weather condition frequency."""
        from weather_pipeline import WEATHER_CODES
        
        # Map weather codes to descriptions
        df['weather_desc'] = df['weather_code'].map(WEATHER_CODES)
        
        # Count frequency
        weather_counts = df['weather_desc'].value_counts().head(10)
        
        plt.figure(figsize=(12, 6))
        weather_counts.plot(kind='barh', color='coral')
        
        plt.title('Top 10 Weather Conditions', fontsize=16, fontweight='bold')
        plt.xlabel('Frequency')
        plt.ylabel('Weather Condition')
        plt.tight_layout()
        
        if save:
            plt.savefig('weather_conditions.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_correlation_matrix(self, df: pd.DataFrame, save: bool = False):
        """Plot correlation matrix of weather variables."""
        # Select numeric columns
        numeric_cols = ['temperature', 'apparent_temperature', 'precipitation', 
                       'wind_speed', 'pressure', 'humidity', 'cloud_cover']
        
        corr_matrix = df[numeric_cols].corr()
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', 
                   center=0, fmt='.2f', square=True)
        
        plt.title('Weather Variables Correlation Matrix', 
                 fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save:
            plt.savefig('correlation_matrix.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def daily_summary_report(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate daily summary report."""
        daily = df.groupby('date').agg({
            'temperature': ['mean', 'min', 'max'],
            'precipitation': 'sum',
            'wind_speed': ['mean', 'max'],
            'humidity': 'mean',
            'pressure': 'mean'
        }).round(2)
        
        # Flatten column names
        daily.columns = ['_'.join(col).strip() for col in daily.columns.values]
        daily = daily.reset_index()
        
        return daily
    
    def hourly_pattern_analysis(self, df: pd.DataFrame) -> pd.DataFrame:
        """Analyze hourly patterns."""
        hourly = df.groupby('hour').agg({
            'temperature': 'mean',
            'wind_speed': 'mean',
            'humidity': 'mean',
            'precipitation': 'mean'
        }).round(2)
        
        return hourly
    
    def alert_analysis(self) -> pd.DataFrame:
        """Analyze alert history."""
        query = """
            SELECT 
                alert_type,
                severity,
                COUNT(*) as count,
                MIN(timestamp) as first_occurrence,
                MAX(timestamp) as last_occurrence
            FROM alert_history
            GROUP BY alert_type, severity
            ORDER BY count DESC
        """
        
        alerts_df = pd.read_sql_query(query, self.conn)
        return alerts_df
    
    def export_to_csv(self, df: pd.DataFrame, filename: str = None):
        """Export data to CSV file."""
        if filename is None:
            filename = f"weather_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        df.to_csv(filename, index=False)
        print(f"Data exported to {filename}")
    
    def generate_full_report(self, days: int = 30, save_plots: bool = True):
        """Generate comprehensive analysis report."""
        print("=" * 70)
        print(f"WEATHER DATA ANALYSIS REPORT")
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)
        print()
        
        # Load data
        print(f"Loading data for the last {days} days...")
        df = self.load_data(days)
        
        if len(df) == 0:
            print("No data available for analysis.")
            return
        
        # Summary statistics
        print("\n" + "=" * 70)
        print("SUMMARY STATISTICS")
        print("=" * 70)
        
        stats = self.summary_statistics(df)
        
        print(f"\nTotal Records: {stats['total_records']}")
        print(f"Date Range: {stats['date_range']}")
        
        print("\nTemperature:")
        print(f"  Mean: {stats['temperature']['mean']:.2f}°C")
        print(f"  Std Dev: {stats['temperature']['std']:.2f}°C")
        print(f"  Min: {stats['temperature']['min']:.2f}°C")
        print(f"  Max: {stats['temperature']['max']:.2f}°C")
        print(f"  Median: {stats['temperature']['median']:.2f}°C")
        
        print("\nPrecipitation:")
        print(f"  Total: {stats['precipitation']['total']:.2f} mm")
        print(f"  Mean: {stats['precipitation']['mean']:.2f} mm")
        print(f"  Max (single reading): {stats['precipitation']['max']:.2f} mm")
        print(f"  Days with precipitation: {stats['precipitation']['days_with_rain']}")
        
        print("\nWind:")
        print(f"  Mean Speed: {stats['wind']['mean_speed']:.2f} km/h")
        print(f"  Max Speed: {stats['wind']['max_speed']:.2f} km/h")
        print(f"  Median Speed: {stats['wind']['median_speed']:.2f} km/h")
        
        print("\nHumidity:")
        print(f"  Mean: {stats['humidity']['mean']:.2f}%")
        print(f"  Min: {stats['humidity']['min']:.0f}%")
        print(f"  Max: {stats['humidity']['max']:.0f}%")
        
        # Daily summary
        print("\n" + "=" * 70)
        print("DAILY SUMMARY (Last 7 Days)")
        print("=" * 70)
        daily = self.daily_summary_report(df)
        print(daily.tail(7).to_string(index=False))
        
        # Alert analysis
        print("\n" + "=" * 70)
        print("ALERT HISTORY")
        print("=" * 70)
        alerts = self.alert_analysis()
        if len(alerts) > 0:
            print(alerts.to_string(index=False))
        else:
            print("No alerts recorded.")
        
        # Generate plots
        print("\n" + "=" * 70)
        print("GENERATING VISUALIZATIONS")
        print("=" * 70)
        
        print("\n1. Temperature Trend...")
        self.plot_temperature_trend(df, save=save_plots)
        
        print("2. Daily Precipitation...")
        self.plot_daily_precipitation(df, save=save_plots)
        
        print("3. Wind Analysis...")
        self.plot_wind_distribution(df, save=save_plots)
        
        print("4. Weather Conditions...")
        self.plot_weather_conditions(df, save=save_plots)
        
        print("5. Correlation Matrix...")
        self.plot_correlation_matrix(df, save=save_plots)
        
        print("\n" + "=" * 70)
        print("REPORT COMPLETE")
        print("=" * 70)


def main():
    """Main function for command-line usage."""
    parser = argparse.ArgumentParser(description='Analyze weather data')
    parser.add_argument('--days', type=int, default=30,
                       help='Number of days to analyze (default: 30)')
    parser.add_argument('--export', action='store_true',
                       help='Export data to CSV')
    parser.add_argument('--db', type=str, default='weather_data.db',
                       help='Path to database file')
    parser.add_argument('--no-plots', action='store_true',
                       help='Skip generating plots')
    
    args = parser.parse_args()
    
    # Create analyzer
    analyzer = WeatherDataAnalyzer(args.db)
    
    # Generate report
    analyzer.generate_full_report(days=args.days, save_plots=not args.no_plots)
    
    # Export if requested
    if args.export:
        df = analyzer.load_data(args.days)
        analyzer.export_to_csv(df)


if __name__ == "__main__":
    main()
