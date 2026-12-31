import { useEffect, useState } from "react";

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from "recharts";

import "./App.css";


function App() {

  // -----------------------------
  // State variables
  // -----------------------------

  const [system, setSystem] = useState(null);

  const [history, setHistory] = useState([]);

  const [processes, setProcesses] = useState([]);

  const [diagnosis, setDiagnosis] = useState(null);


  // -----------------------------
  // Fetch data from FastAPI
  // -----------------------------

  useEffect(() => {

    const fetchData = () => {

      // Current CPU / RAM / Disk
      fetch("http://127.0.0.1:8000/api/system/current")
        .then(response => response.json())
        .then(data => {
          setSystem(data);
        })
        .catch(error => {
          console.error("System API error:", error);
        });


      // Historical data
      fetch("http://127.0.0.1:8000/api/system/history")
        .then(response => response.json())
        .then(data => {

          const formattedData = data.map(item => ({
  time: item.timestamp.substring(11, 19),
  cpu: item.cpu_percent,
  ram: item.ram_percent,
  disk: item.disk_percent
}));

          setHistory(formattedData);

        })
        .catch(error => {
          console.error("History API error:", error);
        });


      // Top processes
      fetch("http://127.0.0.1:8000/api/processes/top")
        .then(response => response.json())
        .then(data => {
          setProcesses(data);
        })
        .catch(error => {
          console.error("Process API error:", error);
        });


      // PC diagnosis
      fetch("http://127.0.0.1:8000/api/diagnosis")
        .then(response => response.json())
        .then(data => {
          setDiagnosis(data);
        })
        .catch(error => {
          console.error("Diagnosis API error:", error);
        });

    };


    // Fetch immediately
    fetchData();


    // Fetch again every 5 seconds
    const interval = setInterval(fetchData, 5000);


    // Stop timer when page closes
    return () => {
      clearInterval(interval);
    };

  }, []);


  // -----------------------------
  // Dashboard
  // -----------------------------

  return (

    <div className="dashboard">

      {/* Header */}

      <header>

        <h1>🖥️ PC Health AI</h1>

        <p>
          Real-Time PC Performance Monitoring
        </p>

      </header>


      {/* CPU / RAM / Disk cards */}

      <section className="cards">

        <div className="card">

          <h2>CPU</h2>

          <div className="value">

            {system
              ? `${system.cpu}%`
              : "Loading..."}

          </div>

        </div>


        <div className="card">

          <h2>RAM</h2>

          <div className="value">

            {system
              ? `${system.ram}%`
              : "Loading..."}

          </div>

        </div>


        <div className="card">

          <h2>Disk</h2>

          <div className="value">

            {system
              ? `${system.disk}%`
              : "Loading..."}

          </div>

        </div>

      </section>


      {/* PC Health Status */}

      {/* PC Health Status */}

<section className="health-section">

  {diagnosis && (

    <div className={`health-card ${diagnosis.status}`}>

      <div className="health-icon">
        {diagnosis.status === "healthy" ? "🟢" : "🟠"}
      </div>

      <div className="health-content">

        <h2>
          {diagnosis.status === "healthy"
            ? "PC HEALTHY"
            : "PERFORMANCE WARNING"}
        </h2>

        <p>
          {diagnosis.message}
        </p>


        {/* Problems */}

        {diagnosis.problems &&
          diagnosis.problems.length > 0 && (

            <div className="diagnosis-detail">

              <h3>🔎 Detected Problems</h3>

              <ul>
                {diagnosis.problems.map((problem, index) => (
                  <li key={index}>
                    {problem}
                  </li>
                ))}
              </ul>

            </div>

        )}


        {/* Main resource consumer */}

        {diagnosis.top_process && (

          <div className="diagnosis-detail">

            <h3>🔥 Main Resource Consumer</h3>

            <p>
              <strong>
                {diagnosis.top_process.process_name}
              </strong>
            </p>

            <p>
              CPU: {diagnosis.top_process.cpu}%
            </p>

            <p>
              Memory: {diagnosis.top_process.memory}%
            </p>

          </div>

        )}


        {/* Recommendations */}

        {diagnosis.recommendations &&
          diagnosis.recommendations.length > 0 && (

            <div className="recommendation">

              <h3>💡 Recommended Action</h3>

              <ul>
                {diagnosis.recommendations.map(
                  (recommendation, index) => (
                    <li key={index}>
                      {recommendation}
                    </li>
                  )
                )}
              </ul>

            </div>

        )}


        {/* Baseline */}

        {diagnosis.baseline && (

          <div className="baseline-info">

            <h3>📊 Your PC Baseline</h3>

            <p>
              Normal CPU: {diagnosis.baseline.cpu}%
            </p>

            <p>
              Normal RAM: {diagnosis.baseline.ram}%
            </p>

          </div>

        )}

      </div>

    </div>

  )}

</section>
      {/* Performance Graph */}

      <section className="graph-section">

        <h2>📈 System Performance History</h2>

        <div style={{ width: "100%", height: 350 }}>

          <ResponsiveContainer width="100%" height="100%">

            <LineChart data={history}>

              <CartesianGrid strokeDasharray="3 3" />

              <XAxis dataKey="time" />

              <YAxis />

              <Tooltip />

              <Legend />

              <Line
                type="monotone"
                dataKey="cpu"
                name="CPU %"
                stroke="#8884d8"
                strokeWidth={2}
                dot={false}
              />

              <Line
                type="monotone"
                dataKey="ram"
                name="RAM %"
                stroke="#82ca9d"
                strokeWidth={2}
                dot={false}
              />

              <Line
                type="monotone"
                dataKey="disk"
                name="Disk %"
                stroke="#ffc658"
                strokeWidth={2}
                dot={false}
              />

            </LineChart>

          </ResponsiveContainer>

        </div>

      </section>

      {/* Top processes */}

      <section className="process-section">

        <h2>🔥 Top Processes</h2>

        <table>

          <thead>

            <tr>

              <th>Process</th>

              <th>CPU %</th>

              <th>Memory %</th>

            </tr>

          </thead>


          <tbody>

            {processes.map((process, index) => (

              <tr key={index}>

                <td>
                  {process.process_name}
                </td>

                <td>
                  {process.cpu}
                </td>

                <td>
                  {process.memory}
                </td>

              </tr>

            ))}

          </tbody>

        </table>

      </section>


      {/* Footer */}

      <footer>

        <p>
          PC Health AI • Monitoring your system
        </p>

      </footer>

    </div>

  );

}


export default App;