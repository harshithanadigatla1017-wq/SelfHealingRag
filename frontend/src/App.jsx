import "./App.css";

import Sidebar from "./components/sidebar";
import Upload from "./components/upload";
import ChatBox from "./components/chatbox";

function App() {
  return (
    <div className="app">

      {/* Sidebar */}

      <div className="sidebar-container">
        <Sidebar />
      </div>

      {/* Main */}

      <div className="main-container">

      <header
  className="header"
  style={{
    textAlign: "center"
  }}
>

  <h1
    style={{
      fontSize: "38px",
      marginBottom: "10px"
    }}
  >
    🤖 Self-Healing RAG
  </h1>

  <p
    style={{
      color: "#94a3b8",
      fontSize: "18px"
    }}
  >
    AI Powered PDF Question Answering using
    Gemini + ChromaDB + FastAPI + React
  </p>

</header>

        <div className="content">

          <div className="upload-section">

            <Upload />

          </div>

          <div className="chat-section">

            <ChatBox />

          </div>

        </div>

      </div>

    </div>
  );
  <footer
  style={{
    marginTop: "30px",
    textAlign: "center",
    color: "#94a3b8"
  }}
>

© 2026 Self-Healing RAG

<br/>

Developed by Harshitha Nadigatla

</footer>
}

export default App;