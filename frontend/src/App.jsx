import React, { useState, useEffect } from 'react';
import axios from 'axios';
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

const API_BASE_URL = "http://localhost:5000/api";

const App = () => {
  const [stats, setStats] = useState({ 
    total: 0, 
    violations: 0, 
    compliance: 100, 
    hourly_trends: {}, 
    distribution: {} 
  });
  const [logs, setLogs] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);

  const fetchDashboardData = async () => {
    try {
      const [statsRes, logsRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/stats`),
        axios.get(`${API_BASE_URL}/logs?limit=15`)
      ]);
      setStats(statsRes.data);
      setLogs(logsRes.data);
      setLoading(false);
    } catch (err) {
      console.error("Link to Backend is currently down.");
    }
  };

  useEffect(() => {
    fetchDashboardData();
    const interval = setInterval(fetchDashboardData, 3000); // Polling every 3s
    return () => clearInterval(interval);
  }, []);

  const barChartData = {
    labels: Object.keys(stats.hourly_trends).reverse() || [],
    datasets: [{
      label: 'Hourly Violations',
      data: Object.values(stats.hourly_trends).reverse() || [],
      backgroundColor: '#6366f1',
      borderRadius: 8,
    }]
  };

  const pieChartData = {
    labels: Object.keys(stats.distribution) || [],
    datasets: [{
      data: Object.values(stats.distribution) || [],
      backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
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
          <p style={{ color: '#94a3b8', marginTop: '0.5rem' }}>Enterprise Safety Compliance System</p>
        </div>
        <div className="stat-card" style={{ padding: '0.8rem 1.5rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <div className="pulse-icon"></div>
          <span style={{ fontWeight: 600 }}>SYSTEM LIVE</span>
        </div>
      </header>

      <div className="summary-grid">
        <div className="stat-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', color: '#818cf8' }}>
            <span>TOTAL DETECTIONS</span>
            <Users size={20} />
          </div>
          <h2 style={{ fontSize: '2.5rem', margin: '1rem 0 0.5rem 0' }}>{stats.total}</h2>
          <span style={{ color: '#94a3b8', fontSize: '0.85rem' }}>Across all cameras</span>
        </div>
        <div className="stat-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', color: '#ef4444' }}>
            <span>SAFETY VIOLATIONS</span>
            <AlertOctagon size={20} />
          </div>
          <h2 style={{ fontSize: '2.5rem', margin: '1rem 0 0.5rem 0', color: '#f87171' }}>{stats.violations}</h2>
          <span style={{ color: '#94a3b8', fontSize: '0.85rem' }}>Requires immediate attention</span>
        </div>
        <div className="stat-card" style={{ borderBottom: `4px solid ${stats.compliance > 90 ? '#10b981' : '#f59e0b'}` }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', color: '#10b981' }}>
            <span>COMPLIANCE RATE</span>
            <ShieldCheck size={20} />
          </div>
          <h2 style={{ fontSize: '2.5rem', margin: '1rem 0 0.5rem 0', color: '#34d399' }}>{stats.compliance}%</h2>
          <div style={{ width: '100%', height: '8px', background: '#334155', borderRadius: '4px', marginTop: '1rem' }}>
            <div style={{ width: `${stats.compliance}%`, height: '100%', background: '#10b981', borderRadius: '4px' }}></div>
          </div>
        </div>
      </div>

      <div className="main-content">
        <div className="video-container">
          <div style={{ position: 'absolute', top: '1.5rem', left: '1.5rem', zIndex: 10, background: 'rgba(0,0,0,0.6)', padding: '0.5rem 1rem', borderRadius: '0.75rem', backdropFilter: 'blur(5px)' }}>
            <span style={{ fontSize: '0.8rem', fontWeight: 700, letterSpacing: '1px' }}>MAIN_HALL_CAM_01</span>
          </div>
          <img 
            src="http://localhost:5000/video_feed" 
            className="video-stream" 
            alt="Safety Feed"
            onError={(e) => { e.target.src = 'https://via.placeholder.com/1280x720?text=Awaiting+Camera+Signal...'; }}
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
            <h4 style={{ marginBottom: '1rem', color: '#94a3b8' }}>Violation Trends</h4>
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
                className="search-input"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
              <button 
                onClick={fetchDashboardData}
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
            {logs.filter(l => l.name.toLowerCase().includes(search.toLowerCase())).map((log) => (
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
          </tbody>
        </table>
      </section>
    </div>
  );
};

export default App;
