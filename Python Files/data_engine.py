"""
DATA ENGINE (MULTI-NODE GOOGLE SHEETS)
--------------------------------------
- Reads Start, Middle, End sheets
- Standardizes data
- Adds node labels
- Synchronizes timestamps
- Safe cleaning (no data loss)
"""

import pandas as pd

# =========================
# CONFIG
# =========================
CREDS_PATH = "credentials.json"
SHEET_NAME = "Meterological Sensor Data"
WORKSHEETS = ["Start", "Middle", "End"]

try:
    import gspread
    from oauth2client.service_account import ServiceAccountCredentials
except:
    pass


class DataEngine:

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
    # LOAD SINGLE SHEET
    # =========================
    def load_sheet(self, sheet, name):

        ws = sheet.worksheet(name)
        data = ws.get_all_records()

        df = pd.DataFrame(data)

        if df.empty:
            print(f"⚠️ {name} sheet is empty")
            return df

        # Normalize column names
        df.columns = [col.strip().lower() for col in df.columns]

        print(f"📊 {name} original columns:", df.columns.tolist())

        # Flexible rename (handles spelling errors)
        rename_map = {}

        for col in df.columns:
            c = col.lower()

            if "temp" in c:
                rename_map[col] = "temp"

            elif "humidity" in c:
                rename_map[col] = "humidity"

            elif "pressure" in c:
                rename_map[col] = "pressure"

            elif "ref" in c:   # catches refrective, refractive
                rename_map[col] = "ri"

            elif "time" in c:
                rename_map[col] = "time"

        df.rename(columns=rename_map, inplace=True)

        print(f"✅ {name} standardized columns:", df.columns.tolist())

        # =========================
        # ADD NODE LABEL (CRITICAL)
        # =========================
        df["node"] = name.strip()

        # =========================
        # CONVERT NUMERIC (SAFE)
        # =========================
        for col in ["temp", "humidity", "pressure", "ri"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # Convert time
        if "time" in df.columns:
            df["time"] = pd.to_datetime(df["time"], errors="coerce")

        return df

    # =========================
    # LOAD ALL NODES
    # =========================
    def load_all_nodes(self):

        sheet = self.connect()

        dfs = []

        for name in WORKSHEETS:
            try:
                df = self.load_sheet(sheet, name)

                if not df.empty:
                    dfs.append(df)

            except Exception as e:
                print(f"⚠️ Error in {name}: {e}")

        if not dfs:
            raise Exception("❌ No data loaded from any sheet")

        combined_df = pd.concat(dfs, ignore_index=True)

        print(f"✅ Combined dataset shape: {combined_df.shape}")

        return combined_df

    # =========================
    # TIME NORMALIZATION
    # =========================
    def normalize_timestamp(self, df):

        def round_time(t):
            if pd.isna(t):
                return t

            sec = t.second

            if sec < 20:
                sec = 0
            elif sec < 40:
                sec = 20
            else:
                sec = 40

            return t.replace(second=sec, microsecond=0)

        df["time"] = df["time"].apply(round_time)

        return df

    # =========================
    # CLEAN DATA (SAFE)
    # =========================
    def clean_data(self, df):

        # Only drop rows where time is missing
        df = df.dropna(subset=["time"])

        # DO NOT drop full rows blindly
        # Just remove duplicates
        df = df.drop_duplicates()

        return df

    # =========================
    # MAIN PIPELINE
    # =========================
    def process(self):

        df = self.load_all_nodes()

        df = self.normalize_timestamp(df)

        df = self.clean_data(df)

        return df


"""
===============================
🔹 FINAL FLOW
===============================

Start / Middle / End Sheets
        ↓
Load + Standardize columns
        ↓
Add node labels
        ↓
Convert numeric safely
        ↓
Normalize time (00, 20, 40)
        ↓
Clean (no data loss)
        ↓
Output → Dashboard / ML

"""