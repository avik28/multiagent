import { useState } from "react";
import ReactMarkdown from "react-markdown";

function App() {

  const [problem, setProblem] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const generate = async () => {

    if (!problem) {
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
          problem: problem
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
        fontFamily: "Arial",
        textAlign: "left"
      }}
    >

      <h1 style={{ textAlign: "center" }}>
        Multi-Agent Code Generator
      </h1>

      <textarea
        placeholder="Enter problem statement..."
        value={problem}
        onChange={(e) => setProblem(e.target.value)}
        style={{
          width: "100%",
          height: "150px",
          padding: "12px",
          fontSize: "16px",
          borderRadius: "6px",
          border: "1px solid #444"
        }}
      />

      <div style={{ textAlign: "center", marginTop: "20px" }}>
        <button
          onClick={generate}
          style={{
            padding: "10px 24px",
            fontSize: "16px",
            cursor: "pointer",
            borderRadius: "6px"
          }}
        >
          {loading ? "Running Agents..." : "Generate"}
        </button>
      </div>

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
                padding: "15px",
                borderRadius: "6px",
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
                padding: "15px",
                borderRadius: "6px",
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