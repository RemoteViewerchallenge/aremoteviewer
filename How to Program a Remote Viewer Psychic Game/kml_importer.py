import zipfile
import xml.etree.ElementTree as ET
import sqlite3
import os

class KMLImporter:
    def __init__(self, db_path="remote_viewer_targets.db"):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS targets (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            name TEXT NOT NULL,
                            latitude REAL NOT NULL,
                            longitude REAL NOT NULL,
                            country TEXT,
                            category TEXT,
                            source TEXT,
                            is_active BOOLEAN DEFAULT TRUE
                        )""")
        # Add 'source' column if it doesn't exist
        try:
            cursor.execute("ALTER TABLE targets ADD COLUMN source TEXT")
        except sqlite3.OperationalError as e:
            if "duplicate column name: source" not in str(e):
                raise
        # Add 'is_active' column if it doesn't exist
        try:
            cursor.execute("ALTER TABLE targets ADD COLUMN is_active BOOLEAN DEFAULT TRUE")
        except sqlite3.OperationalError as e:
            if "duplicate column name: is_active" not in str(e):
                raise
        conn.commit()
        conn.close()

    def extract_kml_from_kmz(self, kmz_path, extract_to="."):
        try:
            with zipfile.ZipFile(kmz_path, 'r') as zip_ref:
                kml_files = [f for f in zip_ref.namelist() if f.endswith('.kml')]
                if not kml_files:
                    print("No KML file found in KMZ archive.")
                    return None
                kml_file_name = kml_files[0] # Assuming one KML file per KMZ
                zip_ref.extract(kml_file_name, extract_to)
                print(f"Extracted {kml_file_name} from {kmz_path}")
                return os.path.join(extract_to, kml_file_name)
        except zipfile.BadZipFile:
            print(f"Error: {kmz_path} is not a valid KMZ file.")
            return None
        except Exception as e:
            print(f"An error occurred during KMZ extraction: {e}")
            return None

    def parse_kml_and_import(self, kml_path):
        try:
            tree = ET.parse(kml_path)
            root = tree.getroot()

            # Define KML namespaces
            namespaces = {
                'kml': 'http://www.opengis.net/kml/2.2',
                'gx': 'http://www.google.com/kml/ext/2.2',
                'atom': 'http://www.w3.org/2005/Atom',
                'xal': 'urn:oasis:names:tc:ciq:xsdschema:xAL:2.0'
            }

            placemarks = root.findall('.//kml:Placemark', namespaces)
            imported_count = 0

            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            for pm in placemarks:
                name_element = pm.find('kml:name', namespaces)
                coordinates_element = pm.find('.//kml:coordinates', namespaces)

                if name_element is not None and coordinates_element is not None:
                    name = name_element.text.strip()
                    coords_str = coordinates_element.text.strip()
                    # KML coordinates are longitude,latitude,altitude or longitude latitude altitude
                    coords_parts = coords_str.replace(" ", ",").split(",")
                    if len(coords_parts) >= 2:
                        lon = float(coords_parts[0])
                        lat = float(coords_parts[1])
                    else:
                        print(f"Warning: Could not parse coordinates \'{coords_str}\' for placemark \'{name}\'. Skipping.")
                        continue

                    # Insert into database
                    cursor.execute("""INSERT INTO targets (name, latitude, longitude, country, category, source)
                                        VALUES (?, ?, ?, ?, ?, ?)""",
                                   (name, lat, lon, 'Russia', 'military_base', 'GoogleEarth_KML'))
                    imported_count += 1
            conn.commit()
            conn.close()
            print(f"Successfully imported {imported_count} military bases from {kml_path}")
            return imported_count

        except ET.ParseError as e:
            print(f"Error parsing KML file {kml_path}: {e}")
            return 0
        except Exception as e:
            print(f"An error occurred during KML parsing and import: {e}")
            return 0

# Example Usage:
if __name__ == "__main__":
    importer = KMLImporter()
    kmz_file = "Russia%20Millitary%20Index%20v1.47%20(dev)%20231103.kmz"
    
    # Check if the KMZ file exists
    if not os.path.exists(kmz_file):
        print(f"Error: KMZ file not found at {kmz_file}. Please ensure it's downloaded.")
    else:
        kml_file = importer.extract_kml_from_kmz(kmz_file)
        if kml_file:
            importer.parse_kml_and_import(kml_file)
            # Clean up extracted KML file
            os.remove(kml_file)
            print(f"Cleaned up extracted KML file: {kml_file}")


