"""
RI UPDATER MODULE
-----------------
- Calculates Refractive Index (RI)
- Updates each node sheet (Start, Middle, End)
- Keeps system synchronized with live ESP32 data

FIXES INCLUDED:
✔ Same column handling as DataEngine
✔ Handles wrong spellings (refrective etc.)
✔ Removes empty columns
✔ Converts values safely to numeric
✔ Prevents crashes due to bad data

IMPORTANT:
- Only updates RI column
- Does NOT disturb other data
"""

import pandas as pd
import numpy as np

# =========================
# 🔑 USER CONFIG
# =========================
CREDS_PATH = "credentials.json"
SHEET_NAME = "Meterological Sensor Data"
WORKSHEETS = ["Start", "Middle", "End"]

# =========================
# IMPORTS (SAFE)
# =========================
try:
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
except:
    pass


class RIUpdater:
    def __init__(self):
        self.client = self.connect()

    # =========================
    # CONNECT GOOGLE SHEETS
    # =========================
    def connect(self):
        scope = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive"
        ]

        creds = ServiceAccountCredentials.from_json_keyfile_name(CREDS_PATH, scope)
        client = gspread.authorize(creds)

        return client.open(SHEET_NAME)

    # =========================
    # LOAD SHEET (UPDATED 🔥)
    # =========================
    def load_sheet(self, name):
        ws = self.client.worksheet(name)
        data = ws.get_all_records()

        df = pd.DataFrame(data)

        if df.empty:
            print(f"⚠️ {name} is empty")
            return df, ws

        # 🔥 REMOVE EMPTY COLUMNS
        df = df.loc[:, df.columns != ""]

        # Normalize column names
        df.columns = [col.strip().lower() for col in df.columns]

        print(f"📊 {name} original columns:", df.columns.tolist())

        # 🔥 FLEXIBLE COLUMN MAPPING (SAME AS DATA ENGINE)
        rename_map = {}

        for col in df.columns:
            c = col.strip().lower()

            if "temp" in c:
                rename_map[col] = "temp"

            elif "humidity" in c:
                rename_map[col] = "humidity"

            elif "pressure" in c:
                rename_map[col] = "pressure"

            elif "ref" in c:
                rename_map[col] = "ri"

            elif "time" in c:
                rename_map[col] = "time"

        df.rename(columns=rename_map, inplace=True)

        print(f"✅ {name} standardized columns:", df.columns.tolist())

        # 🔥 FORCE NUMERIC
        for col in ["temp", "humidity", "pressure"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # DROP BAD ROWS
        df = df.dropna(subset=["temp", "humidity", "pressure"])

        if df.empty:
            raise Exception(f"{name} has no valid rows")

        return df, ws

    # =========================
    # RI CALCULATION
    # =========================
    def calculate_ri(self, df):
        T = df['temp'] + 273.15
        P = df['pressure']
        H = df['humidity']

        N = (77.6 * (P / T)) + (3.73e5 * (H / (T**2)))
        df['ri'] = 1 + (N * 1e-6)

        return df

    # =========================
    # UPDATE SHEET
    # =========================
    def update_sheet(self, ws, df):
        headers = ws.row_values(1)
        headers = [h.strip().lower() for h in headers]

        # 🔥 HANDLE WRONG SPELLING ALSO
        ri_col_index = None
        for i, h in enumerate(headers):
            if "ref" in h:
                ri_col_index = i + 1
                break

        if ri_col_index is None:
            raise Exception("RI column not found")

        ri_values = df['ri'].round(9).astype(str).tolist()

        cell_range = f"{chr(64+ri_col_index)}2:{chr(64+ri_col_index)}{len(ri_values)+1}"
        cells = ws.range(cell_range)

        for i, cell in enumerate(cells):
            if i < len(ri_values):
                cell.value = ri_values[i]

        ws.update_cells(cells)

        print(f"✅ Updated RI for {ws.title}")

    # =========================
    # MAIN EXECUTION
    # =========================
    def run(self):
        for name in WORKSHEETS:
            try:
                df, ws = self.load_sheet(name)
                df = self.calculate_ri(df)
                self.update_sheet(ws, df)

            except Exception as e:
                print(f"⚠️ Error in {name}: {e}")


"""
===============================
🔹 QUICK SUMMARY (FLOW)
===============================

ESP32 → Google Sheets (Start/Middle/End)
         ↓
RIUpdater:
   - Reads each sheet
   - Fixes column names automatically
   - Cleans invalid rows
   - Calculates refractive index
   - Updates ONLY RI column
         ↓
Sheets now contain computed RI values

🔥 FULLY SYNCHRONIZED WITH DATA ENGINE
🔥 NO MORE 'temp' ERRORS
"""