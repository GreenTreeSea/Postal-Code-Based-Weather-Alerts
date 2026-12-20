# Postal Code Based Weather Alerts
This project finds nearby weather alerts for user supplied postal codes using the Google Weather API and Geoapify API. It uses the bounding box of a user's postal code polygon to identify intersecting weather alerts polygons within their area. This is made to plug in to the back end of an app.

An example of the code's output is provided in the first issue.

## Using
Run alert.py as main, enter your postal code/zip code, and your country code. You will have to enter the ISO 3166 country codes, provided in the iso_codes.csv file in this project.

Visualize results is set to False by default. Turn this to True to see the postal code and alert area polygons.

## Dependencies
You will need to get a Google Weather API and Geoapify API key.

Python packages used:
  -pandas
  -geopandas
  -geopy
  -shapely
  -webbrowser
  -requests
  -json

## Limitations

