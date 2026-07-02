from ultralytics import YOLO
from pathlib import Path
import pandas as pd

# Load YOLOv8 nano model
model = YOLO("yolov8n.pt")

image_dir = Path("data/raw/images")
output_csv = Path("data/processed/detections.csv")

results_list = []


def classify_image(detections):
    classes = set(detections)

    has_person = "person" in classes
    has_product = any(x in classes for x in ["bottle", "cup", "cell phone", "perfume", "book", "package"])

    if has_person and has_product:
        return "promotional"
    elif has_product and not has_person:
        return "product_display"
    elif has_person and not has_product:
        return "lifestyle"
    else:
        return "other"

for image_path in image_dir.rglob("*.jpg"):
    results = model(image_path)

    detected_objects = []

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0])
            class_name = model.names[class_id]
            confidence = float(box.conf[0])

            detected_objects.append(class_name)

            results_list.append({
                "image_path": str(image_path),
                "message_id": image_path.stem,
                "detected_object": class_name,
                "confidence_score": round(confidence, 4)
            })

    image_category = classify_image(detected_objects)

    for r in results_list:
        if r["image_path"] == str(image_path):
            r["image_category"] = image_category

df = pd.DataFrame(results_list)
df.to_csv(output_csv, index=False)

print(f"\nSaved {len(df)} detections to {output_csv}")
