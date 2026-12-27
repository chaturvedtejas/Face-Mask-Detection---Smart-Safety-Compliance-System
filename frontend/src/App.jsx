import React, { useState, useEffect } from 'react';
import { 
  ShieldCheck, 
  AlertOctagon, 
  Users, 
  Activity, 
  Search,
  RefreshCw
} from 'lucide-react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
} from 'chart.js';
import { Bar, Pie } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const getJson = async (path) => {
  const answer = await fetch(path);
  if (!answer.ok) throw new Error(`HTTP ${answer.status}`);
  return answer.json();
};

const STATUS_COLORS = { 'Proper Mask': '#10b981', 'Improper Mask': '#f59e0b', 'No Mask': '#ef4444' };

const App = () => {
  const [stats, setStats] = useState({ 
    total: 0, 
    violations: 0, 
    compliance: null, 
    hourly_trends: {}, 
    distribution: {} 
  });
  const [logs, setLogs] = useState([]);
  const [search, setSearch] = useState('');
  const [online, setOnline] = useState(null);

  const refresh = async (person) => {
    try {
      const [newStats, newLogs] = await Promise.all([
        getJson('/api/stats'),
        getJson(`/api/logs?limit=15&person=${encodeURIComponent(person)}`),
      ]);
      setStats(newStats);
      setLogs(newLogs);
      setOnline(true);
    } catch {
      setOnline(false);
    }
  };

  // Load now and every 3 seconds. The search runs on the server, so it covers all saved results.
  useEffect(() => {
    const first = setTimeout(() => refresh(search), 200);
    const interval = setInterval(() => refresh(search), 3000);
    return () => { clearTimeout(first); clearInterval(interval); };
  }, [search]);

  const live = online && stats.camera_connected;
  const status = online === null ? 'CONNECTING' : !online ? 'SERVER OFFLINE' : live ? 'SYSTEM LIVE' : 'NO CAMERA';
  const labels = Object.keys(stats.distribution);

  const barChartData = {
    labels: Object.keys(stats.hourly_trends),
    datasets: [{
      label: 'Violations',
      data: Object.values(stats.hourly_trends),
      backgroundColor: '#6366f1',
      borderRadius: 8,
    }]
  };

  const pieChartData = {
    labels: labels,
    datasets: [{
      data: Object.values(stats.distribution),
      backgroundColor: labels.map((label) => STATUS_COLORS[label]),
      borderWidth: 0,
    }]
  };

  const getStatusClass = (status) => {
    if (status === 'Proper Mask') return 'status-proper';
    if (status === 'Improper Mask') return 'status-improper';
    return 'status-none';
  };

  return (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <div className="header-title">
          <h1>Smart Safety AI</h1>
          <p style={{ color: '#94a3b8', marginTop: '0.5rem' }}>Face mask checks from your camera</p>
        </div>
        <div className="stat-card" style={{ padding: '0.8rem 1.5rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
          {live && <div className="pulse-icon"></div>}
          <span role="status" style={{ fontWeight: 600 }}>{status}</span>
        </div>
      </header>

      <div className="summary-grid">
        <div className="stat-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', color: '#818cf8' }}>
            <span>TOTAL DETECTIONS</span>
            <Users size={20} />
          </div>
          <h2 style={{ fontSize: '2.5rem', margin: '1rem 0 0.5rem 0' }}>{stats.total}</h2>
          <span style={{ color: '#94a3b8', fontSize: '0.85rem' }}>Since the first start</span>
        </div>
        <div className="stat-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', color: '#ef4444' }}>
            <span>SAFETY VIOLATIONS</span>
            <AlertOctagon size={20} />
          </div>
          <h2 style={{ fontSize: '2.5rem', margin: '1rem 0 0.5rem 0', color: '#f87171' }}>{stats.violations}</h2>
          <span style={{ color: '#94a3b8', fontSize: '0.85rem' }}>Improper or no mask</span>
        </div>
        <div className="stat-card" style={{ borderBottom: `4px solid ${stats.compliance > 90 ? '#10b981' : '#f59e0b'}` }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', color: '#10b981' }}>
            <span>COMPLIANCE RATE</span>
            <ShieldCheck size={20} />
          </div>
          <h2 style={{ fontSize: '2.5rem', margin: '1rem 0 0.5rem 0', color: '#34d399' }}>{stats.compliance === null ? '—' : `${stats.compliance}%`}</h2>
          <div style={{ width: '100%', height: '8px', background: '#334155', borderRadius: '4px', marginTop: '1rem' }}>
            <div style={{ width: `${stats.compliance ?? 0}%`, height: '100%', background: '#10b981', borderRadius: '4px' }}></div>
          </div>
        </div>
      </div>

      <div className="main-content">
        <div className="video-container">
          <div style={{ position: 'absolute', top: '1.5rem', left: '1.5rem', zIndex: 10, background: 'rgba(0,0,0,0.6)', padding: '0.5rem 1rem', borderRadius: '0.75rem', backdropFilter: 'blur(5px)' }}>
            <span style={{ fontSize: '0.8rem', fontWeight: 700, letterSpacing: '1px' }}>LIVE CAMERA</span>
          </div>
          <img 
            src="/video_feed" 
            className="video-stream" 
            alt="Safety Feed"
          />
        </div>

        <div className="charts-panel">
          <div className="chart-card">
            <h4 style={{ marginBottom: '1rem', color: '#94a3b8' }}>Status Distribution</h4>
            <div style={{ height: '200px', display: 'flex', justifyContent: 'center' }}>
              <Pie data={pieChartData} options={{ maintainAspectRatio: false }} />
            </div>
          </div>
          <div className="chart-card">
            <h4 style={{ marginBottom: '1rem', color: '#94a3b8' }}>Violations by hour today</h4>
            <div style={{ height: '200px' }}>
              <Bar data={barChartData} options={{ maintainAspectRatio: false, scales: { y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } } } }} />
            </div>
          </div>
        </div>
      </div>

      <section className="logs-section">
        <div className="table-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <Activity size={20} color="#818cf8" />
            <h3 style={{ margin: 0 }}>Incident Logs</h3>
          </div>
          <div style={{ display: 'flex', gap: '1rem' }}>
             <input 
                type="text" 
                placeholder="Search by name..."
                aria-label="Search by name" 
                className="search-input"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
              <button 
                onClick={() => refresh(search)}
                aria-label="Refresh"
                style={{ background: '#1e293b', border: '1px solid #334155', color: 'white', padding: '0.75rem', borderRadius: '1rem', cursor: 'pointer' }}>
                <RefreshCw size={20} />
              </button>
          </div>
        </div>

        <table className="compliance-table">
          <thead>
            <tr>
              <th>IDENTITY</th>
              <th>MASK STATUS</th>
              <th>CONFIDENCE</th>
              <th>TIMESTAMP</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log) => (
              <tr key={log.id}>
                <td style={{ fontWeight: 600 }}>{log.name}</td>
                <td>
                  <span className={`status-badge ${getStatusClass(log.mask_status)}`}>
                    {log.mask_status}
                  </span>
                </td>
                <td>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <div style={{ width: '40px', height: '4px', background: '#334155', borderRadius: '2px' }}>
                      <div style={{ width: `${log.confidence * 100}%`, height: '100%', background: '#818cf8', borderRadius: '2px' }}></div>
                    </div>
                    {(log.confidence * 100).toFixed(1)}%
                  </div>
                </td>
                <td style={{ color: '#94a3b8', fontSize: '0.85rem' }}>{log.timestamp}</td>
              </tr>
            ))}
            {logs.length === 0 && <tr><td colSpan={4}>No results yet.</td></tr>}
          </tbody>
        </table>
      </section>
    </div>
  );
};

export default App;
