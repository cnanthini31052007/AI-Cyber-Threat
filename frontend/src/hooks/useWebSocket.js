import { useEffect, useRef, useState, useCallback } from 'react';
import { WS_URL } from '../api/client';

const MAX_FEED_ROWS = 50;

export function useWebSocket() {
  const [packets, setPackets] = useState([]);
  const [connected, setConnected] = useState(false);
  const [threatCount, setThreatCount] = useState(0);
  const wsRef  = useRef(null);
  const retry  = useRef(0);
  const idRef  = useRef(0);

  const connect = useCallback(() => {
    const token = localStorage.getItem('token');
    if (!token) return;

    const ws = new WebSocket(`${WS_URL}/ws/traffic`);
    wsRef.current = ws;

    ws.onopen = () => {
      setConnected(true);
      retry.current = 0;
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        const newPacket = { ...data, _id: idRef.current++, _new: true };
        setPackets(prev => [newPacket, ...prev].slice(0, MAX_FEED_ROWS));
        if (data.is_threat) setThreatCount(c => c + 1);
      } catch {}
    };

    ws.onclose = () => {
      setConnected(false);
      // Reconnect with backoff
      const delay = Math.min(1000 * 2 ** retry.current, 30000);
      retry.current++;
      setTimeout(connect, delay);
    };

    ws.onerror = () => ws.close();
  }, []);

  useEffect(() => {
    connect();
    return () => {
      if (wsRef.current) wsRef.current.close();
    };
  }, [connect]);

  const clearFeed = useCallback(() => setPackets([]), []);

  return { packets, connected, threatCount, clearFeed };
}
