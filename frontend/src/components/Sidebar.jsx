import { useContext } from "react";
import { AppContext } from "../context/AppContext";

function Sidebar() {

  const {
    uploadedFiles,
    history,
    setHistory,
    selectedFile
  } = useContext(AppContext);

  const clearHistory = () => {
    setHistory([]);
  };

  return (
    <div
      style={{
        width: "100%",
        height: "100vh",
        background: "#020617",
        color: "white",
        padding: "20px",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        boxSizing: "border-box",
        overflowY: "auto"
      }}
    >

      {/* Top Section */}

      <div>

        {/* Logo */}

        <div
          style={{
            textAlign: "center",
            marginBottom: "20px"
          }}
        >
         <div
  style={{
    display: "flex",
    alignItems: "center",
    gap: "12px",
    marginBottom: "15px"
  }}
>
  <img
    src="/logo.png"
    alt="Logo"
    width="60"
    height="60"
  />

  <div>
    <h2
      style={{
        margin: 0
      }}
    >
      Self-Healing RAG
    </h2>

    <p
      style={{
        margin: 0,
        color: "#94a3b8",
        fontSize: "13px"
      }}
    >
      AI Document Assistant
    </p>
  </div>
</div>

          <h2
            style={{
              marginTop: "10px"
            }}
          >
            📚 Self-Healing RAG
          </h2>

          <p
            style={{
              color: "#94a3b8"
            }}
          >
            AI Powered Document Assistant
          </p>
        </div>

        {/* New Chat */}

        <button
          onClick={clearHistory}
          style={{
            width: "100%",
            padding: "14px",
            background: "#2563eb",
            color: "white",
            border: "none",
            borderRadius: "10px",
            cursor: "pointer",
            fontWeight: "bold",
            marginBottom: "20px"
          }}
        >
          ➕ New Chat
        </button>

        {/* Uploaded PDFs */}

        <h3>
          📄 Uploaded PDFs ({uploadedFiles.length})
        </h3>

        {
          uploadedFiles.length === 0 ?

            <p style={{ color: "#94a3b8" }}>
              No PDF Uploaded
            </p>

            :

            uploadedFiles.map((file, index) => (

              <div
                key={index}
                style={{
                  background: "#1e293b",
                  padding: "12px",
                  borderRadius: "8px",
                  marginTop: "10px"
                }}
              >
                📄 {file}
              </div>

            ))
        }

        {/* Statistics */}

        <div
          style={{
            background: "#1e293b",
            padding: "15px",
            borderRadius: "10px",
            marginTop: "25px"
          }}
        >

          <h3>📊 Statistics</h3>

          <p>📄 PDFs : {uploadedFiles.length}</p>

          <p>💬 Questions : {history.length}</p>

        </div>

        {/* Current Session */}

        <div
          style={{
            background: "#1e293b",
            padding: "15px",
            borderRadius: "10px",
            marginTop: "20px"
          }}
        >

          <h3>💡 Current Session</h3>

          <p>Current PDF</p>

          <b>{selectedFile || "None"}</b>

        </div>

        {/* Recent Questions */}

        <h3
          style={{
            marginTop: "25px"
          }}
        >
          💬 Recent Questions
        </h3>

        {
          history.length === 0 ?

            <p style={{ color: "#94a3b8" }}>
              No Questions Yet
            </p>

            :

            history.map((item, index) => (

              <div
                key={index}
                style={{
                  background: "#1e293b",
                  padding: "10px",
                  borderRadius: "8px",
                  marginTop: "10px",
                  fontSize: "14px",
                  overflow: "hidden",
                  textOverflow: "ellipsis",
                  whiteSpace: "nowrap"
                }}
              >

                💬 {item}

              </div>

            ))
        }

        {/* Project Features */}

        <div
          style={{
            background: "#1e293b",
            padding: "15px",
            borderRadius: "10px",
            marginTop: "25px"
          }}
        >
          <div
  style={{
    background: "#1e293b",
    padding: "15px",
    borderRadius: "10px",
    marginTop: "20px"
  }}
>
  <h3>🧠 AI Capabilities</h3>

  <p>📄 PDF Understanding</p>
  <p>🔎 Semantic Search</p>
  <p>🤖 Gemini AI</p>
  <p>📚 Context Retrieval</p>
  <p>🛡 Self-Healing Validation</p>
  <p>⚡ Fast Responses</p>
</div>
<button
  onClick={() =>
    alert(
`Self-Healing RAG v2.0

Developer:
Harshitha Nadigatla

Frontend:
React

Backend:
FastAPI

Vector DB:
ChromaDB

LLM:
Gemini AI

Features:
• Multi-PDF Support
• Semantic Search
• Self-Healing Workflow
• Confidence Score
• Critic Verification`
    )
  }
  style={{
    marginTop: "20px",
    width: "100%",
    padding: "10px",
    borderRadius: "8px",
    background: "#475569",
    color: "white",
    border: "none",
    cursor: "pointer"
  }}
>
  ℹ About Project
</button>
          <h3>✨ Features</h3>

          <p>✅ Multi PDF Upload</p>

          <p>✅ AI Question Answering</p>

          <p>✅ Self-Healing Workflow</p>

          <p>✅ Confidence Score</p>

          <p>✅ Critic Verification</p>

          <p>✅ ChromaDB Retrieval</p>

        </div>

        {/* Project Information */}

        <div
          style={{
            background: "#0f172a",
            padding: "15px",
            borderRadius: "10px",
            marginTop: "20px",
            textAlign: "center"
          }}
        >

          <h3>👩‍💻 Project Information</h3>

          <p
            style={{
              color: "#94a3b8",
              lineHeight: "1.8"
            }}
          >
            <strong>Developer</strong>

            <br />

            Harshitha Nadigatla

            <br /><br />

            <strong>Course</strong>

            <br />

            B.Tech CSE

            <br /><br />

            <strong>Version</strong>

            <br />

            Self-Healing RAG v2.0

          </p>

        </div>

      </div>

      {/* Footer */}

      <div
        style={{
          marginTop: "20px"
        }}
      >

        <hr
          style={{
            borderColor: "#334155"
          }}
        />

        <div
          style={{
            background: "#1e293b",
            padding: "15px",
            borderRadius: "10px",
            marginTop: "20px"
          }}
        >

          <h3>🤖 Gemini AI</h3>

          <p
            style={{
              color: "#94a3b8",
              lineHeight: "1.8"
            }}
          >
            Self-Healing RAG v2.0

            <br />

            Gemini AI

            <br />

            ChromaDB

            <br />

            FastAPI

            <br />

            React
          </p>

        </div>

      </div>

    </div>
  );
}

export default Sidebar;