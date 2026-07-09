import { useState } from "react";
import App from "../App";

function Home() {

  const [start, setStart] = useState(false);

  if (start) {
    return <App />;
  }

  return (

    <div
      style={{
        height: "100vh",
        background: "#020617",
        color: "white",
        display: "flex",
        justifyContent: "center",
        alignItems: "center"
      }}
    >

      <div
        style={{
          textAlign: "center",
          width: "700px"
        }}
      >

        <h1
          style={{
            fontSize: "55px"
          }}
        >
          🤖 Self-Healing RAG
        </h1>

        <p
          style={{
            color: "#94a3b8",
            fontSize: "22px"
          }}
        >
          AI Powered PDF Question Answering System
        </p>

        <div
          style={{
            marginTop: "40px",
            lineHeight: "2"
          }}
        >

          ✅ Gemini AI

          <br/>

          ✅ FastAPI

          <br/>

          ✅ ChromaDB

          <br/>

          ✅ React

          <br/>

          ✅ Self-Healing Workflow

        </div>

        <button

          onClick={() => setStart(true)}

          style={{

            marginTop: "50px",

            padding: "18px 45px",

            border: "none",

            background: "#2563eb",

            color: "white",

            borderRadius: "12px",

            cursor: "pointer",

            fontSize: "18px",

            fontWeight: "bold"

          }}

        >

          🚀 Start Chatting

        </button>

      </div>

    </div>

  );

}

export default Home;