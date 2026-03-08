Tbilisi Real Estate Analytics
Overview
Automated data pipeline for the Tbilisi real estate market using ss ge data featuring a multi threaded selenium scraper and comprehensive statistical analysis in jupyter

Key Features
Multi threaded web scraping with selenium and beautifulsoup
Data cleaning and currency conversion for GEL and USD
District level price analysis for Vake Saburtalo and others
OLS regression models to predict price based on square footage and location
Export to CSV and SQLite database formats

Project Structure
parsing_request py - Main scraping engine with thread pool execution
saqartvelo_real_estate_data_manipulation ipynb - Data processing and visualization notebook
saqartvelo_SALE_fixed csv - Cleaned dataset for property sales
saqartvelo_RENT_fixed csv - Cleaned dataset for property rentals
saqartvelo_real_estate db - SQLite database containing all collected records

Tech Stack
Python 3
Selenium
Pandas
Matplotlib and Seaborn
Statsmodels
SQLite


Important Note
This project is for educational purposes only please ensure compliance with the website terms of service and avoid excessive server requests


Would you like me to help you create a requirements txt file for this repository
