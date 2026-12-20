import geopandas
from shapely import Polygon, Point
import webbrowser
import os
import json

alert_objs = []

#this part is a work in progress
class AlertObj:
    def __init__(self, alert, post_code):
        self.alert = alert
        self.title = alert["alertTitle"]["text"]
        self.geometry = json.loads(alert["polygon"])["coordinates"]
        self.alert_id = alert["alertId"]
        self.post_code = post_code

        alert_objs.append(self)

    def print_info(self):
        print("Type: ", self.title)
        print("Called for: ", self.post_code)

    def get_geo(self):
        df = {
            "Feature": [f"Alert {self.alert_id}"], 
            "Desc": [self.title], 
            "Geo_type": "Polygon",
            "geometry": [Polygon(self.geometry[0])]
        }
        gdf = geopandas.GeoDataFrame(df, crs="EPSG:4326")
        gdf.set_index("Feature")
        
        return gdf
        #map = gdf.explore()
       # map.save("my_map.html")
       # webbrowser.open('file://' + os.path.realpath('my_map.html'))

def display_all():
    id_list = []
    title_list = []
    polygons = []

    for alert in alert_objs:
        pass
