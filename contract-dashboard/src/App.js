import React, { useEffect, useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [alerts, setAlerts] = useState([]);

  const getAlerts = async () => {
    try {
      const res = await axios.get("http://localhost:8000/alerts");
      setAlerts(res.data);
    } catch (err) {
      console.error("Erreur de récupération", err);
    }
  };

  useEffect(() => {
    getAlerts();
    const interval = setInterval(getAlerts, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="dashboard">
      <header>
        <h1>Système d'Alertes Contrats</h1>
        <div className="badge">Total : {alerts.length}</div>
      </header>
      <div className="alert-list">
        {alerts.map((alert) => (
          <div key={alert.id} className={`alert-card ${alert.type}`}>
            <h3>{alert.contract_number}</h3>
            <p><strong>{alert.type}</strong>: {alert.message}</p>
            <span>{new Date(alert.created_at).toLocaleDateString()}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;