import React, { useEffect, useState } from 'react';
import { CategoryScale, Chart, LineElement, LinearScale, PointElement, Tooltip } from 'chart.js';
import { Line } from 'react-chartjs-2';
import api, { errMsg } from '../lib/api';

Chart.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip);

const lead = (h) => (h === null ? 'Missed' : h >= 0 ? `${h} h before` : `${-h} h after start`);

export default function RealDataPage() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [name, setName] = useState('PCA reconstruction');

  useEffect(() => {
    api.get('/api/real-data').then((r) => setData(r.data)).catch((e) => setError(errMsg(e)));
  }, []);

  if (error) return <p role="alert">{error}</p>;
  if (!data) return <p>Loading results…</p>;
  const series = data.series[name];

  return (
    <div style={{ display: 'grid', gap: 16, minWidth: 0 }}>
      <p>Real metro train compressor data ({data.dataset}). Tested from April 2020 against 4 reported air leaks.
        This is a replay of past data, separate from the simulated dashboard.</p>

      <div style={{ overflowX: 'auto' }}>
        <table className="table">
          <thead><tr><th>Method</th><th>Failures caught</th><th>False alarms</th><th>First alarm per failure</th></tr></thead>
          <tbody>
            {Object.entries(data.models).map(([model, r]) => (
              <tr key={model}>
                <td>{model}</td>
                <td>{r.detected} of {r.total_failures}</td>
                <td>{r.false_alarms}</td>
                <td>{r.events.map((e) => <div key={e.start}>{e.start.slice(0, 10)}: {lead(e.lead_hours)}</div>)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <label>
        Show daily score for{' '}
        <select className="input" value={name} onChange={(e) => setName(e.target.value)}>
          {Object.keys(data.models).map((m) => <option key={m}>{m}</option>)}
        </select>
      </label>
      <p>Above 1 means over the alarm level. An alarm needs 30 minutes of sustained high score.</p>
      <div style={{ height: 300 }}>
        <Line
          data={{
            labels: series.map(([d]) => d),
            datasets: [
              { label: 'Score ÷ alarm level', data: series.map(([, v]) => v), borderColor: '#86336b', pointRadius: 0, borderWidth: 1.5 },
              { label: 'Alarm level', data: series.map(() => 1), borderColor: '#b3261e', pointRadius: 0, borderDash: [6, 4] },
            ],
          }}
          options={{ maintainAspectRatio: false, scales: { y: { type: 'linear', beginAtZero: true } } }}
        />
      </div>
    </div>
  );
}
