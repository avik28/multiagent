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
        body: JSON.stringify({ problem, language })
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
    <div style={{
      width: "100%",
      padding: "30px 60px",
      display: "block",
      textAlign: "left"
    }}>

      <div style={{ width: "100%", textAlign: "left" }}>
        <h1 style={{ textAlign: "left" }}>
          Multi-Agent Code Generator
        </h1>
      </div>

      {/* INPUT */}
      <div style={{ marginBottom: "25px", textAlign: "left" }}>

        <textarea
          placeholder="Enter problem statement..."
          value={problem}
          onChange={(e) => setProblem(e.target.value)}
          style={{
            width: "100%",
            height: "160px",
            padding: "14px",
            borderRadius: "10px",
            border: "1px solid #ccc",
            textAlign: "left"
          }}
        />

        <div style={{
          marginTop: "15px",
          display: "flex",
          gap: "10px",
          alignItems: "center"
        }}>
          <label>Language:</label>

          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
          >
            <option value="python">Python</option>
            <option value="cpp">C++</option>
            <option value="java">Java</option>
            <option value="csharp">C#</option>
          </select>
        </div>

        <button onClick={generate} style={{ marginTop: "20px" }}>
          {loading ? "Running..." : "Generate"}
        </button>
      </div>

      {/* OUTPUT */}
      {result && (
        <div style={{ textAlign: "left" }}>

          <Section title="Plan">
            <Markdown text={result.plan} />
          </Section>

          <Section title="Tests">
            <pre style={{ textAlign: "left" }}>
              {result.tests}
            </pre>
          </Section>

          <Section title="Code">
            <pre style={{ textAlign: "left" }}>
              <code>{result.code}</code>
            </pre>
          </Section>

          <Section title="Explanation">
            <Markdown text={result.explanation} />
          </Section>

        </div>
      )}
    </div>
  );
}

/* ---------- SECTION ---------- */

function Section({ title, children }) {
  return (
    <div style={{
      marginBottom: "30px",
      textAlign: "left"
    }}>
      <h2 style={{ textAlign: "left" }}>{title}</h2>
      <div style={{ textAlign: "left" }}>
        {children}
      </div>
    </div>
  );
}

/* ---------- MARKDOWN (FORCED LEFT) ---------- */

function Markdown({ text }) {
  return (
    <ReactMarkdown
      components={{
        p: (props) => <p style={{ textAlign: "left" }} {...props} />,
        h1: (props) => <h1 style={{ textAlign: "left" }} {...props} />,
        h2: (props) => <h2 style={{ textAlign: "left" }} {...props} />,
        h3: (props) => <h3 style={{ textAlign: "left" }} {...props} />,
        li: (props) => <li style={{ textAlign: "left" }} {...props} />,
        ul: (props) => <ul style={{ textAlign: "left" }} {...props} />,
        pre: (props) => <pre style={{ textAlign: "left" }} {...props} />,
        code: (props) => <code style={{ textAlign: "left" }} {...props} />
      }}
    >
      {text}
    </ReactMarkdown>
  );
}

export default App;
