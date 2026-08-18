import { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [userStory, setUserStory] = useState("");
  const [result, setResult] = useState([]);
  const [loading, setLoading] = useState(false);
  const [automationCode, setAutomationCode] = useState({});
  const [automationLoading, setAutomationLoading] = useState(null);
  const [testResults, setTestResults] = useState({});
const [testRunning, setTestRunning] = useState(null);
const [appUrl, setAppUrl] = useState("");
const [analysis, setAnalysis] = useState(null);
const [analyzing, setAnalyzing] = useState(false);

  const generateTests = async () => {
    if (!userStory.trim()) return;

    try {
      setLoading(true);
      setResult([]);

      const response = await axios.post(
        "http://127.0.0.1:8000/generate-tests",
        {
          user_story: userStory,
        }
      );

      setResult(response.data.test_cases || []);
    } catch (error) {
      console.error(error);
      setResult([]);
    } finally {
      setLoading(false);
    }
  };

  const generateAutomation = async (test) => {
    try {
      setAutomationLoading(test.id);

      const response = await axios.post(
  "http://127.0.0.1:8000/generate-playwright",
  {
    test_case: test,
    app_url: appUrl,
  }
);

      setAutomationCode((previous) => ({
        ...previous,
        [test.id]: response.data.playwright_script,
      }));
      setTestResults((previous) => ({
  ...previous,
  [test.id]: response.data.valid_python
    ? null
    : {
        status: "error",
        output: "",
        error: response.data.syntax_error || "Generated Python is invalid.",
      },
}));
    } catch (error) {
      console.error(error);
    } finally {
      setAutomationLoading(null);
    }
  };

const runTest = async (test) => {
  try {
    setTestRunning(test.id);

    const response = await axios.post(
      "http://127.0.0.1:8000/run-playwright",
      {
        script: automationCode[test.id],
      }
    );

    setTestResults((previous) => ({
      ...previous,
      [test.id]: response.data,
    }));
  } catch (error) {
    console.error("Test execution failed:", error);

    setTestResults((previous) => ({
      ...previous,
      [test.id]: {
        status: "error",
        output: "",
        error: "Unable to run the test.",
      },
    }));
  } finally {
    setTestRunning(null);
  }
};

const analyzeWebsite = async () => {
  if (!appUrl.trim()) return;

  try {
    setAnalyzing(true);

    const response = await axios.post(
      "http://127.0.0.1:8000/analyze-page",
      {
        url: appUrl,
      }
    );

    setAnalysis(response.data);
  } catch (error) {
    console.error("Website analysis failed:", error);
    setAnalysis(null);
  } finally {
    setAnalyzing(false);
  }
};

  return (
    <div className="page">
      <div className="card">
        <div className="header">
          <h1>AI Test Engineer</h1>
          <p>Turn user stories into professional QA test cases using AI.</p>
        </div>

        <div className="input-card">
  <label>Application URL</label>
  <button
  type="button"
  onClick={analyzeWebsite}
  disabled={analyzing}
>
  {analyzing ? "Analyzing Website..." : "Analyze Website"}
</button>

{analysis && (
  <div className="analysis-summary">
    <p><strong>Title:</strong> {analysis.title || "N/A"}</p>
    <p><strong>Inputs:</strong> {analysis.inputs?.length || 0}</p>
    <p><strong>Buttons:</strong> {analysis.buttons?.length || 0}</p>
    <p><strong>Links:</strong> {analysis.links?.length || 0}</p>
    <p><strong>Textareas:</strong> {analysis.textareas?.length || 0}</p>
    <p><strong>Dropdowns:</strong> {analysis.selects?.length || 0}</p>
  </div>
)}
  <input
    type="url"
    value={appUrl}
    onChange={(e) => setAppUrl(e.target.value)}
    placeholder="https://your-application.com"
  />

  <label>User Story</label>

  <textarea
    value={userStory}
    onChange={(e) => setUserStory(e.target.value)}
    placeholder="Example: As a user, I want to log in using my email and password."
  />

          <button onClick={generateTests} disabled={loading}>
            {loading ? "Generating test cases..." : "Generate Test Cases"}
          </button>
        </div>

        {result.length > 0 && (
          <div className="results">
            <h2>Generated Test Cases</h2>

            {result.map((test) => (
              <div className="test-card" key={test.id}>
                <div className="test-header">
                  <div>
                    <span className="test-id">{test.id}</span>
                    <h3>{test.title}</h3>
                  </div>

                  <div className="badges">
                    <span>{test.type}</span>
                    <span>{test.priority} Priority</span>
                  </div>
                </div>

                <h4>Preconditions</h4>
                <ul>
                  {(test.preconditions || []).map((item, index) => (
                    <li key={index}>{item}</li>
                  ))}
                </ul>

                <h4>Test Steps</h4>
                <ol>
                  {(test.steps || []).map((step, index) => (
                    <li key={index}>{step}</li>
                  ))}
                </ol>

                <div className="expected">
                  <strong>Expected Result</strong>
                  <p>{test.expected_result}</p>
                </div>

                <button
                  className="automation-button"
                  onClick={() => generateAutomation(test)}
                  disabled={automationLoading === test.id}
                >
                  {automationLoading === test.id
                    ? "Generating Automation..."
                    : "Generate Automation"}
                </button>

                {automationCode[test.id] && (
                  <div className="automation-code">
                    <div className="code-header">
                      <h4>Playwright Automation</h4>

                      <div>
                        <button
                          className="copy-button"
                          onClick={() =>
                            navigator.clipboard.writeText(
                              automationCode[test.id]
                            )
                          }
                        >
                          Copy Code
                        </button>

                        <button
                          className="copy-button"
                          onClick={() => {
                            const blob = new Blob(
                              [automationCode[test.id]],
                              {
                                type: "text/x-python",
                              }
                            );

                            const url = URL.createObjectURL(blob);
                            const link = document.createElement("a");

                            link.href = url;
                            link.download = `${
                              test.id || "playwright-test"
                            }.py`;

                            document.body.appendChild(link);
                            link.click();
                            document.body.removeChild(link);

                            URL.revokeObjectURL(url);
                          }}
                        >
                          Download .py
                        </button>

                        <button
  className="copy-button"
  onClick={() => runTest(test)}
  disabled={
  testRunning === test.id ||
  testResults[test.id]?.status === "error"
}
>
  {testRunning === test.id ? "Running..." : "Run Test"}
</button>
                      </div>
                    </div>

                    <pre>{automationCode[test.id]}</pre>
                    {testResults[test.id] && (
  <div className="test-run-result">
    <h4>
      {testResults[test.id].status === "passed"
        ? "✅ PASSED"
        : testResults[test.id].status === "failed"
        ? "❌ FAILED"
        : "⚠️ ERROR"}
    </h4>

    {testResults[test.id].output && (
      <pre>{testResults[test.id].output}</pre>
    )}

    {testResults[test.id].error && (
      <pre>{testResults[test.id].error}</pre>
    )}
  </div>
)}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;