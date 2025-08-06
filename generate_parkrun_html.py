from typing import List, NamedTuple
import os
import html
import argparse
import base64
import jinja2
from parkrun_utils import Parkrun, read_parkruns_from_csv, filter_parkruns

def create_html_file(parkruns: List[Parkrun], output_filepath: str, map_filepath: str):
    """
    Generates a single HTML file with a searchable table of parkruns and an
    embedded map.

    Args:
        parkruns: A list of Parkrun objects to include in the table.
        output_filepath: The path for the generated HTML file.
        map_filepath: The path to the map HTML file to embed.
    """
    
    # Embed the local logo file as a Base64 data URI
    logo_path = 'prlogoC.webp'
    try:
        with open(logo_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
        logo_data_uri = f"data:image/webp;base64,{encoded_string}"
    except FileNotFoundError:
        print(f"Warning: Logo file '{logo_path}' not found. Using default parkrun logo URL.")
        logo_data_uri = "https://images.parkrun.com/website/global/parkrun-logo-header.svg"

    # Set up the Jinja2 environment to load templates from the current directory
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader('.'),
        autoescape=jinja2.select_autoescape(['html', 'xml'])
    )

    template = env.get_template('dashboard_template.html')
    
    # Render the template with the provided data
    html_content = template.render(
        parkruns=parkruns,
        logo_data_uri=logo_data_uri,
        map_filepath=map_filepath
    )

    try:
        with open(output_filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"Successfully generated HTML file at: {os.path.abspath(output_filepath)}")
    except IOError as e:
        print(f"Error writing to file {output_filepath}: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate a searchable HTML page from a parkrun CSV file.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "csv_input",
        nargs="?",
        default="uk-parkruns.csv",
        help="Path to the input CSV file."
    )
    parser.add_argument(
        "-o", "--output",
        default="parkruns.html",
        help="Path for the output HTML file."
    )
    parser.add_argument(
        "--map-file",
        default="parkrun_map.html",
        help="Path to the parkrun map HTML file to embed in the page."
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
            create_html_file(parkrun_data, args.output, args.map_file)
        else:
            print("No parkruns match the filter criteria. HTML file not generated.")