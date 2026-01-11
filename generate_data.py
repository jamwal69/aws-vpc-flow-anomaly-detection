import pandas as pd
import numpy as np
import random
import time

# 1. SETUP: Define normal behavior vs. attack behavior
def generate_log_data(num_records=1000):
    data = []
    
    # Common ports (HTTP, HTTPS, SSH, DNS)
    common_ports = [80, 443, 22, 53]
    
    for _ in range(num_records):
        # --- Normal Traffic Generator ---
        # Random normal IPs
        src_ip = f"10.0.{random.randint(1,5)}.{random.randint(1,255)}"
        dst_ip = f"172.16.{random.randint(1,5)}.{random.randint(1,255)}"
        
        # Normal traffic usually has legitimate ports and moderate bytes
        src_port = random.randint(1024, 65535) # Ephemeral ports
        dst_port = random.choice(common_ports)
        bytes_transferred = random.randint(100, 5000)
        packets = random.randint(5, 50)
        action = "ACCEPT"
        
        # Timestamps (simulate traffic over the last hour)
        end_time = int(time.time())
        start_time = end_time - random.randint(1, 100) # Duration 1-100s
        
        # --- ATTACK INJECTION (The Anomalies) ---
        # We introduce a 5% chance of an "anomaly" occurring
        if random.random() < 0.05: 
            attack_type = random.choice(['ddos', 'scan', 'exfil'])
            
            if attack_type == 'ddos':
                # DDoS: Huge packets, huge bytes, short duration
                bytes_transferred = random.randint(500000, 1000000)
                packets = random.randint(10000, 50000)
                start_time = end_time - 1 # Happened in 1 second!
                
            elif attack_type == 'scan':
                # Port Scan: Tiny bytes, weird destination port, REJECT action
                dst_port = random.randint(1, 1000) # Trying random ports
                bytes_transferred = 40 # Tiny packet
                packets = 1
                action = "REJECT" # Firewall blocked it
                
            elif attack_type == 'exfil':
                # Data Exfiltration: Massive bytes on a weird port at night
                dst_port = 8888 # unusual port
                bytes_transferred = random.randint(1000000, 5000000)
                packets = random.randint(5000, 10000)

        # Append to list
        data.append([
            2, "123456789012", "eni-123", src_ip, dst_ip, src_port, dst_port, 
            6, packets, bytes_transferred, start_time, end_time, action, "OK"
        ])

    # Convert to DataFrame and save
    columns = ["version", "account_id", "interface_id", "srcaddr", "dstaddr",
               "srcport", "dstport", "protocol", "packets", "bytes", 
               "start", "end", "action", "log_status"]
    
    df = pd.DataFrame(data, columns=columns)
    df.to_csv("vpc_flow_logs.csv", index=False, sep=" ")
    print(f"Generated {num_records} logs with hidden anomalies.")

if __name__ == "__main__":
    generate_log_data(2000)