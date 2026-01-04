import { useEffect, useState } from "react";
import axios from "axios";

function App() {
  const [stats, setStats] = useState({
    total_unique: 0,
    total_reentries: 0,
  });

  const [running, setRunning] = useState(false);

  useEffect(() => {
    if (!running) return;

    const interval = setInterval(() => {
      axios
        .get("http://localhost:8000/stats")
        .then((res) => setStats(res.data))
        .catch(() => {});
    }, 1000);

    return () => clearInterval(interval);
  }, [running]);

  const startCamera = async () => {
    await axios.post("http://localhost:8000/camera/start");
    setRunning(true);
  };

  const stopCamera = async () => {
    await axios.post("http://localhost:8000/camera/stop");
    setRunning(false);
  };

  return (
    <div style={{ padding: 20 }}>
      <h2>AI People Monitoring Dashboard</h2>

      <div style={{ marginBottom: 10 }}>
        <button onClick={startCamera} style={{ marginRight: 10 }}>
          ▶ Start Camera
        </button>
        <button onClick={stopCamera}>⏹ Stop Camera</button>
      </div>

      <h4>Status: {running ? "Running" : "Stopped"}</h4>

      {running ? (
        <img
          src="http://localhost:8000/video"
          alt="Live Stream"
          style={{ width: "600px", border: "2px solid black" }}
        />
      ) : (
        <div
          style={{
            width: "600px",
            height: "340px",
            border: "2px dashed gray",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            color: "gray",
          }}
        >
          Camera stopped
        </div>
      )}

      <h3>Total Unique People: {stats.total_unique}</h3>
      <h3>Total Re-Entries: {stats.total_reentries}</h3>
    </div>
  );
}

export default App;
