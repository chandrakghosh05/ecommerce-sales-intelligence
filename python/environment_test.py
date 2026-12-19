import sys
import pandas as pd
import numpy as np
import faker
import sqlalchemy
import psycopg2
import openpyxl


print("=" * 45)
print("DATAPILOT ANALYTICS")
print("Environment Verification")
print("=" * 45)

print("Python:", sys.version.split()[0])
print("Pandas:", pd.__version__)
print("NumPy:", np.__version__)
print("SQLAlchemy:", sqlalchemy.__version__)
print("Psycopg2:", psycopg2.__version__)
print("OpenPyXL:", openpyxl.__version__)

print("\nTesting DataFrame creation...")

data = {
"product": ["Laptop", "Phone", "Tablet"],
"sales": [1200, 800, 500]
}

df = pd.DataFrame(data)

print(df)
print("\nTotal sales:", df["sales"].sum())

print("\nAll environment checks passed!")