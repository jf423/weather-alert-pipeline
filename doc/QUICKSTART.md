# Quick Start Guide

Get your weather pipeline up and running

## Prerequisites

- Python 3.9 or higher installed
- Internet connection
- Email account (Gmail recommended)

## Step 1: Installation

```bash
# 1. Navigate to project directory
cd weather-pipeline

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

## Step 2: Configuration

```bash
# 1. Copy example environment file
cp .env.example .env

# 2. Edit .env file
# On Windows: notepad .env
# On macOS: open .env
# On Linux: nano .env
```

**Minimum required configuration:**

```env
# Your location
LOCATION_NAME=Vancouver
LATITUDE=49.2827
LONGITUDE=-123.1207

# Email settings (for Gmail)
SENDER_EMAIL=your.email@gmail.com
SENDER_PASSWORD=your_app_password_here
RECIPIENT_EMAIL=alerts@youremail.com
```

### Get Your Gmail App Password:

1. Go to Google Account: https://myaccount.google.com/
2. Security → 2-Step Verification (enable it)
3. App passwords → Generate
4. Copy the 16-character password
5. Paste into `.env` file

## Step 3: Test Setup

```bash
# Run setup test
python test_setup.py
```

This will verify:
- ✅ All dependencies installed
- ✅ Database initialized
- ✅ API connection working
- ✅ Email configured
- ✅ Current weather data

**Expected output:**
```
====================================================================
  TEST SUMMARY
====================================================================

Tests Passed: 15/15 (100.0%)
Tests Failed: 0/15

🎉 All tests passed! Your weather pipeline is ready to run.
```

## Step 4: Run Pipeline

### Option A: Single Run (Test)

```bash
python weather_pipeline.py
```

This will:
1. Fetch current weather
2. Store in database
3. Check for alerts
4. Send email if conditions met
5. Exit

**Press Ctrl+C after it completes to exit**

### Option B: Continuous Running (Production)

Let it run continuously and check weather every hour:

```bash
python weather_pipeline.py
```

Keep the terminal open. The pipeline will run every hour automatically.

### Option C: Background Mode (Linux/macOS)

```bash
nohup python weather_pipeline.py > output.log 2>&1 &
```

## Step 5: Verify It's Working

### Check the Database

```bash
# Open database
sqlite3 weather_data.db

# View recent records
SELECT timestamp, temperature, wind_speed, precipitation 
FROM weather_records 
ORDER BY timestamp DESC 
LIMIT 5;

# Exit SQLite
.exit
```

### Check the Logs

```bash
# View recent logs
tail -20 weather_pipeline.log
```

### Check Your Email

If weather conditions triggered an alert, you should receive an email!

## Common Issues & Quick Fixes

### "ModuleNotFoundError"
**Fix:** Make sure virtual environment is activated and dependencies installed:
```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### "Authentication failed" (Email)
**Fix:** 
1. Use Gmail App Password, not your regular password
2. Enable 2-Factor Authentication first
3. Generate App Password: https://myaccount.google.com/apppasswords

### "No data available"
**Fix:**
1. Check your internet connection
2. Verify coordinates in .env are correct
3. Check logs: `tail -20 weather_pipeline.log`

### Database locked
**Fix:** Close any other programs accessing the database:
```bash
# Find process using database
lsof weather_data.db  # macOS/Linux
# Or on Windows, close SQLite Browser if open
```

## Next Steps

### Customize Alert Thresholds

Edit `.env` file:
```env
TEMP_HIGH_THRESHOLD=35      # Alert above 35°C
TEMP_LOW_THRESHOLD=-10      # Alert below -10°C
WIND_SPEED_THRESHOLD=50     # Alert above 50 km/h
PRECIPITATION_THRESHOLD=20  # Alert above 20mm
```

### View Analysis

```bash
# Generate analysis report
python analyze_data.py --days 30

# Export data to CSV
python analyze_data.py --export
```

### Monitor Multiple Locations

Create separate directories for each location:
```bash
cp -r weather-pipeline toronto-weather
cd toronto-weather
# Edit .env with Toronto coordinates
python weather_pipeline.py
```

## Helpful Commands

```bash
# View live logs
tail -f weather_pipeline.log

# Check database size
ls -lh weather_data.db

# Count records
sqlite3 weather_data.db "SELECT COUNT(*) FROM weather_records;"

# Stop running pipeline
# Press Ctrl+C in the terminal
# Or find and kill process:
ps aux | grep weather_pipeline
kill <PID>
```
