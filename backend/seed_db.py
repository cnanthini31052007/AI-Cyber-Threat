"""
Database seeder — populates the DB with realistic historical threat data
Run: python seed_db.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import random
from datetime import datetime, timedelta
from app.core.database import init_db, SessionLocal
from app.models.models import User, NetworkPacket, Threat, Alert
from app.core.security import hash_password
from app.services.threat_service import _random_packet_data
from app.ml.predictor import predictor, SEVERITY_MAP

random.seed(2024)

ATTACK_TYPES = ['Normal', 'DDoS', 'BruteForce', 'SQLInjection', 'Malware',
                'Ransomware', 'Phishing', 'PortScan', 'Botnet']
WEIGHTS      = [0.40, 0.15, 0.10, 0.08, 0.08, 0.07, 0.06, 0.03, 0.03]


def seed():
    print("Initializing database...")
    init_db()

    db = SessionLocal()
    try:
        # ── Admin user
        if not db.query(User).filter(User.username == "admin").first():
            db.add(User(
                username="admin",
                email="admin@cybershield.ai",
                hashed_password=hash_password("CyberAdmin@2024"),
                role="admin"
            ))
            db.commit()
            print("[+] Admin user created.")

        # ── Historical packets + threats (last 7 days)
        existing_pkts = db.query(NetworkPacket).count()
        if existing_pkts >= 1000:
            print(f"[SKIP] Database already has {existing_pkts} packets.")
            return

        print("Seeding 2000 historical records (last 7 days)...")
        N = 2000
        now = datetime.utcnow()

        for i in range(N):
            # Random timestamp in last 7 days
            ts = now - timedelta(
                days=random.uniform(0, 7),
                hours=random.uniform(0, 23),
                minutes=random.uniform(0, 59)
            )

            attack_type = random.choices(ATTACK_TYPES, weights=WEIGHTS)[0]
            pkt_data    = _random_packet_data(attack_type)

            pkt = NetworkPacket(
                timestamp=ts,
                source_ip=pkt_data['source_ip'],
                destination_ip=pkt_data['destination_ip'],
                source_port=pkt_data['source_port'],
                destination_port=pkt_data['destination_port'],
                protocol=pkt_data['protocol'],
                packet_size=pkt_data['packet_size'],
                duration=pkt_data['duration'],
                byte_rate=pkt_data['byte_rate'],
                packet_rate=pkt_data['packet_rate'],
                connections_per_sec=pkt_data['connections_per_sec'],
                flags=pkt_data['flags'],
                is_analyzed=True
            )
            db.add(pkt)
            db.flush()

            if attack_type != 'Normal':
                result = predictor.predict(pkt_data)
                severity = SEVERITY_MAP.get(attack_type, 'Medium')

                threat = Threat(
                    packet_id=pkt.id,
                    timestamp=ts,
                    source_ip=pkt_data['source_ip'],
                    destination_ip=pkt_data['destination_ip'],
                    source_port=pkt_data['source_port'],
                    destination_port=pkt_data['destination_port'],
                    protocol=pkt_data['protocol'],
                    attack_type=attack_type,
                    severity=severity,
                    confidence_score=result['confidence_score'],
                    ml_model=result['ml_model'],
                    packet_size=pkt_data['packet_size'],
                    byte_rate=pkt_data['byte_rate'],
                    packet_rate=pkt_data['packet_rate'],
                    is_resolved=random.random() < 0.3
                )
                db.add(threat)
                db.flush()

                if severity in ('High', 'Critical') and random.random() < 0.7:
                    db.add(Alert(
                        threat_id=threat.id,
                        timestamp=ts,
                        alert_type='ui',
                        message=f"[{severity}] {attack_type} from {pkt_data['source_ip']} → port {pkt_data['destination_port']}",
                        severity=severity,
                        is_read=random.random() < 0.5,
                        is_sent=True
                    ))

            if (i + 1) % 200 == 0:
                db.commit()
                print(f"  [{i+1}/{N}] committed...")

        db.commit()
        print(f"\n[DONE] Seeded {N} packets.")
        print(f"  Threats: {db.query(Threat).count()}")
        print(f"  Alerts:  {db.query(Alert).count()}")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
