# AWS VPC Flow Log Anomaly Detection

## Project Overview
This project implements a Security Operations Center (SOC) pipeline to detect network anomalies in AWS VPC Flow Logs. It utilizes Machine Learning (Isolation Forest) to identify potential threats such as DDoS attacks, Port Scans, and Data Exfiltration without relying on signature-based detection.

## Architecture
1.  **Ingestion:** Python scripts parse raw VPC Flow Logs.
2.  **Analysis:** Scikit-learn (Isolation Forest) analyzes traffic features (`bytes`, `packets`, `duration`).
3.  **Storage:** Processed logs and anomaly scores are indexed in Elasticsearch.
4.  **Visualization:** Kibana dashboard provides real-time threat intelligence.

## Setup Instructions

### Prerequisites
* Python 3.8+
* Docker & Docker Compose

### Installation
1.  **Start the Infrastructure:**
    ```bash
    docker-compose up -d
    ```
2.  **Install Python Dependencies:**
    ```bash
    pip install pandas scikit-learn elasticsearch
    ```

### Usage
1.  **Generate Simulation Data:**
    (Optional: Creates dummy logs with hidden attacks)
    ```bash
    python generate_data.py
    ```
2.  **Run Analysis:**
    ```bash
    python detect_anomalies.py
    ```
3.  **View Dashboard:**
    Open Kibana at http://localhost:5601 to view the threat timeline and attack vectors.

## Methodology
The model uses an Unsupervised Learning approach (Isolation Forest). By analyzing numerical features (`packets`, `bytes`, `duration`), the model isolates outliers that deviate statistically from standard network behavior.
* **Contamination Factor:** Set to 5% based on simulated threat landscape.
* **Key Features:** Destination Port (to detect scanning), Bytes Transferred (to detect exfiltration).