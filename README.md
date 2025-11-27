# Weather Data Alert

An automated system that monitors weather conditions, stores historical data, and sends email alerts when severe weather is detected.

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

## 📋 Index

- [QUICKSTART.md](/doc/QUICKSTART.md)
    - For Quick Setup the environment and get your weather pipeline up and running.
- [ANALYSIS.md](/doc/ANALYSIS.md)
    - Requirements analysis, Technology Stack & Tool Analysis, System Architecture...
- [SUMMARY.md](/doc/SUMMARY.md)
    - Project Structure, Technology Stack, Tool Selection...
- [CITATIONS.md](/doc/CITATIONS.md)
    - Citations & References

## 🚀 Installation

### 1. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## ⚙️ Configuration

## 🎯 Usage

### Run Once (Test)

Test the pipeline with a single execution:

```bash
python weather_pipeline.py
```

This will:
1. Fetch current weather data
2. Store it in the database
3. Check for alert conditions
4. Send email if conditions are met
5. Exit after completion

### Run Continuously (Production)

The pipeline will run continuously, checking weather at configured intervals:

```bash
python weather_pipeline.py
```

**To run in background (Linux/macOS):**
```bash
nohup python weather_pipeline.py > output.log 2>&1 &
```

**To run as a service (systemd):**

Create `/etc/systemd/system/weather-pipeline.service`:
```ini
[Unit]
Description=Weather Data Pipeline
After=network.target

[Service]
Type=simple
User=yourusername
WorkingDirectory=/path/to/weather-pipeline
Environment=PATH=/path/to/weather-pipeline/venv/bin
ExecStart=/path/to/weather-pipeline/venv/bin/python weather_pipeline.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable weather-pipeline
sudo systemctl start weather-pipeline
sudo systemctl status weather-pipeline
```

### View Logs

The pipeline logs to both console and file:

```bash
# View real-time logs
tail -f weather_pipeline.log

# View recent logs
tail -100 weather_pipeline.log

# Search logs
grep "ERROR" weather_pipeline.log
```

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Weather data provided by [Open-Meteo](https://open-meteo.com/)
- Built with Python and open-source libraries
