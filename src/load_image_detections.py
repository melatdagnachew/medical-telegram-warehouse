import pandas as pd
import psycopg2

df = pd.read_csv("data/processed/detections.csv")

conn = psycopg2.connect(
    host="localhost",
    database="medicalwarehouse",
    user="postgres",
    password="postgres",
    port=5432
)

cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS raw.image_detections (
    image_path TEXT,
    message_id TEXT,
    detected_object TEXT,
    confidence_score FLOAT,
    image_category TEXT
)
""")

for _, row in df.iterrows():
    cur.execute("""
        INSERT INTO raw.image_detections VALUES (%s,%s,%s,%s,%s)
    """, (
        row.image_path,
        row.message_id,
        row.detected_object,
        row.confidence_score,
        row.image_category
    ))

conn.commit()
cur.close()
conn.close()

print("Image detections loaded successfully")
