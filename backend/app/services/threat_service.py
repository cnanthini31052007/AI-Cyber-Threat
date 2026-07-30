"""
Threat Service — Business logic for threat management
"""

import random
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, cast, Date

from app.models.models import Threat, Alert, NetworkPacket
from app.ml.predictor import predictor


ATTACK_TYPES = ['Normal', 'DDoS', 'BruteForce', 'SQLInjection', 'Malware',
                'Ransomware', 'Phishing', 'PortScan', 'Botnet']
PROTOCOLS    = ['TCP', 'UDP', 'ICMP', 'HTTP', 'HTTPS', 'DNS', 'SSH']
FLAGS        = ['SYN', 'ACK', 'PSH-ACK', 'FIN', 'RST', 'SYN-ACK']
SEVERITY_ORDER = {'Low': 1, 'Medium': 2, 'High': 3, 'Critical': 4}


def _random_ip():
    return f"{random.randint(1,254)}.{random.randint(0,254)}.{random.randint(0,254)}.{random.randint(1,254)}"


def _random_packet_data(attack_type: Optional[str] = None) -> Dict[str, Any]:
    """Generate a random packet with realistic features."""
    rng = random.random()

    if attack_type is None:
        weights = [0.40, 0.15, 0.10, 0.08, 0.08, 0.07, 0.06, 0.03, 0.03]
        attack_type = random.choices(ATTACK_TYPES, weights=weights)[0]

    feature_map = {
        'Normal':       dict(packet_size=random.randint(256, 1400), byte_rate=random.uniform(1000, 30000),
                             packet_rate=random.uniform(5, 100), conn=random.uniform(1, 20),
                             dst_port=random.choice([80, 443, 8080, 3000, 53])),
        'DDoS':         dict(packet_size=random.randint(40, 80), byte_rate=random.uniform(500000, 1200000),
                             packet_rate=random.uniform(3000, 12000), conn=random.uniform(400, 1500),
                             dst_port=random.choice([80, 443, 53])),
        'BruteForce':   dict(packet_size=random.randint(100, 400), byte_rate=random.uniform(8000, 60000),
                             packet_rate=random.uniform(80, 400), conn=random.uniform(60, 250),
                             dst_port=random.choice([22, 3389, 21, 23])),
        'SQLInjection': dict(packet_size=random.randint(800, 1500), byte_rate=random.uniform(2000, 15000),
                             packet_rate=random.uniform(2, 30), conn=random.uniform(0.5, 8),
                             dst_port=random.choice([80, 443, 3306, 8080])),
        'Malware':      dict(packet_size=random.randint(200, 1400), byte_rate=random.uniform(5000, 40000),
                             packet_rate=random.uniform(10, 80), conn=random.uniform(5, 50),
                             dst_port=random.choice([443, 4444, 6666, 8888])),
        'Ransomware':   dict(packet_size=random.randint(1200, 1500), byte_rate=random.uniform(300000, 900000),
                             packet_rate=random.uniform(200, 1000), conn=random.uniform(20, 150),
                             dst_port=random.choice([443, 80, 8443])),
        'Phishing':     dict(packet_size=random.randint(400, 1200), byte_rate=random.uniform(2000, 12000),
                             packet_rate=random.uniform(3, 20), conn=random.uniform(1, 10),
                             dst_port=random.choice([25, 465, 587, 80])),
        'PortScan':     dict(packet_size=random.randint(20, 60), byte_rate=random.uniform(200, 3000),
                             packet_rate=random.uniform(500, 4000), conn=random.uniform(200, 1500),
                             dst_port=random.randint(1, 65535)),
        'Botnet':       dict(packet_size=random.randint(100, 600), byte_rate=random.uniform(3000, 30000),
                             packet_rate=random.uniform(20, 150), conn=random.uniform(10, 80),
                             dst_port=random.choice([6667, 1234, 4444, 8080])),
    }

    f = feature_map.get(attack_type, feature_map['Normal'])
    return {
        'source_ip':           _random_ip(),
        'destination_ip':      _random_ip(),
        'source_port':         random.randint(1024, 65535),
        'destination_port':    f['dst_port'],
        'protocol':            random.choice(PROTOCOLS),
        'packet_size':         f['packet_size'],
        'duration':            round(random.uniform(0.001, 10), 4),
        'byte_rate':           round(f['byte_rate'], 2),
        'packet_rate':         round(f['packet_rate'], 2),
        'connections_per_sec': round(f['conn'], 2),
        'flags':               random.choice(FLAGS),
    }


def simulate_and_classify(db: Session) -> Optional[Dict[str, Any]]:
    """Generate a random packet, classify it, persist if threat."""
    pkt_data = _random_packet_data()
    result   = predictor.predict(pkt_data)

    # Save packet
    pkt = NetworkPacket(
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

    threat_record = None
    if result['attack_type'] != 'Normal':
        threat = Threat(
            packet_id=pkt.id,
            source_ip=pkt_data['source_ip'],
            destination_ip=pkt_data['destination_ip'],
            source_port=pkt_data['source_port'],
            destination_port=pkt_data['destination_port'],
            protocol=pkt_data['protocol'],
            attack_type=result['attack_type'],
            severity=result['severity'],
            confidence_score=result['confidence_score'],
            ml_model=result['ml_model'],
            packet_size=pkt_data['packet_size'],
            byte_rate=pkt_data['byte_rate'],
            packet_rate=pkt_data['packet_rate'],
        )
        db.add(threat)
        db.flush()

        # Create alert for high severity
        if result['severity'] in ('High', 'Critical'):
            alert = Alert(
                threat_id=threat.id,
                alert_type='ui',
                message=f"[{result['severity']}] {result['attack_type']} detected from {pkt_data['source_ip']} → port {pkt_data['destination_port']}",
                severity=result['severity'],
                is_sent=True
            )
            db.add(alert)

        threat_record = {**result, **pkt_data, 'threat_id': threat.id}

    db.commit()
    return threat_record


def get_dashboard_stats(db: Session) -> Dict[str, Any]:
    total_packets    = db.query(NetworkPacket).count()
    threats_detected = db.query(Threat).count()
    safe_traffic     = max(0, total_packets - threats_detected)
    high_risk        = db.query(Threat).filter(Threat.severity == 'High').count()
    critical         = db.query(Threat).filter(Threat.severity == 'Critical').count()

    # Packets added in last minute (for ppm metric)
    one_min_ago = datetime.utcnow() - timedelta(minutes=1)
    recent_pkts = db.query(NetworkPacket).filter(NetworkPacket.timestamp >= one_min_ago).count()

    threat_rate = (threats_detected / total_packets * 100) if total_packets else 0

    return {
        'total_packets':    total_packets,
        'safe_traffic':     safe_traffic,
        'threats_detected': threats_detected,
        'high_risk_attacks': high_risk,
        'critical_attacks': critical,
        'threat_rate':      round(threat_rate, 2),
        'packets_per_minute': recent_pkts,
    }


def get_attack_distribution(db: Session) -> List[Dict]:
    rows = (
        db.query(Threat.attack_type, func.count(Threat.id).label('count'))
        .group_by(Threat.attack_type)
        .order_by(desc('count'))
        .all()
    )
    total = sum(r.count for r in rows) or 1
    return [
        {'attack_type': r.attack_type, 'count': r.count, 'percentage': round(r.count / total * 100, 2)}
        for r in rows
    ]


def get_threat_trend(db: Session, days: int = 7) -> List[Dict]:
    results = []
    for i in range(days - 1, -1, -1):
        day_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=i)
        day_end   = day_start + timedelta(days=1)

        threats  = db.query(Threat).filter(Threat.timestamp >= day_start, Threat.timestamp < day_end).count()
        packets  = db.query(NetworkPacket).filter(NetworkPacket.timestamp >= day_start, NetworkPacket.timestamp < day_end).count()
        safe     = max(0, packets - threats)

        results.append({
            'date':    day_start.strftime('%b %d'),
            'threats': threats,
            'safe':    safe,
        })
    return results


def get_top_ips(db: Session, limit: int = 10) -> List[Dict]:
    rows = (
        db.query(Threat.source_ip, func.count(Threat.id).label('count'))
        .group_by(Threat.source_ip)
        .order_by(desc('count'))
        .limit(limit)
        .all()
    )
    result = []
    for r in rows:
        attack_types = [
            t.attack_type for t in
            db.query(Threat.attack_type).filter(Threat.source_ip == r.source_ip)
            .distinct().limit(3).all()
        ]
        result.append({'ip': r.source_ip, 'count': r.count, 'attack_types': attack_types})
    return result


def get_top_ports(db: Session, limit: int = 10) -> List[Dict]:
    rows = (
        db.query(Threat.destination_port, Threat.protocol, func.count(Threat.id).label('count'))
        .group_by(Threat.destination_port, Threat.protocol)
        .order_by(desc('count'))
        .limit(limit)
        .all()
    )
    return [{'port': r.destination_port, 'protocol': r.protocol or 'TCP', 'count': r.count} for r in rows]


def get_threats_paginated(
    db: Session,
    page: int = 1,
    page_size: int = 20,
    attack_type: Optional[str] = None,
    severity: Optional[str] = None,
    search: Optional[str] = None
) -> Dict:
    query = db.query(Threat)

    if attack_type:
        query = query.filter(Threat.attack_type == attack_type)
    if severity:
        query = query.filter(Threat.severity == severity)
    if search:
        query = query.filter(
            (Threat.source_ip.contains(search)) |
            (Threat.destination_ip.contains(search)) |
            (Threat.attack_type.contains(search))
        )

    total = query.count()
    items = query.order_by(desc(Threat.timestamp)).offset((page - 1) * page_size).limit(page_size).all()

    return {
        'items':       items,
        'total':       total,
        'page':        page,
        'page_size':   page_size,
        'total_pages': max(1, -(-total // page_size))
    }
