# Citations and References

This document provides citations for all tools, APIs, libraries, and resources used in the Weather Data Pipeline project.

## Weather Data Source

### Open-Meteo API
**Citation:**
```
Open-Meteo.com Weather API (2024). Free Weather API. 
Retrieved from https://open-meteo.com/

Zippenfenig, P. (2023). Open-Meteo: An Open-Source Weather API. 
Available at: https://open-meteo.com/en/docs
```

**License:** CC BY 4.0  
**Usage:** Weather data retrieval for temperature, precipitation, wind speed, and atmospheric conditions  
**URL:** https://open-meteo.com/

**Why Open-Meteo:**
- Open-source and free to use
- No API key required
- Comprehensive global weather data
- 15-minute update frequency
- Historical data access
- WMO weather code standardization

## Python Libraries

### Requests
**Citation:**
```
Reitz, K. (2023). Requests: HTTP for Humans (Version 2.31.0) [Software]. 
Python Software Foundation. https://requests.readthedocs.io/
```
**License:** Apache 2.0  
**Usage:** HTTP client for API communication

### Pandas
**Citation:**
```
The pandas development team (2023). pandas-dev/pandas: Pandas (Version 2.1.4) [Software]. 
Zenodo. https://doi.org/10.5281/zenodo.3509134

McKinney, W. (2010). Data Structures for Statistical Computing in Python. 
Proceedings of the 9th Python in Science Conference, 56-61.
```
**License:** BSD 3-Clause  
**Usage:** Data analysis and manipulation

### APScheduler
**Citation:**
```
Grönholm, A. (2023). APScheduler (Version 3.10.4) [Software]. 
https://apscheduler.readthedocs.io/
```
**License:** MIT  
**Usage:** Task scheduling for automated pipeline execution

### Python-dotenv
**Citation:**
```
Carvalho, T. (2023). python-dotenv (Version 1.0.0) [Software]. 
https://github.com/theskumar/python-dotenv
```
**License:** BSD 3-Clause  
**Usage:** Environment variable management for configuration

## Built-in Python Libraries

### SQLite3
**Citation:**
```
Python Software Foundation (2024). sqlite3 — DB-API 2.0 interface for SQLite databases. 
Python Documentation. https://docs.python.org/3/library/sqlite3.html
```
**License:** Python Software Foundation License  
**Usage:** Embedded relational database for data storage

### smtplib
**Citation:**
```
Python Software Foundation (2024). smtplib — SMTP protocol client. 
Python Documentation. https://docs.python.org/3/library/smtplib.html
```
**License:** Python Software Foundation License  
**Usage:** Email notification system via SMTP

### logging
**Citation:**
```
Python Software Foundation (2024). logging — Logging facility for Python. 
Python Documentation. https://docs.python.org/3/library/logging.html
```
**License:** Python Software Foundation License  
**Usage:** Application logging and monitoring

## Data Visualization (Optional Dependencies)

### Matplotlib
**Citation:**
```
Hunter, J. D. (2007). Matplotlib: A 2D Graphics Environment. 
Computing in Science & Engineering, 9(3), 90-95. 
https://doi.org/10.1109/MCSE.2007.55
```
**License:** Matplotlib License (BSD-compatible)  
**Usage:** Data visualization and plotting

### Seaborn
**Citation:**
```
Waskom, M. (2021). seaborn: statistical data visualization. 
Journal of Open Source Software, 6(60), 3021. 
https://doi.org/10.21105/joss.03021
```
**License:** BSD 3-Clause  
**Usage:** Statistical data visualization

## Weather Code Standards

### WMO Weather Codes
**Citation:**
```
World Meteorological Organization (2019). Manual on Codes - International Codes, 
Volume I.1 (WMO-No. 306). Geneva, Switzerland: World Meteorological Organization.

WMO (2024). Weather interpretation codes. 
Retrieved from https://www.nodc.noaa.gov/archive/arc0021/0002199/1.1/data/0-data/HTML/WMO-CODE/WMO4677.HTM
```
**Usage:** Standardized weather condition codes for alert classification

## Email Services

### Gmail SMTP
**Citation:**
```
Google LLC (2024). Send email with Gmail SMTP. 
Google Workspace Developer Documentation. 
https://support.google.com/a/answer/176600
```
**Usage:** Email delivery for weather alerts

## Development Tools

### Git
**Citation:**
```
Torvalds, L., & Hamano, J. (2024). Git (Version 2.43) [Software]. 
https://git-scm.com/
```
**License:** GPL-2.0  
**Usage:** Version control

### GitHub
**Citation:**
```
GitHub, Inc. (2024). GitHub [Platform]. 
https://github.com/
```
**Usage:** Code repository hosting and collaboration

## Database References

### SQLite
**Citation:**
```
Hipp, D. R. (2024). SQLite (Version 3.45) [Software]. 
https://www.sqlite.org/

Owens, M., & Allen, G. (2010). The Definitive Guide to SQLite (2nd ed.). 
Apress. https://doi.org/10.1007/978-1-4302-3226-1
```
**License:** Public Domain  
**Usage:** Embedded database engine

## Documentation Resources

### Python Official Documentation
**Citation:**
```
Python Software Foundation (2024). Python Documentation (Version 3.9). 
https://docs.python.org/3/
```

### SQLite Documentation
**Citation:**
```
SQLite Development Team (2024). SQLite Documentation. 
https://www.sqlite.org/docs.html
```

### Open-Meteo Documentation
**Citation:**
```
Open-Meteo (2024). API Documentation. 
https://open-meteo.com/en/docs
```

## Academic References

### Weather Monitoring Systems
**Citation:**
```
Bauer, P., Thorpe, A., & Brunet, G. (2015). The quiet revolution of numerical weather prediction. 
Nature, 525(7567), 47-55. https://doi.org/10.1038/nature14956
```

### Alert Systems
**Citation:**
```
Golnaraghi, M. (2012). Institutional Partnerships in Multi-Hazard Early Warning Systems. 
Springer. https://doi.org/10.1007/978-3-642-28679-5
```

### Data Pipeline Architecture
**Citation:**
```
Kleppmann, M. (2017). Designing Data-Intensive Applications: 
The Big Ideas Behind Reliable, Scalable, and Maintainable Systems. 
O'Reilly Media.
```

## Methodology References

### Email Alert Systems
**Citation:**
```
Weyrich, P., Scolobig, A., Bresch, D. N., & Patt, A. (2018). 
Effects of impact-based warnings and behavioral recommendations for extreme weather events. 
Weather, Climate, and Society, 10(4), 781-796. 
https://doi.org/10.1175/WCAS-D-18-0038.1
```

### Weather Data Quality
**Citation:**
```
Fiebrich, C. A., Morgan, C. R., McCombs, A. G., Hall Jr, P. K., & McPherson, R. A. (2010). 
Quality assurance procedures for mesoscale meteorological data. 
Journal of Atmospheric and Oceanic Technology, 27(10), 1565-1582.
https://doi.org/10.1175/2010JTECHA1433.1
```

## License Information

This project is released under the MIT License. All dependencies are used in accordance with their respective licenses:

- **Apache 2.0**: requests
- **BSD 3-Clause**: pandas, python-dotenv, seaborn
- **MIT**: APScheduler
- **PSF License**: Python standard library
- **Public Domain**: SQLite
- **CC BY 4.0**: Open-Meteo API data

## Acknowledgments

Special thanks to:
- The Open-Meteo project for providing free, high-quality weather data
- The Python Software Foundation for the excellent standard library
- All open-source contributors who maintain the libraries used in this project
- The World Meteorological Organization for weather code standardization

## How to Cite This Project

If you use this weather pipeline in your work, please cite:

```
Weather Data Pipeline (2024). An automated system for weather monitoring 
and alert generation. [Software]. Available at: [Your Repository URL]
```

## References Format

All citations follow APA 7th edition style guidelines.

---

**Last Updated:** 2024  
**Maintained By:** Weather Pipeline Team

For questions about citations or licensing, please open an issue in the project repository.
