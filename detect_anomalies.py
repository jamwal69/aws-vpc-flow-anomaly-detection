import pandas as pd
from sklearn.ensemble import IsolationForest
from elasticsearch import Elasticsearch, helpers
from datetime import datetime

# 1. SETUP CONNECTIONS
# If you used the docker-compose above, this URL is correct.
es = Elasticsearch("http://localhost:9200") 
INDEX_NAME = "vpc-flow-ml"

# 2. LOAD & PREPARE DATA
print("Loading data...")
# AWS logs use space as a separator
df = pd.read_csv("vpc_flow_logs.csv", sep=" ")

# Create a 'duration' feature (End - Start)
# Short duration + High Bytes = Suspicious
df['duration'] = df['end'] - df['start']

# Select features for the AI
# We pick features that describe 'Behavior', not identity.
features = ['packets', 'bytes', 'duration', 'dstport']
X = df[features]

# 3. TRAIN THE MODEL (Unsupervised Learning)
print("Training AI model...")
# contamination=0.05 means we guess 5% of data is bad (matches our generator)
model = IsolationForest(contamination=0.05, random_state=42)
model.fit(X)

# 4. PREDICT
# The model gives -1 for Anomaly, 1 for Normal
df['anomaly_score'] = model.decision_function(X)
df['prediction'] = model.predict(X)

# Let's make it readable: "Anomaly" or "Normal"
df['type'] = df['prediction'].apply(lambda x: 'Anomaly' if x == -1 else 'Normal')

# 5. UPLOAD TO ELASTICSEARCH
print("Uploading to Kibana...")

def generate_elastic_docs(dataframe):
    for _, row in dataframe.iterrows():
        doc = row.to_dict()
        # Kibana needs a proper date format to show graphs
        doc['@timestamp'] = datetime.fromtimestamp(row['start']).isoformat()
        yield {
            "_index": INDEX_NAME,
            "_source": doc
        }

# Bulk upload is faster than sending one by one
helpers.bulk(es, generate_elastic_docs(df))
print("Done! Go to Kibana to see the results.")
