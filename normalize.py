import json
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

# Load the original dataset
with open("dataset.json", "r") as f:
    data = json.load(f)

# Initialize scaler
scaler = MinMaxScaler()

# Normalize trace_data for each entry
normalized_data = []
for entry in data:
    trace_array = pd.DataFrame(entry["trace_data"])
    normalized_trace = scaler.fit_transform(trace_array).flatten().tolist()
    
    normalized_entry = {
        "website": entry["website"],
        "website_index": entry["website_index"],
        "trace_data": normalized_trace  # Overwrite original trace_data with normalized values
    }
    normalized_data.append(normalized_entry)

# Save the normalized data back in the same format
with open("normalized_dataset.json", "w") as f:
    json.dump(normalized_data, f, indent=2)
