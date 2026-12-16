#!/usr/bin/env python3
import sys
import logging
import json
import gspread
from pathlib import Path
import plistlib

if __name__ == '__main__':

    def local_path(file):
        return Path(__file__).resolve().parent / file

    def split_list(value):
        """Split a comma-separated string into stripped non-empty items."""
        return [item.strip() for item in value.split(",") if item.strip()]

    # Load in config file
    config = local_path("config.json")
    try:
        with open(config) as config_file:
            settings = json.load(config_file)
    except IOError:
        logging.error("No config.json file found! Please create one!")
        sys.exit(2)

    sheets = settings['sheets']

    gc = gspread.oauth()
    workbook = gc.open_by_key(sheets['spreadsheet_id'])
    worksheet = workbook.worksheet("Devices")
    data = worksheet.get_all_records(numericise_ignore=['all'])

    manifests_path = Path.home() / "Desktop" / "manifests"

    if data:
        manifests_path.mkdir(parents=True, exist_ok=True)
        for row in data:
            pl = dict()
            pl['display_name'] = row.get('Name',"")
            pl['asset_tag'] = row.get('Asset',"")
            pl['notes'] = row.get('Notes',"")

            pl['included_manifests'] = split_list(row.get("Included Manifests", ""))
            pl['managed_installs'] = split_list(row.get("Managed Installs", ""))
            pl['optional_installs'] = split_list(row.get("Optional Installs", ""))

            pl['catalogs'] = split_list(row.get('Catalogs', "")) or ['production']

            manifest = manifests_path / row['Serial'] 
            print(f"Creating manifest for {row['Serial']}")
            with open(manifest, 'wb+') as f:
                plistlib.dump(pl, f)
            
    else:
        print("No data loaded")