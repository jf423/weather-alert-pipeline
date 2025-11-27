"""
Weather Pipeline Test Script
=============================

This script tests various components of the weather pipeline
to ensure everything is configured correctly.

Usage:
    python test_setup.py
"""

import os
import sys
from datetime import datetime

try:
    from dotenv import load_dotenv
    import requests
    from weather_pipeline import (
        Config, DatabaseManager, WeatherDataExtractor, 
        AlertSystem, WEATHER_CODES
    )
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("\nPlease install required packages:")
    print("pip install -r requirements.txt")
    sys.exit(1)


class SetupTester:
    """Test weather pipeline setup and configuration."""
    
    def __init__(self):
        """Initialize tester."""
        load_dotenv()
        self.config = Config()
        self.passed = 0
        self.failed = 0
    
    def print_header(self, text: str):
        """Print section header."""
        print("\n" + "=" * 70)
        print(f"  {text}")
        print("=" * 70)
    
    def test_result(self, test_name: str, passed: bool, message: str = ""):
        """Print test result."""
        if passed:
            print(f"✅ {test_name}")
            self.passed += 1
        else:
            print(f"❌ {test_name}")
            if message:
                print(f"   → {message}")
            self.failed += 1
    
    def test_environment_variables(self):
        """Test if environment variables are set."""
        self.print_header("1. ENVIRONMENT VARIABLES")
        
        required_vars = {
            'LOCATION_NAME': self.config.LOCATION_NAME,
            'LATITUDE': self.config.LATITUDE,
            'LONGITUDE': self.config.LONGITUDE,
            'SENDER_EMAIL': self.config.SENDER_EMAIL,
            'RECIPIENT_EMAIL': self.config.RECIPIENT_EMAIL
        }
        
        for var_name, var_value in required_vars.items():
            if var_name in ['SENDER_EMAIL', 'RECIPIENT_EMAIL']:
                # Check if email is set (not empty)
                is_set = bool(var_value)
                self.test_result(
                    f"{var_name} is set",
                    is_set,
                    "Email not configured in .env file" if not is_set else ""
                )
            else:
                # Check if value is meaningful
                is_valid = bool(var_value) and str(var_value) != '0.0'
                self.test_result(
                    f"{var_name} = {var_value}",
                    is_valid,
                    "Value not set in .env file" if not is_valid else ""
                )
        
        print(f"\nAlert Thresholds:")
        print(f"  Temperature: {self.config.TEMP_LOW_THRESHOLD}°C to {self.config.TEMP_HIGH_THRESHOLD}°C")
        print(f"  Wind Speed: {self.config.WIND_SPEED_THRESHOLD} km/h")
        print(f"  Precipitation: {self.config.PRECIPITATION_THRESHOLD} mm")
    
    def test_dependencies(self):
        """Test if required packages are installed."""
        self.print_header("2. PYTHON DEPENDENCIES")
        
        packages = [
            ('requests', 'HTTP requests'),
            ('dotenv', 'Environment variables'),
            ('apscheduler', 'Task scheduling'),
            ('pandas', 'Data analysis'),
            ('sqlite3', 'Database (built-in)')
        ]
        
        for package, description in packages:
            try:
                if package == 'dotenv':
                    __import__('dotenv')
                elif package == 'apscheduler':
                    __import__('apscheduler')
                else:
                    __import__(package)
                self.test_result(f"{package} ({description})", True)
            except ImportError:
                self.test_result(f"{package} ({description})", False,
                               "Install with: pip install -r requirements.txt")
    
    def test_database_connection(self):
        """Test database connection and initialization."""
        self.print_header("3. DATABASE")
        
        try:
            db = DatabaseManager(self.config.DATABASE_PATH)
            self.test_result("Database initialized", True)
            
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Check if tables exist
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='weather_records'
            """)
            weather_table_exists = cursor.fetchone() is not None
            self.test_result("weather_records table exists", weather_table_exists)
            
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='alert_history'
            """)
            alert_table_exists = cursor.fetchone() is not None
            self.test_result("alert_history table exists", alert_table_exists)
            
            # Count records
            cursor.execute("SELECT COUNT(*) FROM weather_records")
            record_count = cursor.fetchone()[0]
            print(f"\n   Current records in database: {record_count}")
            
            cursor.execute("SELECT COUNT(*) FROM alert_history")
            alert_count = cursor.fetchone()[0]
            print(f"   Current alerts in database: {alert_count}")
            
            conn.close()
            
        except Exception as e:
            self.test_result("Database connection", False, str(e))
    
    def test_api_connection(self):
        """Test connection to Open-Meteo API."""
        self.print_header("4. OPEN-METEO API")
        
        try:
            extractor = WeatherDataExtractor(self.config)
            weather_data, raw_data = extractor.fetch_current_weather()
            
            if weather_data:
                self.test_result("API connection successful", True)
                self.test_result("Data retrieval", True)
                
                print(f"\n   Current Weather for {weather_data['location']}:")
                print(f"   Temperature: {weather_data.get('temperature')}°C")
                print(f"   Wind Speed: {weather_data.get('wind_speed')} km/h")
                print(f"   Precipitation: {weather_data.get('precipitation')} mm")
                
                weather_code = weather_data.get('weather_code')
                if weather_code in WEATHER_CODES:
                    print(f"   Condition: {WEATHER_CODES[weather_code]}")
                
            else:
                self.test_result("API connection", False, 
                               "Could not fetch weather data")
                
        except Exception as e:
            self.test_result("API connection", False, str(e))
    
    def test_alert_system(self):
        """Test alert system (without sending email)."""
        self.print_header("5. ALERT SYSTEM")
        
        try:
            alert_system = AlertSystem(self.config)
            
            # Test with mock severe weather data
            test_weather = {
                'temperature': 40,  # Above threshold
                'wind_speed': 60,   # Above threshold
                'precipitation': 25, # Above threshold
                'weather_code': 95,  # Thunderstorm
                'location': 'Test Location',
                'timestamp': datetime.now().isoformat()
            }
            
            alerts = alert_system.evaluate_conditions(test_weather)
            
            self.test_result("Alert evaluation logic", len(alerts) > 0,
                           "No alerts triggered for severe conditions" if len(alerts) == 0 else "")
            
            if alerts:
                print(f"\n   Test generated {len(alerts)} alerts:")
                for alert in alerts:
                    print(f"   • [{alert['severity']}] {alert['type']}: {alert['message']}")
            
            # Check email configuration (don't send)
            email_configured = bool(self.config.SENDER_EMAIL and 
                                   self.config.RECIPIENT_EMAIL and
                                   self.config.SENDER_PASSWORD)
            
            self.test_result("Email configuration", email_configured,
                           "Email credentials not set in .env" if not email_configured else "")
            
            if email_configured:
                print(f"\n   Email will be sent from: {self.config.SENDER_EMAIL}")
                print(f"   Alerts will go to: {self.config.RECIPIENT_EMAIL}")
                print(f"   SMTP server: {self.config.SMTP_SERVER}:{self.config.SMTP_PORT}")
            else:
                print("\n   ⚠️  Email not configured. Set credentials in .env to enable alerts.")
            
        except Exception as e:
            self.test_result("Alert system", False, str(e))
    
    def test_file_permissions(self):
        """Test file read/write permissions."""
        self.print_header("6. FILE PERMISSIONS")
        
        # Test database write
        try:
            test_db = 'test_permissions.db'
            db = DatabaseManager(test_db)
            conn = db.get_connection()
            conn.close()
            os.remove(test_db)
            self.test_result("Database write permission", True)
        except Exception as e:
            self.test_result("Database write permission", False, str(e))
        
        # Test log write
        try:
            with open('test_log.txt', 'w') as f:
                f.write('test')
            os.remove('test_log.txt')
            self.test_result("Log file write permission", True)
        except Exception as e:
            self.test_result("Log file write permission", False, str(e))
    
    def print_summary(self):
        """Print test summary."""
        self.print_header("TEST SUMMARY")
        
        total = self.passed + self.failed
        percentage = (self.passed / total * 100) if total > 0 else 0
        
        print(f"\nTests Passed: {self.passed}/{total} ({percentage:.1f}%)")
        print(f"Tests Failed: {self.failed}/{total}")
        
        if self.failed == 0:
            print("\n🎉 All tests passed! Your weather pipeline is ready to run.")
            print("\nNext steps:")
            print("1. Review your .env configuration")
            print("2. Run: python weather_pipeline.py")
            print("3. Check weather_pipeline.log for status")
        else:
            print("\n⚠️  Some tests failed. Please fix the issues above before running the pipeline.")
            print("\nCommon fixes:")
            print("1. Copy .env.example to .env and configure it")
            print("2. Install dependencies: pip install -r requirements.txt")
            print("3. Check file permissions in the directory")
        
        print("\n" + "=" * 70)


def main():
    """Run all tests."""
    print("=" * 70)
    print("  WEATHER PIPELINE SETUP TEST")
    print("  Testing configuration and dependencies...")
    print("=" * 70)
    
    tester = SetupTester()
    
    # Run all tests
    tester.test_environment_variables()
    tester.test_dependencies()
    tester.test_database_connection()
    tester.test_api_connection()
    tester.test_alert_system()
    tester.test_file_permissions()
    
    # Print summary
    tester.print_summary()


if __name__ == "__main__":
    main()
