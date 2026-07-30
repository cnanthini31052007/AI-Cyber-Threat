"""
ML Data Generator for Cyber Threat Detection System
Generates synthetic network traffic data for training
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "data", "network_traffic.csv")
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

# Attack types and their distribution weights
ATTACK_TYPES = [
    'Normal', 'DDoS', 'BruteForce', 'SQLInjection',
    'Malware', 'Ransomware', 'Phishing', 'PortScan', 'Botnet'
]
WEIGHTS = [0.35, 0.18, 0.10, 0.08, 0.08, 0.07, 0.07, 0.04, 0.03]

PROTOCOLS = ['TCP', 'UDP', 'ICMP', 'HTTP', 'HTTPS', 'DNS', 'FTP', 'SSH']

def generate_ip():
    return f"{np.random.randint(1,255)}.{np.random.randint(0,255)}.{np.random.randint(0,255)}.{np.random.randint(1,255)}"

def generate_features_for_attack(attack_type, n):
    """Generate realistic network features per attack category."""
    data = {}

    if attack_type == 'Normal':
        data['packet_size']          = np.random.normal(512, 200, n).clip(64, 1500)
        data['duration']             = np.random.exponential(0.5, n).clip(0.001, 10)
        data['byte_rate']            = np.random.normal(5000, 2000, n).clip(100, 50000)
        data['packet_rate']          = np.random.normal(20, 10, n).clip(1, 200)
        data['connections_per_sec']  = np.random.normal(5, 3, n).clip(0, 50)
        data['source_port']          = np.random.randint(1024, 65535, n)
        data['destination_port']     = np.random.choice([80, 443, 8080, 3000, 22, 53], n)
        data['protocol']             = np.random.choice(['TCP', 'HTTPS', 'HTTP', 'DNS'], n, p=[0.4, 0.3, 0.2, 0.1])
        data['flags']                = np.random.choice(['SYN', 'ACK', 'PSH-ACK', 'FIN'], n, p=[0.2, 0.5, 0.2, 0.1])

    elif attack_type == 'DDoS':
        data['packet_size']          = np.random.normal(64, 20, n).clip(40, 150)
        data['duration']             = np.random.exponential(0.01, n).clip(0.0001, 0.1)
        data['byte_rate']            = np.random.normal(900000, 100000, n).clip(500000, 1500000)
        data['packet_rate']          = np.random.normal(5000, 1000, n).clip(2000, 15000)
        data['connections_per_sec']  = np.random.normal(800, 200, n).clip(300, 2000)
        data['source_port']          = np.random.randint(1, 65535, n)
        data['destination_port']     = np.random.choice([80, 443, 53], n)
        data['protocol']             = np.random.choice(['UDP', 'TCP', 'ICMP'], n, p=[0.5, 0.3, 0.2])
        data['flags']                = np.random.choice(['SYN', 'SYN-ACK', 'RST'], n, p=[0.6, 0.2, 0.2])

    elif attack_type == 'BruteForce':
        data['packet_size']          = np.random.normal(200, 50, n).clip(100, 500)
        data['duration']             = np.random.normal(0.1, 0.05, n).clip(0.01, 1)
        data['byte_rate']            = np.random.normal(20000, 5000, n).clip(5000, 100000)
        data['packet_rate']          = np.random.normal(150, 50, n).clip(50, 500)
        data['connections_per_sec']  = np.random.normal(100, 30, n).clip(20, 300)
        data['source_port']          = np.random.randint(1024, 65535, n)
        data['destination_port']     = np.random.choice([22, 23, 3389, 21, 5900], n)
        data['protocol']             = np.random.choice(['TCP', 'SSH'], n, p=[0.6, 0.4])
        data['flags']                = np.random.choice(['SYN', 'ACK', 'PSH-ACK'], n, p=[0.5, 0.3, 0.2])

    elif attack_type == 'SQLInjection':
        data['packet_size']          = np.random.normal(1200, 300, n).clip(500, 1500)
        data['duration']             = np.random.normal(2, 1, n).clip(0.1, 10)
        data['byte_rate']            = np.random.normal(8000, 2000, n).clip(1000, 20000)
        data['packet_rate']          = np.random.normal(10, 5, n).clip(1, 50)
        data['connections_per_sec']  = np.random.normal(2, 1, n).clip(0.5, 10)
        data['source_port']          = np.random.randint(1024, 65535, n)
        data['destination_port']     = np.random.choice([80, 443, 8080, 3306], n)
        data['protocol']             = np.random.choice(['HTTP', 'HTTPS', 'TCP'], n, p=[0.5, 0.4, 0.1])
        data['flags']                = np.random.choice(['PSH-ACK', 'ACK'], n, p=[0.7, 0.3])

    elif attack_type == 'Malware':
        data['packet_size']          = np.random.normal(800, 400, n).clip(100, 1500)
        data['duration']             = np.random.normal(5, 2, n).clip(0.5, 30)
        data['byte_rate']            = np.random.normal(15000, 5000, n).clip(1000, 50000)
        data['packet_rate']          = np.random.normal(30, 15, n).clip(5, 100)
        data['connections_per_sec']  = np.random.normal(15, 8, n).clip(1, 60)
        data['source_port']          = np.random.randint(1024, 65535, n)
        data['destination_port']     = np.random.choice([443, 80, 6667, 4444, 1337], n)
        data['protocol']             = np.random.choice(['TCP', 'HTTPS', 'HTTP'], n, p=[0.5, 0.3, 0.2])
        data['flags']                = np.random.choice(['PSH-ACK', 'ACK', 'SYN'], n, p=[0.4, 0.4, 0.2])

    elif attack_type == 'Ransomware':
        data['packet_size']          = np.random.normal(1400, 100, n).clip(1000, 1500)
        data['duration']             = np.random.normal(10, 5, n).clip(1, 60)
        data['byte_rate']            = np.random.normal(500000, 100000, n).clip(100000, 1000000)
        data['packet_rate']          = np.random.normal(500, 100, n).clip(100, 1500)
        data['connections_per_sec']  = np.random.normal(50, 20, n).clip(10, 200)
        data['source_port']          = np.random.randint(1024, 65535, n)
        data['destination_port']     = np.random.choice([443, 80, 8443], n)
        data['protocol']             = np.random.choice(['HTTPS', 'TCP'], n, p=[0.7, 0.3])
        data['flags']                = np.random.choice(['PSH-ACK', 'ACK'], n, p=[0.8, 0.2])

    elif attack_type == 'Phishing':
        data['packet_size']          = np.random.normal(900, 200, n).clip(300, 1500)
        data['duration']             = np.random.normal(3, 1.5, n).clip(0.1, 15)
        data['byte_rate']            = np.random.normal(6000, 2000, n).clip(500, 20000)
        data['packet_rate']          = np.random.normal(8, 4, n).clip(1, 30)
        data['connections_per_sec']  = np.random.normal(3, 2, n).clip(0.5, 15)
        data['source_port']          = np.random.randint(1024, 65535, n)
        data['destination_port']     = np.random.choice([25, 465, 587, 80, 443], n)
        data['protocol']             = np.random.choice(['HTTP', 'HTTPS', 'TCP'], n, p=[0.4, 0.4, 0.2])
        data['flags']                = np.random.choice(['PSH-ACK', 'ACK'], n, p=[0.6, 0.4])

    elif attack_type == 'PortScan':
        data['packet_size']          = np.random.normal(40, 10, n).clip(20, 80)
        data['duration']             = np.random.exponential(0.001, n).clip(0.0001, 0.01)
        data['byte_rate']            = np.random.normal(1000, 500, n).clip(100, 5000)
        data['packet_rate']          = np.random.normal(1000, 300, n).clip(200, 5000)
        data['connections_per_sec']  = np.random.normal(500, 200, n).clip(100, 2000)
        data['source_port']          = np.random.randint(1, 65535, n)
        data['destination_port']     = np.random.randint(1, 65535, n)
        data['protocol']             = np.random.choice(['TCP', 'UDP'], n, p=[0.7, 0.3])
        data['flags']                = np.random.choice(['SYN', 'RST', 'ACK'], n, p=[0.7, 0.2, 0.1])

    elif attack_type == 'Botnet':
        data['packet_size']          = np.random.normal(300, 100, n).clip(50, 800)
        data['duration']             = np.random.normal(1, 0.5, n).clip(0.1, 5)
        data['byte_rate']            = np.random.normal(10000, 3000, n).clip(1000, 40000)
        data['packet_rate']          = np.random.normal(50, 20, n).clip(10, 200)
        data['connections_per_sec']  = np.random.normal(25, 10, n).clip(5, 100)
        data['source_port']          = np.random.randint(1024, 65535, n)
        data['destination_port']     = np.random.choice([6667, 1234, 4444, 8080, 443], n)
        data['protocol']             = np.random.choice(['TCP', 'UDP', 'HTTP'], n, p=[0.5, 0.3, 0.2])
        data['flags']                = np.random.choice(['PSH-ACK', 'ACK', 'SYN'], n, p=[0.4, 0.4, 0.2])

    return data


def generate_dataset(n_samples=15000):
    """Generate the full synthetic dataset."""
    print(f"Generating {n_samples} synthetic network traffic samples...")
    records = []

    for attack_type, weight in zip(ATTACK_TYPES, WEIGHTS):
        n = int(n_samples * weight)
        features = generate_features_for_attack(attack_type, n)

        for i in range(n):
            records.append({
                'source_ip':           generate_ip(),
                'destination_ip':      generate_ip(),
                'source_port':         int(features['source_port'][i]),
                'destination_port':    int(features['destination_port'][i]),
                'protocol':            features['protocol'][i],
                'packet_size':         round(float(features['packet_size'][i]), 2),
                'duration':            round(float(features['duration'][i]), 4),
                'byte_rate':           round(float(features['byte_rate'][i]), 2),
                'packet_rate':         round(float(features['packet_rate'][i]), 2),
                'connections_per_sec': round(float(features['connections_per_sec'][i]), 2),
                'flags':               features['flags'][i],
                'label':               attack_type
            })

    df = pd.DataFrame(records)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)

    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\nDataset saved to: {OUTPUT_PATH}")
    print(f"Total samples:    {len(df)}")
    print(f"\nClass distribution:")
    print(df['label'].value_counts())
    return df


if __name__ == "__main__":
    generate_dataset()
