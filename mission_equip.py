#!/usr/bin/env python3
"""
VTOL VR Mission Equipment Standardizer
Copies equipment and forcedEquipsList from the first occurrence of each vehicle type
to all subsequent occurrences of the same vehicle type.
"""

import argparse
import re
from collections import defaultdict
from pathlib import Path
import typing

def parse_mission_file(file_path):
    """Read the mission file and return its contents as a string."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

VehicleType = str
 

def find_vehicle_configs(lines: list[str]) -> dict[VehicleType, dict[str, str]]:
    ret = {}
    current_vehicle = None
    for line_num,line in enumerate(lines):
        line = line.strip()
        q = [q.strip() for q in line.strip().split("=")]
        if len(q) != 2:
            continue
        key, value = q
        
        if key == "vehicle":
            current_vehicle = value
            if current_vehicle not in ret:
                ret[current_vehicle] = {"count":1}
            else:
                ret[current_vehicle]["count"] += 1

        for interesting_key in ["forcedEquipsList", "equipment"]:
            if key == interesting_key:
                d = ret[current_vehicle]
                if interesting_key not in d:
                    d[interesting_key] = value
    return ret

def standardize_equipment(lines: list[str], configs: dict[VehicleType, dict[str, str]]) -> list[str]:
    ret = lines[:]
    
    current_vehicle = None
    for i in range(len(ret)):
        q = [q.strip() for q in ret[i].strip().split("=")]
        if len(q) != 2:
            continue
        key, value = q
        
        if key == "vehicle":
            current_vehicle = value

        for interesting_key in ["forcedEquipsList", "equipment"]:
            if key == interesting_key:
                q = ret[i].split("= ")
                ret[i] = q[0] + "= " + configs[current_vehicle][key] + "\n"

    return ret

def main():
    parser = argparse.ArgumentParser(
        description='Standardize equipment and forcedEquipsList across vehicle types in VTOL VR mission files'
    )
    parser.add_argument(
        'input_file',
        type=str,
        help='Input .vts mission file'
    )
    
    args = parser.parse_args()
    
    input_path = Path(args.input_file)
    output_file = input_path.with_suffix('.standardized.vts')
    
    with open(args.input_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    print(f"\nFinding vehicle configurations...")
    configs = find_vehicle_configs(lines)
    for vehicle in configs:
        print()
        print(vehicle)
        print(configs[vehicle])
    
    new_lines = standardize_equipment(lines, configs)

    print(f"Writing standardized mission to: {output_file}")
    with open(output_file, 'w', encoding='utf-8', newline='\n') as f:
        for line in new_lines:
            f.write(line)


if __name__ == '__main__':
    main()