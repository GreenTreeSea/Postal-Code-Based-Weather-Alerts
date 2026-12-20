
from geopy import distance
import math
import geopandas
import webbrowser
import os

display = False

#ensures that circles are same area at any latitude
#find distance at 0 lat for 1 long difference
#find distance at X lat for 1 long difference
#find mult factor for distance correction
def find_mult_factor(lat, coord_dif):
    pointA = (0, 0)
    pointB = (0, 0 + coord_dif)
    distA = distance.distance(pointA, pointB).miles # calculate geodesic distance

    pointA = (lat, 0)
    pointB = (lat, 0 + coord_dif)
    distB = distance.distance(pointA, pointB).miles

    return distA/distB


#(lat, long) coord
#create circle around the central coordinate
def point_circle(coord, r):
    lat_points = [coord[0]]
    long_points = [coord[1]]
    circle = []
    names = ["postal code"]
    long_mult = find_mult_factor(coord[0], r)

   # distances = []

    for deg in range(0, 360, 60): #6 point circle
        lat = coord[0] + (math.cos(math.radians(deg)) * r)
        long = coord[1] + (math.sin(math.radians(deg)) * r * long_mult)

        lat_points.append(lat)
        long_points.append(long)
        circle.append([lat, long])
        names.append(f"Deg{deg}")

        #distances.append(distance.distance(coord, (lat, long)).miles)
    
    if display:
        df = {"Feature": names}
        gdf = geopandas.GeoDataFrame(df, geometry=geopandas.points_from_xy(long_points, lat_points), crs="EPSG:4326")
        gdf.set_index("Feature")

        map = gdf.explore()
        map.save("my_map.html")
        webbrowser.open('file://' + os.path.realpath('my_map.html'))

    return circle
