import csv
from typing import List, NamedTuple
import argparse

class Parkrun(NamedTuple):
    """Represents a single parkrun event from the CSV."""
    id: int
    event: str
    course: str
    latitude: float
    longitude: float

def create_parkrun_list(csv_filepath: str) -> List[Parkrun]:
    """
    Reads a CSV file of parkrun data and returns a list of Parkrun objects.

    Args:
        csv_filepath: The path to the parkrun CSV file.

    Returns:
        A list of Parkrun objects.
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

if __name__ == "__main__":
    csv_file = 'uk-parkruns.csv'
    parkrun_list = create_parkrun_list(csv_file)

    if parkrun_list:
        print(f"Successfully created a list of {len(parkrun_list)} parkruns.")
        print("\nHere are the first 5 parkruns from the list:")
        for parkrun in parkrun_list[:5]:
            print(f"- {parkrun.event} (Lat: {parkrun.latitude}, Lon: {parkrun.longitude})")