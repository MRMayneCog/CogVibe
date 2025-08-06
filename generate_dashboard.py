import csv
from typing import List, NamedTuple
import os
import html
import argparse
import base64
import folium
from folium.plugins import MarkerCluster, LocateControl

class Parkrun(NamedTuple):
    """Represents a single parkrun event from the CSV."""
    id: int
    event: str
    course: str
    latitude: float
    longitude: float

def read_parkruns_from_csv(csv_filepath: str) -> List[Parkrun]:
    """
    Reads parkrun data from the specified CSV file and returns a list of Parkrun objects.

    Args:
        csv_filepath: The path to the uk-parkruns.csv file.

    Returns:
        A list of Parkrun objects, or an empty list if the file is not found.
    """
    parkruns: List[Parkrun] = []
    try:
        with open(csv_filepath, mode='r', encoding='utf-8') as infile:
            reader = csv.reader(infile)
            for i, row in enumerate(reader, start=1):
                try:
                    if len(row) != 4:
                        print(f"Warning: Skipping malformed row #{i} (expected 4 columns, got {len(row)}): {row}")
                        continue
                    
                    event, course, lat_str, lon_str = row
                    
                    parkrun = Parkrun(
                        id=i,
                        event=event.strip(),
                        course=course.strip(),
                        latitude=float(lat_str),
                        longitude=float(lon_str)
                    )
                    parkruns.append(parkrun)
                except ValueError as e:
                    print(f"Warning: Skipping row #{i} due to data conversion error: {row} - Error: {e}")
    except FileNotFoundError:
        print(f"Error: The file at {csv_filepath} was not found.")
    return parkruns

def generate_dashboard(parkruns: List[Parkrun], output_filepath: str):
    """
    Generates a single, self-contained HTML file with an interactive map and a
    searchable table of parkruns.

    Args:
        parkruns: A list of Parkrun objects to include.
        output_filepath: The path for the generated HTML file.
    """
    # 1. Create the map object
    uk_map = folium.Map(location=[54.5, -3.4], zoom_start=6, tiles="CartoDB positron")
    marker_cluster = MarkerCluster().add_to(uk_map)
    LocateControl().add_to(uk_map)

    # 2. Add markers to the map
    for p in parkruns:
        popup_html = f"""
            <b>{html.escape(p.event)}</b><br>
            <i>{html.escape(p.course)}</i><br><br>
            <a href="https://www.google.com/maps/search/?api=1&query={p.latitude},{p.longitude}" target="_blank" rel="noopener noreferrer">View on Google Maps</a><br>
            <a href="#" onclick="getDirections({p.latitude}, {p.longitude}); return false;">Directions from my location</a><br>
            <a href="#" onclick="showInTable({p.id}); return false;">Show in table</a>
        """
        folium.Marker(
            location=[p.latitude, p.longitude],
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=html.escape(p.event)
        ).add_to(marker_cluster)

    # 3. Extract map components
    map_id = uk_map.get_name()
    map_header = uk_map.get_root().header.render()
    map_html = uk_map.get_root().html.render()
    map_script = uk_map.get_root().script.render()

    # 4. Embed local logo
    logo_path = 'prlogoC.webp'
    try:
        with open(logo_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        logo_data_uri = f"data:image/webp;base64,{encoded_string}"
    except FileNotFoundError:
        print(f"Warning: Logo file '{logo_path}' not found. Using default parkrun logo URL.")
        logo_data_uri = "https://images.parkrun.com/website/global/parkrun-logo-header.svg"

    # 5. Generate table rows
    table_rows = "\n".join(
        f'        <tr id="row-{p.id}" data-lat="{p.latitude}" data-lon="{p.longitude}">\n'
        f"            <td>{html.escape(p.event)}</td>\n"
        f"            <td>{html.escape(p.course)}</td>\n"
        f'            <td class="distance-cell" id="distance-{p.id}">-</td>\n'
        f'            <td><button class="directions-button" onclick="getDirectionsFromTable({p.latitude}, {p.longitude})">Directions</button></td>\n'
        f"        </tr>"
        for p in parkruns
    )

    # 6. Assemble the final HTML
    html_template = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="icon" type="image/x-icon" href="https://images.parkrun.com/website/favicons/favicon.ico">
    <title>UK Parkruns Dashboard</title>
    {map_header}
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; max-width: 75%; margin: 2em auto; background-color: #EEE8AA; color: #333; }}
        .header {{ display: flex; align-items: center; justify-content: center; gap: 20px; flex-wrap: wrap; }}
        .header img {{ height: 40px; }}
        h1 {{ font-size: 2.5em; }}
        h1, h2 {{ text-align: center; color: #2c3e50; margin-top: 0; }}
        .button-container {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 20px; }}
        .location-button {{
            background-color: #2B6E34; color: white; padding: 10px 20px; border: none;
            border-radius: 5px; cursor: pointer; font-size: 16px; flex-grow: 1;
        }}
        .location-button:hover {{ background-color: #378b43; }}
        .directions-button {{ background-color: #0077c8; color: white; padding: 5px 10px; border: none; border-radius: 4px; cursor: pointer; font-size: 14px; }}
        .container {{ display: flex; flex-direction: column; gap: 30px; }}
        .table-container {{ padding: 20px; background-color: #ffffff; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        #searchInput {{ width: 100%; padding: 12px; margin-bottom: 20px; box-sizing: border-box; border: 2px solid #ccc; border-radius: 4px; font-size: 16px; }}
        #parkrunTable {{ width: 100%; border-collapse: collapse; }}
        #parkrunTable th, #parkrunTable td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        #parkrunTable th {{ background-color: #2B6E34; color: white; position: sticky; top: 0; cursor: pointer; }}
        #parkrunTable th.sorted-asc::after {{ content: " ▲"; }}
        #parkrunTable th.sorted-desc::after {{ content: " ▼"; }}
        #parkrunTable tr:nth-child(even) {{ background-color: #f8f8f8; }}
        #parkrunTable tr:hover {{ background-color: #e2e2e2; }}
        .highlight-row {{
            background-color: #d1ecf1 !important; /* A light blue color */
            font-weight: bold;
        }}

        /* Responsive Design */
        @media screen and (max-width: 768px) {{
            body {{
                max-width: 95%;
                margin: 1em auto;
                font-size: 14px;
            }}
            .header {{ gap: 10px; }}
            h1 {{ font-size: 1.8em;
