# parkrun_utils.py
from typing import List, NamedTuple
import csv

class Parkrun(NamedTuple):
    id: int
    event: str
    course: str
    latitude: float
    longitude: float

def read_parkruns_from_csv(csv_filepath: str) -> List[Parkrun]:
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
    

def filter_parkruns(parkruns: List[Parkrun], filter_type: str) -> List[Parkrun]:
    if filter_type == 'regular':
        return [p for p in parkruns if 'junior' not in p.event.lower()]
    if filter_type == 'junior':
        return [p for p in parkruns if 'junior' in p.event.lower()]
    return parkruns
