import pandas as pd

# Load both files
src = pd.read_excel(r"C:\Users\Siva.Gottumukkala\Downloads\Src_Home_Hardware_Detention_Analysis_MTD_Report.xlsx", sheet_name=0)
tgt = pd.read_excel(r"C:\Users\Siva.Gottumukkala\Downloads\PBI_Home Hardware Detention Analysis MTD Report.xlsx", sheet_name=0)

print("SOURCE:")
print(f"  Shape: {src.shape}")
print(f"  Columns: {list(src.columns)}")
print(f"  Dtypes: {src.dtypes.to_dict()}")
print("\nFirst 3 rows:")
print(src.head(3))

print("\n" + "="*80)
print("\nTARGET:")
print(f"  Shape: {tgt.shape}")
print(f"  Columns: {list(tgt.columns)}")
print(f"  Dtypes: {tgt.dtypes.to_dict()}")
print("\nFirst 3 rows:")
print(tgt.head(3))

# Check if data is actually identical
print("\n" + "="*80)
print("\nROW-BY-ROW COMPARISON:")
for i in range(min(3, len(src), len(tgt))):
    print(f"\nRow {i}:")
    for col in src.columns:
        src_val = src.iloc[i][col]
        tgt_val = tgt.iloc[i][col]
        match = "✓" if str(src_val) == str(tgt_val) else "✗"
        print(f"  {col}: '{src_val}' vs '{tgt_val}' {match}")
