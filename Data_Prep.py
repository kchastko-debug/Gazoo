import pandas as pd
import numpy as np
from scipy.interpolate import interp1d


file_path = "R2_barber_telemetry_data.csv"
try:
  telem = pd.read_csv(file_path)
except FileNotFoundError:
  print(f"Error: File not found at {file_path}")
# Initialize an empty DataFrame if the file isn't found to allow
# the rest of the script to run without crashing, though results will be empty.
telem = pd.DataFrame()

if not telem.empty:
  # --- 2. Initial Data Processing 
  
  def nin(a, b):
  return ~a.isin(b)


telem_clean = (
  telem[['vehicle_id', 'lap', 'timestamp', 'telemetry_name', 'telemetry_value']]
  .sort_values(by=['vehicle_id', 'timestamp'])
 
  .assign(
    flag=lambda df: df.groupby('vehicle_id')['timestamp'].transform(
      lambda x: pd.factorize(x)[0] + 1
    )
  )
  # distinct(..., .keep_all = TRUE)
  # drop_duplicates keeps the first occurrence by default (same as keep_all = TRUE)
  .drop_duplicates(subset=['vehicle_id', 'lap', 'timestamp', 'telemetry_name'])
  # pivot_wider
  .pivot(
    index=['vehicle_id', 'lap', 'timestamp', 'flag'],
    columns='telemetry_name',
    values='telemetry_value'
  )
  .reset_index()
  .rename_axis(None, axis=1) # Clean up the column names index
)

for col in ['lap']:
  if col in telem_clean.columns:
  telem_clean[col] = pd.to_numeric(telem_clean[col], errors='coerce')

# filter(vehicle_id %nin% c("GR86-004-78","GR86-013-80"))
telem_clean = telem_clean[nin(telem_clean['vehicle_id'], ["GR86-004-78", "GR86-013-80"])]

# --- 3. Cleaning and Dropping NULLs (telem_clean Modification) ---

# Replace "NULL" strings with NaN
telem_clean = telem_clean.replace("NULL", np.nan)

# Convert potentially numeric columns to numeric, coercing errors to NaN
numeric_cols = [col for col in telem_clean.columns if col not in ['vehicle_id', 'timestamp']]
telem_clean[numeric_cols] = telem_clean[numeric_cols].apply(pd.to_numeric, errors='coerce')

# drop_na(VBOX_Long_Minutes)
if 'VBOX_Long_Minutes' in telem_clean.columns:
  telem_clean = telem_clean.dropna(subset=['VBOX_Long_Minutes'])
else:
  print("Warning: 'VBOX_Long_Minutes' column not found for NA drop.")

# distinct(vehicle_id,lap,VBOX_Long_Minutes,.keep_all = TRUE)
telem_clean = telem_clean.drop_duplicates(
  subset=['vehicle_id', 'lap', 'VBOX_Long_Minutes'],
  keep='first'
)

# --- 5. Write File ---

# R code equivalent:
# write.csv(GR86002000_2,"C:/Users/DSET-6/Downloads/results/Maps/Barber_Race2_Telem.csv")
output_path = "Barber_Race2_Telem.csv"
GR86002000_2.to_csv(output_path, index=False)
print(f"Data saved to {output_path}")

