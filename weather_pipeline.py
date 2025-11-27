"""
Weather Data Pipeline
=====================

An automated pipeline that:
1. Extracts weather data from Open-Meteo API
2. Stores historical records in SQLite database
3. Sends email alerts for severe weather conditions
4. Runs on a scheduled basis

Author: Weather Pipeline Team
Version: 1.0
"""

import os
import json
import sqlite3
import logging
import smtplib
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Optional, Tuple

import requests
from dotenv import load_dotenv
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.interval import IntervalTrigger

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('weather_pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    """Configuration class for the weather pipeline."""
    
    # Open-Meteo API
    OPEN_METEO_BASE_URL = os.getenv('OPEN_METEO_BASE_URL', 
                                     'https://api.open-meteo.com/v1/forecast')
    
    # Location settings
    LOCATION_NAME = os.getenv('LOCATION_NAME', 'Vancouver')
    LATITUDE = float(os.getenv('LATITUDE', '49.2827'))
    LONGITUDE = float(os.getenv('LONGITUDE', '-123.1207'))
    
    # Alert thresholds
    TEMP_HIGH_THRESHOLD = float(os.getenv('TEMP_HIGH_THRESHOLD', '35'))
    TEMP_LOW_THRESHOLD = float(os.getenv('TEMP_LOW_THRESHOLD', '-10'))
    WIND_SPEED_THRESHOLD = float(os.getenv('WIND_SPEED_THRESHOLD', '50'))
    PRECIPITATION_THRESHOLD = float(os.getenv('PRECIPITATION_THRESHOLD', '20'))
    
    # Email configuration
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
    SENDER_EMAIL = os.getenv('SENDER_EMAIL', '')
    SENDER_PASSWORD = os.getenv('SENDER_PASSWORD', '')
    RECIPIENT_EMAIL = os.getenv('RECIPIENT_EMAIL', '')
    
    # Database
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'weather_data.db')
    
    # Scheduling
    CHECK_INTERVAL_HOURS = int(os.getenv('CHECK_INTERVAL_HOURS', '1'))
    ALERT_COOLDOWN_HOURS = int(os.getenv('ALERT_COOLDOWN_HOURS', '3'))
    
    # API settings
    API_TIMEOUT = 30
    API_RETRY_COUNT = 3
    API_RETRY_DELAY = 5


# Weather code descriptions (WMO codes)
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail"
}

# Severe weather codes that should trigger alerts
SEVERE_WEATHER_CODES = [63, 65, 73, 75, 82, 86, 95, 96, 99]


# ============================================================================
# DATABASE MANAGEMENT
# ============================================================================

class DatabaseManager:
    """Handles all database operations."""
    
    def __init__(self, db_path: str):
        """Initialize database connection."""
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get a database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database tables if they don't exist."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create weather records table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weather_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME NOT NULL,
                location TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                temperature REAL,
                apparent_temperature REAL,
                precipitation REAL,
                rain REAL,
                snowfall REAL,
                weather_code INTEGER,
                cloud_cover INTEGER,
                wind_speed REAL,
                wind_direction REAL,
                pressure REAL,
                humidity INTEGER,
                raw_data TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes for efficient querying
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_timestamp 
            ON weather_records(timestamp)
        ''')
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_location 
            ON weather_records(location)
        ''')
        
        # Create alert history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alert_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME NOT NULL,
                location TEXT NOT NULL,
                alert_type TEXT NOT NULL,
                weather_condition TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT,
                sent_successfully BOOLEAN,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_alert_timestamp 
            ON alert_history(timestamp)
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database initialized successfully")
    
    def store_weather_record(self, weather_data: Dict, raw_data: str) -> bool:
        """Store weather record in database."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO weather_records (
                    timestamp, location, latitude, longitude,
                    temperature, apparent_temperature, precipitation,
                    rain, snowfall, weather_code, cloud_cover,
                    wind_speed, wind_direction, pressure, humidity,
                    raw_data
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                weather_data['timestamp'],
                weather_data['location'],
                weather_data['latitude'],
                weather_data['longitude'],
                weather_data.get('temperature'),
                weather_data.get('apparent_temperature'),
                weather_data.get('precipitation'),
                weather_data.get('rain'),
                weather_data.get('snowfall'),
                weather_data.get('weather_code'),
                weather_data.get('cloud_cover'),
                weather_data.get('wind_speed'),
                weather_data.get('wind_direction'),
                weather_data.get('pressure'),
                weather_data.get('humidity'),
                raw_data
            ))
            
            conn.commit()
            conn.close()
            logger.info(f"Weather record stored successfully for {weather_data['location']}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing weather record: {e}")
            return False
    
    def store_alert(self, alert_data: Dict) -> bool:
        """Store alert in database."""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO alert_history (
                    timestamp, location, alert_type, 
                    weather_condition, severity, message, 
                    sent_successfully
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                alert_data['timestamp'],
                alert_data['location'],
                alert_data['alert_type'],
                alert_data['weather_condition'],
                alert_data['severity'],
                alert_data['message'],
                alert_data['sent_successfully']
            ))
            
            conn.commit()
            conn.close()
            logger.info(f"Alert stored: {alert_data['alert_type']} for {alert_data['location']}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing alert: {e}")
            return False
    
    def get_recent_alerts(self, hours: int = 3) -> List[Dict]:
        """Get alerts from the last N hours."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        cursor.execute('''
            SELECT * FROM alert_history 
            WHERE timestamp > ? 
            ORDER BY timestamp DESC
        ''', (cutoff_time,))
        
        alerts = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return alerts
    
    def get_weather_statistics(self, days: int = 30) -> Dict:
        """Get weather statistics for the last N days."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        cursor.execute('''
            SELECT 
                COUNT(*) as record_count,
                AVG(temperature) as avg_temp,
                MAX(temperature) as max_temp,
                MIN(temperature) as min_temp,
                AVG(precipitation) as avg_precipitation,
                SUM(precipitation) as total_precipitation,
                AVG(wind_speed) as avg_wind_speed,
                MAX(wind_speed) as max_wind_speed
            FROM weather_records 
            WHERE timestamp > ?
        ''', (cutoff_date,))
        
        stats = dict(cursor.fetchone())
        conn.close()
        return stats


# ============================================================================
# WEATHER DATA EXTRACTION
# ============================================================================

class WeatherDataExtractor:
    """Handles weather data extraction from Open-Meteo API."""
    
    def __init__(self, config: Config):
        """Initialize extractor with configuration."""
        self.config = config
    
    def fetch_current_weather(self) -> Optional[Dict]:
        """
        Fetch current weather data from Open-Meteo API.
        
        Returns:
            Dict containing weather data or None if failed
        """
        try:
            params = {
                'latitude': self.config.LATITUDE,
                'longitude': self.config.LONGITUDE,
                'current': [
                    'temperature_2m',
                    'apparent_temperature',
                    'precipitation',
                    'rain',
                    'snowfall',
                    'weather_code',
                    'cloud_cover',
                    'wind_speed_10m',
                    'wind_direction_10m',
                    'pressure_msl',
                    'relative_humidity_2m'
                ],
                'timezone': 'auto'
            }
            
            logger.info(f"Fetching weather data for {self.config.LOCATION_NAME}")
            response = requests.get(
                self.config.OPEN_METEO_BASE_URL,
                params=params,
                timeout=self.config.API_TIMEOUT
            )
            response.raise_for_status()
            
            data = response.json()
            
            # Parse the response
            current = data.get('current', {})
            
            weather_data = {
                'timestamp': datetime.now().isoformat(),
                'location': self.config.LOCATION_NAME,
                'latitude': self.config.LATITUDE,
                'longitude': self.config.LONGITUDE,
                'temperature': current.get('temperature_2m'),
                'apparent_temperature': current.get('apparent_temperature'),
                'precipitation': current.get('precipitation'),
                'rain': current.get('rain'),
                'snowfall': current.get('snowfall'),
                'weather_code': current.get('weather_code'),
                'cloud_cover': current.get('cloud_cover'),
                'wind_speed': current.get('wind_speed_10m'),
                'wind_direction': current.get('wind_direction_10m'),
                'pressure': current.get('pressure_msl'),
                'humidity': current.get('relative_humidity_2m')
            }
            
            logger.info(f"Successfully fetched weather data: {weather_data['temperature']}°C")
            return weather_data, json.dumps(data)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching weather data: {e}")
            return None, None
        except Exception as e:
            logger.error(f"Unexpected error in weather fetch: {e}")
            return None, None


# ============================================================================
# ALERT SYSTEM
# ============================================================================

class AlertSystem:
    """Handles weather condition evaluation and email alerts."""
    
    def __init__(self, config: Config):
        """Initialize alert system with configuration."""
        self.config = config
    
    def evaluate_conditions(self, weather_data: Dict) -> List[Dict]:
        """
        Evaluate weather conditions and generate alerts if needed.
        
        Args:
            weather_data: Dictionary containing weather information
            
        Returns:
            List of alert dictionaries
        """
        alerts = []
        
        # Check high temperature
        if weather_data.get('temperature') and \
           weather_data['temperature'] > self.config.TEMP_HIGH_THRESHOLD:
            alerts.append({
                'type': 'HIGH_TEMPERATURE',
                'severity': 'WARNING',
                'condition': f"{weather_data['temperature']}°C",
                'message': f"High temperature alert: {weather_data['temperature']}°C " \
                          f"(threshold: {self.config.TEMP_HIGH_THRESHOLD}°C)"
            })
        
        # Check low temperature
        if weather_data.get('temperature') and \
           weather_data['temperature'] < self.config.TEMP_LOW_THRESHOLD:
            alerts.append({
                'type': 'LOW_TEMPERATURE',
                'severity': 'WARNING',
                'condition': f"{weather_data['temperature']}°C",
                'message': f"Low temperature alert: {weather_data['temperature']}°C " \
                          f"(threshold: {self.config.TEMP_LOW_THRESHOLD}°C)"
            })
        
        # Check high wind speed
        if weather_data.get('wind_speed') and \
           weather_data['wind_speed'] > self.config.WIND_SPEED_THRESHOLD:
            alerts.append({
                'type': 'HIGH_WIND',
                'severity': 'WARNING',
                'condition': f"{weather_data['wind_speed']} km/h",
                'message': f"High wind alert: {weather_data['wind_speed']} km/h " \
                          f"(threshold: {self.config.WIND_SPEED_THRESHOLD} km/h)"
            })
        
        # Check heavy precipitation
        if weather_data.get('precipitation') and \
           weather_data['precipitation'] > self.config.PRECIPITATION_THRESHOLD:
            alerts.append({
                'type': 'HEAVY_PRECIPITATION',
                'severity': 'WARNING',
                'condition': f"{weather_data['precipitation']} mm",
                'message': f"Heavy precipitation alert: {weather_data['precipitation']} mm " \
                          f"(threshold: {self.config.PRECIPITATION_THRESHOLD} mm)"
            })
        
        # Check severe weather codes
        if weather_data.get('weather_code') and \
           weather_data['weather_code'] in SEVERE_WEATHER_CODES:
            weather_desc = WEATHER_CODES.get(weather_data['weather_code'], 'Unknown')
            alerts.append({
                'type': 'SEVERE_WEATHER',
                'severity': 'ALERT',
                'condition': weather_desc,
                'message': f"Severe weather alert: {weather_desc}"
            })
        
        return alerts
    
    def send_email_alert(self, weather_data: Dict, alerts: List[Dict]) -> bool:
        """
        Send email alert with weather information.
        
        Args:
            weather_data: Dictionary containing weather information
            alerts: List of alert dictionaries
            
        Returns:
            True if email sent successfully, False otherwise
        """
        if not self.config.SENDER_EMAIL or not self.config.RECIPIENT_EMAIL:
            logger.warning("Email credentials not configured. Skipping email alert.")
            return False
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"⚠️ Weather Alert for {weather_data['location']}"
            msg['From'] = self.config.SENDER_EMAIL
            msg['To'] = self.config.RECIPIENT_EMAIL
            
            # Create email body
            weather_code = weather_data.get('weather_code')
            weather_desc = WEATHER_CODES.get(weather_code, 'Unknown')
            
            text_body = f"""
Weather Alert for {weather_data['location']}
{'=' * 60}

Time: {weather_data['timestamp']}

ACTIVE ALERTS:
{self._format_alerts_text(alerts)}

CURRENT CONDITIONS:
- Temperature: {weather_data.get('temperature')}°C (feels like {weather_data.get('apparent_temperature')}°C)
- Weather: {weather_desc}
- Wind Speed: {weather_data.get('wind_speed')} km/h
- Precipitation: {weather_data.get('precipitation')} mm
- Humidity: {weather_data.get('humidity')}%
- Cloud Cover: {weather_data.get('cloud_cover')}%
- Pressure: {weather_data.get('pressure')} hPa

This is an automated alert from the Weather Data Pipeline.
            """
            
            html_body = f"""
            <html>
                <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <h2 style="color: #d32f2f;">⚠️ Weather Alert for {weather_data['location']}</h2>
                    <p><strong>Time:</strong> {weather_data['timestamp']}</p>
                    
                    <div style="background-color: #ffebee; padding: 15px; border-left: 4px solid #d32f2f; margin: 20px 0;">
                        <h3 style="margin-top: 0; color: #d32f2f;">Active Alerts:</h3>
                        {self._format_alerts_html(alerts)}
                    </div>
                    
                    <h3>Current Conditions:</h3>
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr style="background-color: #f5f5f5;">
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Temperature</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{weather_data.get('temperature')}°C (feels like {weather_data.get('apparent_temperature')}°C)</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Weather</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{weather_desc}</td>
                        </tr>
                        <tr style="background-color: #f5f5f5;">
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Wind Speed</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{weather_data.get('wind_speed')} km/h</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Precipitation</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{weather_data.get('precipitation')} mm</td>
                        </tr>
                        <tr style="background-color: #f5f5f5;">
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Humidity</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{weather_data.get('humidity')}%</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Cloud Cover</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{weather_data.get('cloud_cover')}%</td>
                        </tr>
                        <tr style="background-color: #f5f5f5;">
                            <td style="padding: 8px; border: 1px solid #ddd;"><strong>Pressure</strong></td>
                            <td style="padding: 8px; border: 1px solid #ddd;">{weather_data.get('pressure')} hPa</td>
                        </tr>
                    </table>
                    
                    <p style="color: #666; font-size: 12px; margin-top: 30px;">
                        This is an automated alert from the Weather Data Pipeline.
                    </p>
                </body>
            </html>
            """
            
            # Attach both plain text and HTML versions
            part1 = MIMEText(text_body, 'plain')
            part2 = MIMEText(html_body, 'html')
            msg.attach(part1)
            msg.attach(part2)
            
            # Send email
            with smtplib.SMTP(self.config.SMTP_SERVER, self.config.SMTP_PORT) as server:
                server.starttls()
                server.login(self.config.SENDER_EMAIL, self.config.SENDER_PASSWORD)
                server.send_message(msg)
            
            logger.info(f"Alert email sent successfully to {self.config.RECIPIENT_EMAIL}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email alert: {e}")
            return False
    
    def _format_alerts_text(self, alerts: List[Dict]) -> str:
        """Format alerts for plain text email."""
        return '\n'.join([f"  • [{alert['severity']}] {alert['message']}" 
                         for alert in alerts])
    
    def _format_alerts_html(self, alerts: List[Dict]) -> str:
        """Format alerts for HTML email."""
        html = '<ul style="margin: 0;">'
        for alert in alerts:
            color = '#d32f2f' if alert['severity'] == 'ALERT' else '#f57c00'
            html += f'<li style="margin: 5px 0;"><strong style="color: {color};">[{alert["severity"]}]</strong> {alert["message"]}</li>'
        html += '</ul>'
        return html


# ============================================================================
# MAIN PIPELINE
# ============================================================================

class WeatherPipeline:
    """Main weather data pipeline orchestrator."""
    
    def __init__(self):
        """Initialize pipeline components."""
        self.config = Config()
        self.db = DatabaseManager(self.config.DATABASE_PATH)
        self.extractor = WeatherDataExtractor(self.config)
        self.alert_system = AlertSystem(self.config)
    
    def run(self):
        """Execute one iteration of the pipeline."""
        logger.info("=" * 60)
        logger.info("Starting weather pipeline execution")
        logger.info("=" * 60)
        
        try:
            # Step 1: Extract weather data
            weather_data, raw_data = self.extractor.fetch_current_weather()
            
            if not weather_data:
                logger.error("Failed to fetch weather data. Skipping this iteration.")
                return
            
            # Step 2: Store weather data
            stored = self.db.store_weather_record(weather_data, raw_data)
            
            if not stored:
                logger.error("Failed to store weather data")
            
            # Step 3: Evaluate conditions and check for alerts
            alerts = self.alert_system.evaluate_conditions(weather_data)
            
            if alerts:
                logger.info(f"Found {len(alerts)} weather alerts")
                
                # Check cooldown period
                recent_alerts = self.db.get_recent_alerts(
                    hours=self.config.ALERT_COOLDOWN_HOURS
                )
                
                # Check if similar alert was sent recently
                alert_types = [a['alert_type'] for a in recent_alerts]
                new_alerts = [a for a in alerts if a['type'] not in alert_types]
                
                if new_alerts:
                    logger.info(f"Sending {len(new_alerts)} new alerts")
                    
                    # Send email alert
                    email_sent = self.alert_system.send_email_alert(
                        weather_data, new_alerts
                    )
                    
                    # Store alert records
                    for alert in new_alerts:
                        alert_data = {
                            'timestamp': weather_data['timestamp'],
                            'location': weather_data['location'],
                            'alert_type': alert['type'],
                            'weather_condition': alert['condition'],
                            'severity': alert['severity'],
                            'message': alert['message'],
                            'sent_successfully': email_sent
                        }
                        self.db.store_alert(alert_data)
                else:
                    logger.info("Similar alerts were sent recently. Skipping to prevent spam.")
            else:
                logger.info("No weather alerts detected")
            
            # Log statistics
            stats = self.db.get_weather_statistics(days=7)
            logger.info(f"7-day statistics: {stats}")
            
            logger.info("Pipeline execution completed successfully")
            
        except Exception as e:
            logger.error(f"Error in pipeline execution: {e}", exc_info=True)


# ============================================================================
# SCHEDULER
# ============================================================================

def main():
    """Main entry point for the weather pipeline."""
    logger.info("Weather Data Pipeline Starting...")
    logger.info(f"Location: {Config.LOCATION_NAME}")
    logger.info(f"Coordinates: ({Config.LATITUDE}, {Config.LONGITUDE})")
    logger.info(f"Check interval: Every {Config.CHECK_INTERVAL_HOURS} hour(s)")
    
    # Create pipeline instance
    pipeline = WeatherPipeline()
    
    # Run immediately on startup
    logger.info("Running initial pipeline execution...")
    pipeline.run()
    
    # Set up scheduler
    scheduler = BlockingScheduler()
    
    # Schedule periodic runs
    scheduler.add_job(
        pipeline.run,
        trigger=IntervalTrigger(hours=Config.CHECK_INTERVAL_HOURS),
        id='weather_pipeline_job',
        name='Weather data collection and alert check',
        replace_existing=True
    )
    
    logger.info("Scheduler started. Press Ctrl+C to exit.")
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped by user")
        scheduler.shutdown()


if __name__ == "__main__":
    main()
