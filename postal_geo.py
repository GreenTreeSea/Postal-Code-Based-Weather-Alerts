import requests
import geopandas
import webbrowser
import os
from shapely import geometry

display = False

def request_postcode(postcode, country, post_key):
    try:
        params = {
            "apiKey":post_key,
       #     "lat":"48.30271",
           # "lon":"4.07023",
            "postcode":postcode,
            "countrycode":country,
            "geometry":"original",
            "format":"geojson"
        }
        response = requests.get("https://api.geoapify.com/v1/postcode/search?", params)

    except HTTPError as e:
        return f"HTTP Error: {e}"
    except Exception as e:
        return f"Error {e}"

    if response:
        return response.json()
    else:
        return response

def get_geo(postcode, country, post_key):
    response = request_postcode(postcode, country.lower(), post_key)

    #gets the postal code polygon/point as a geodataframe
    if type(response) is dict:
        if len(response["features"]) > 1:
            print("Warning: multiple locations")
        if len(response["features"]) > 0:
            print("found postal")
            feature = response["features"][0]
            postcode = feature["properties"]["postcode"]
            coords = [feature["properties"]["lat"], feature["properties"]["lon"]]
            geo_type = None
            #print(feature)
            if "geometry" in feature["geometry"].keys():
                geo_type = feature["geometry"]["geometry"]["type"]
            else:
                geo_type = feature["geometry"]["type"]
            feature_geo = None

            if geo_type == "Point":
                if "geometry" in feature["geometry"].keys():
                    feature_geo = geometry.Point(feature["geometry"]["geometry"]["coordinates"])
                else:
                    feature_geo = geometry.Point(feature["geometry"]["coordinates"])
            if geo_type == "Polygon":
                feature_geo = geometry.Polygon(feature["geometry"]["coordinates"][0])
            if geo_type == "MultiPolygon":
                feature_geo = geometry.Polygon(feature["geometry"]["coordinates"][0][0]) #only takes one portion currently

            bbox_geo = None
            if "bbox" in feature.keys():
                bbox_geo = geometry.box(feature["bbox"][0], feature["bbox"][1], feature["bbox"][2], feature["bbox"][3])

            df = {
                "Feature": ["bbox", postcode],
                "Desc": ["bounding box", f"postcode: {postcode}"],
                "Geo_type": ["box", geo_type],
                "geometry": [bbox_geo, feature_geo]
            }
            gdf = geopandas.GeoDataFrame(df, crs="EPSG:4326")
            gdf.set_index("Feature")
            
            if display:
                map = gdf.explore()
                map.save("my_map.html")
                webbrowser.open('file://' + os.path.realpath('my_map.html'))

            return gdf, coords
        else:
            return "No postal features found", 0
    else:
        return response, 0