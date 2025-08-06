from typing import List, NamedTuple
import os
import html
import folium
from folium.plugins import MarkerCluster, LocateControl
import argparse
from parkrun_utils import Parkrun, read_parkruns_from_csv, filter_parkruns

def generate_parkrun_map(parkruns: List[Parkrun], output_filepath: str = "parkrun_map.html"):
    """Generates an HTML map with clustered markers for each parkrun location."""
    # Center the map on a representative point in the UK
    uk_map = folium.Map(location=[54.5, -3.4], zoom_start=6, tiles="CartoDB positron")

    # Add a control to locate the user on the map
    LocateControl().add_to(uk_map)

    # Use a MarkerCluster to handle the large number of points gracefully
    marker_cluster = MarkerCluster().add_to(uk_map)
    marker_cluster_name = marker_cluster.get_name()

    # Add a JavaScript listener to accept location from the parent window
    map_name = uk_map.get_name()
    js_listener = f"""
    <script>
        var userLat, userLon;

        function getDirections(destLat, destLon) {{
            if (!userLat || !userLon) {{
                alert("Please use one of the location buttons on the main page first to get directions.");
                return;
            }}
            const url = `https://www.google.com/maps/dir/?api=1&origin=${{userLat}},${{userLon}}&destination=${{destLat}},${{destLon}}`;
            window.open(url, '_blank');
        }}

        window.addEventListener("message", (event) => {{
            if (event.data && event.data.type === 'highlight') {{
                const {{ lat, lon }} = event.data;
                const markerCluster = {marker_cluster_name};
                let targetMarker = null;

                // Find the marker by its coordinates
                markerCluster.eachLayer(layer => {{
                    const layerLatLng = layer.getLatLng();
                    if (layerLatLng.lat === lat && layerLatLng.lng === lon) {{
                        targetMarker = layer;
                    }}
                }});

                if (targetMarker) {{
                    markerCluster.zoomToShowLayer(targetMarker, () => {{
                        targetMarker.openPopup();
                    }});
                }}
            }} else if (event.data && event.data.type === 'distances') {{
                const distances = event.data.data;
                const markerCluster = {marker_cluster_name};
                markerCluster.eachLayer(layer => {{
                    const latlng = layer.getLatLng();
                    const key = `${{latlng.lat}},${{latlng.lng}}`;
                    const distance = distances[key];
                    if (distance !== undefined) {{
                        const tooltip = layer.getTooltip();
                        if (tooltip) {{
                            const originalContent = tooltip.getContent().split('<br>')[0];
                            layer.setTooltipContent(`${{originalContent}}<br>${{distance}} km away`);
                        }}
                    }}
                }});
            }} else if (event.data && typeof event.data.lat !== 'undefined' && typeof event.data.lon !== 'undefined') {{
                userLat = event.data.lat;
                userLon = event.data.lon;
                if (window.userMarker) {{
                    window.userMarker.setLatLng([event.data.lat, event.data.lon]);
                }} else {{
                    window.userMarker = L.marker([event.data.lat, event.data.lon], {{
                        icon: L.icon({{
                            iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png',
                            shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/0.7.7/images/marker-shadow.png',
                            iconSize: [25, 41], iconAnchor: [12, 41], popupAnchor: [1, -34], shadowSize: [41, 41]
                        }})
                    }}).addTo({map_name});
                }}
                window.userMarker.bindPopup("Your Location").openPopup();
            }}
        }}, false);
    </script>"""
    uk_map.get_root().html.add_child(folium.Element(js_listener))

    # Add parkrun branding (favicon and title)
    uk_map.get_root().header.add_child(
        folium.Element('<link rel="icon" type="image/x-icon" href="https://images.parkrun.com/website/favicons/favicon.ico">')
    )
    uk_map.get_root().header.add_child(
        folium.Element('<title>UK Parkrun Map</title>')
    )

    # Add a marker for each parkrun
    for parkrun in parkruns:
        popup_html = f"""
            <b>{html.escape(parkrun.event)}</b><br>
            <i>{html.escape(parkrun.course)}</i><br><br>
            <a href="https://www.google.com/maps/search/?api=1&query={parkrun.latitude},{parkrun.longitude}" target="_blank" rel="noopener noreferrer">View on Google Maps</a><br>
            <a href="#" onclick="getDirections({parkrun.latitude}, {parkrun.longitude}); return false;">Directions from my location</a><br>
            <a href="#" onclick="parent.postMessage({{'type': 'showInTable', 'id': {parkrun.id}}}, '*'); return false;">Show in table</a>
        """
        folium.Marker(
            location=[parkrun.latitude, parkrun.longitude],
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=html.escape(parkrun.event)
        ).add_to(marker_cluster)

    try:
        uk_map.save(output_filepath)
        print(f"Parkrun map successfully generated at {os.path.abspath(output_filepath)}")
    except IOError as e:
        print(f"Error writing to file {output_filepath}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate an interactive map of parkruns from a CSV file.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "csv_input",
        nargs="?",
        default="uk-parkruns.csv",
        help="Path to the input parkrun CSV file."
    )
    parser.add_argument(
        "-o", "--output",
        default="parkrun_map.html",
        help="Path for the output HTML map file."
    )
    parser.add_argument(
        "--type",
        choices=['all', 'regular', 'junior'],
        default='regular',
        help="Filter parkruns: 'all', 'regular' (non-junior), or 'junior' only."
    )
    args = parser.parse_args()

    all_parkruns = read_parkruns_from_csv(args.csv_input)

    if all_parkruns:
        original_count = len(all_parkruns)
        print(f"Read {original_count} parkruns from '{args.csv_input}'.")

        parkrun_data = filter_parkruns(all_parkruns, args.type)
        print(f"Filtered for '{args.type}' parkruns, {len(parkrun_data)} of {original_count} remaining.")

        if parkrun_data:
            generate_parkrun_map(parkrun_data, args.output)
        else:
            print("No parkruns match the filter criteria. Map not generated.")
    else:
        print(f"Could not read parkrun data from {args.csv_input}. Map not generated.")
