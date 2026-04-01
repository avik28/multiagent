import { useState } from "react";
import ReactMarkdown from "react-markdown";

function App() {

  const [problem, setProblem] = useState("");
  const [language, setLanguage] = useState("python");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const generate = async () => {

    if (!problem.trim()) {
      alert("Enter a problem statement");
      return;
    }

    setLoading(true);
    setResult(null);

    try {

      const res = await fetch("http://localhost:8000/generate", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          problem: problem,
          language: language   // 🔥 NEW
        })
      });

      const data = await res.json();
      setResult(data);

    } catch (error) {
      console.error(error);
      alert("Error connecting to backend");
    }

    setLoading(false);
  };

  return (
    <div
      style={{
        maxWidth: "900px",
        margin: "0 auto",
        padding: "40px",
        fontFamily: "Inter, Arial",
        lineHeight: "1.6"
      }}
    >

      <h1 style={{ textAlign: "center", marginBottom: "30px" }}>
        Multi-Agent Code Generator
      </h1>

      {/* -------- INPUT SECTION -------- */}
      <div style={{ marginBottom: "20px" }}>

        <textarea
          placeholder="Enter problem statement..."
          value={problem}
          onChange={(e) => setProblem(e.target.value)}
          style={{
            width: "100%",
            height: "150px",
            padding: "14px",
            fontSize: "15px",
            borderRadius: "8px",
            border: "1px solid #ccc",
            resize: "vertical",
            outline: "none"
          }}
        />

        {/* Language Selector */}
        <div style={{ marginTop: "15px", display: "flex", gap: "10px", alignItems: "center" }}>
          <label style={{ fontWeight: "500" }}>Language:</label>

          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            style={{
              padding: "8px 12px",
              borderRadius: "6px",
              border: "1px solid #ccc",
              cursor: "pointer"
            }}
          >
            <option value="python">Python</option>
            <option value="cpp">C++</option>
            <option value="java">Java</option>
            <option value="csharp">C#</option>
          </select>
        </div>

        <div style={{ textAlign: "center", marginTop: "20px" }}>
          <button
            onClick={generate}
            style={{
              padding: "10px 26px",
              fontSize: "15px",
              cursor: "pointer",
              borderRadius: "8px",
              border: "none",
              background: "#111",
              color: "#fff"
            }}
          >
            {loading ? "Running Agents..." : "Generate"}
          </button>
        </div>

      </div>

      {/* -------- OUTPUT SECTION -------- */}
      {result && (
        <div style={{ marginTop: "40px" }}>

          <section style={{ marginBottom: "30px" }}>
            <h2>Plan</h2>
            <ReactMarkdown>{result.plan}</ReactMarkdown>
          </section>

          <section style={{ marginBottom: "30px" }}>
            <h2>Tests</h2>
            <pre
              style={{
                background: "#111",
                color: "#0f0",
                padding: "16px",
                borderRadius: "8px",
                overflowX: "auto"
              }}
            >
              {result.tests}
            </pre>
          </section>

          <section style={{ marginBottom: "30px" }}>
            <h2>Code</h2>
            <pre
              style={{
                background: "#111",
                color: "#fff",
                padding: "16px",
                borderRadius: "8px",
                overflowX: "auto"
              }}
            >
              {result.code}
            </pre>
          </section>

          <section>
            <h2>Explanation</h2>
            <ReactMarkdown>{result.explanation}</ReactMarkdown>
          </section>

        </div>
      )}

    </div>
  );
}

export default App;