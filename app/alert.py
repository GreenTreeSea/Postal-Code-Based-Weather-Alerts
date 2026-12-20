#https://console.cloud.google.com
import requests
from requests.exceptions import HTTPError
import postal_geo
import geo_circle
import os

import geopandas
import webbrowser
from shapely import Polygon, MultiPoint, difference
import json
import pandas as pd

API_Mode = "Google" #Current Alert API in use
                    #Switch to 'WeatherAPI' to use their service
Alert_Key = "AIzaSyAJWJTdJvDUtUereLF2nmgqYJJfrdux_yk" #Google or WeatherAPI key
Postal_Key = "0689d7bcc70f407ba83edfca35654cf9" #Geoapify Key

visualize_results = True #Shows the alert and postal code polygon on your browser

def get_alerts(lat, long):
    #print(f"retrieving: {lat}, {long}")
    #Use either the Google or Weatherapi.com API
    try:
        if API_Mode == "WeatherAPI":
            params = {"key":Alert_Key, "q": f"{lat},{long}", "lang":"en", "alerts":"yes"}
            #response = requests.get("https://api.weatherapi.com/v1/alerts.json", params)
            response = requests.get("https://api.weatherapi.com/v1/forecast.json", params)
            response.raise_for_status()
        if API_Mode == "Google":
            response = requests.get(f"https://weather.googleapis.com/v1/publicAlerts:lookup?key={Alert_Key}&location.latitude={lat}&location.longitude={long}&languageCode=en")
            response.raise_for_status()

    except HTTPError as e:
        print(f"HTTP error occured: {e}")
    except Exception as e:
        print(f"request error occured {e}")

    if response:
        result = response.json()
        if API_Mode == "WeatherAPI":
            return result["alerts"]
        else:
            return result["weatherAlerts"]
    else:
        return "Alert API error"


def visualize(post_area, post_type, post_code, alert_list):
    #this function is for visualizing overlap between postal code and weather alert geometry
    if visualize_results:
        feature_names = ["Postal Area"]
        feature_desc = [post_code]
        feature_geo = [post_type]

        #Postal codes are returned either as a point or a polygon
        if post_type == "Polygon": #input polygon postal geometry
            feature_coords = [Polygon(post_area)]
        else: #input point geometry
            new_circle = [] #flip coordinates to fix
            for point in post_area:
                new_circle.append([point[1], point[0]])
            feature_coords = [MultiPoint(new_circle)]

        feature_area = [feature_coords[0].area]
        
        for alert in alert_list: #input alert geometry
            shape_info = None
            poly_list = json.loads(alert["polygon"])["coordinates"]

            if json.loads(alert["polygon"])["type"] == "Polygon":
                feature_names.append(alert["alertTitle"]["text"])
                feature_desc.append("None")
                feature_geo.append("Polygon")

                shape_info = Polygon(poly_list[0])
                feature_coords.append(shape_info)
                feature_area.append(shape_info.area)
            else:
                for poly in poly_list:
                    feature_names.append(alert["alertTitle"]["text"])
                    feature_desc.append("None")
                    feature_geo.append("MultiPolygon")

                    shape_info = Polygon(poly[0])
                    feature_coords.append(shape_info)
                    feature_area.append(shape_info.area)

        df = pd.DataFrame({
            "Feature": feature_names,
            "Desc": feature_desc,
            "Geo_type": feature_geo,
            "Area": feature_area,
            "geometry": feature_coords
        })
        df.sort_values(by="Area")
        
        length = len(feature_names)
        if length > 1: #make sure that within features are cut out, which ensures the description is readable, prevents overlap
            #cut out the shape of small features from larger features
            for i in range(0, length-1):
                large_feature = df.iloc[length-i-1]["geometry"]
                small_feature = df.iloc[length-i-2]["geometry"]
                difference_feat = difference(large_feature, small_feature)

                df.at[length-i-1, 'geometry'] = difference_feat

            #make sure the postal area is cut out from all features, to ensure the description and shape is selectable
            post_row = df.loc[df['Feature'] == "Postal Area"]
            post_index = int(post_row.index[0])
            for i in range(0, length):
                if not i == post_index:
                    large_feature = df.iloc[i]["geometry"]
                    small_feature = df.iloc[post_index]["geometry"]
                    difference_feat = difference(large_feature, small_feature)

                    df.at[i, 'geometry'] = difference_feat

        gdf = geopandas.GeoDataFrame(df, crs="EPSG:4326", geometry=df["geometry"])
        gdf.set_index("Feature")

        map = gdf.explore()
        map.save("my_map.html")
        webbrowser.open('file://' + os.path.realpath('my_map.html'))


def get_postal_alerts(post_code, country_code):
    country = country_code
    response, coords = postal_geo.get_geo(post_code, country, Postal_Key) #call the postal area code to retrieve a postal polygon/point

    if not type(response) == str: #if not an error received
        box = response["geometry"][0]
        alert_list = []
        alert_ids = []
        checked_coords = []
        if response["Geo_type"][1] == "Polygon" or response["Geo_type"][1] == "MultiPolygon":
            #check if each point on the perimeter intersects with an alert area polygon
            for coord in list(box.exterior.coords):
                if not coord in checked_coords:
                    checked_coords.append(coord)

                    alerts = get_alerts(coord[1], coord[0])
                    for alert in alerts:
                        if not type(alert) == str and not alert["alertId"] in alert_ids:
                            alert_ids.append(alert["alertId"])
                            alert_list.append(alert)

            visualize(box.exterior.coords, "Polygon", post_code, alert_list)

        elif response["Geo_type"][1] == "Point":
            circle = geo_circle.point_circle(coords, .1)
            #check if each point on the perimeter intersects with an alert area polygon
            for coord in circle:
                alerts = get_alerts(coord[0], coord[1])
                for alert in alerts:
                    if not type(alert) == str and not alert["alertId"] in alert_ids:
                        alert_ids.append(alert["alertId"])
                        alert_list.append(alert)
            
            visualize(circle, "MultiPoint", post_code, alert_list)

       # print(f"Found {len(alert_ids)} unique alert(s) in {post_code}, {country_code}")
        #if response["Geo_type"][1] == "Point":
          #  print("Warning: No postal code polygon found. Point location is used instead.")

        return alert_list

    else:
        print(response)
        return 0
    

if __name__ == "__main__":
    pc = input("Postal code: ")
    cc = input("Country code: ")
    alerts = get_postal_alerts(pc, cc) #returns the raw alert data

    print(alerts)
          