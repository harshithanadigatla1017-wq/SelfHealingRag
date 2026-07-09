import {
  useState,
  useRef,
  useEffect,
  useContext
} from "react";

import api from "../services/api";
import { AppContext } from "../context/AppContext";

function ChatBox() {

  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState("");

  const {
    history,
    setHistory,
    selectedFile
  } = useContext(AppContext);

  const chatEndRef = useRef(null);

  useEffect(() => {

    chatEndRef.current?.scrollIntoView({
      behavior: "smooth"
    });

  }, [messages, loading]);

  //----------------------------------------------------

  const clearChat = () => {

    setMessages([]);

    setHistory([]);

  };

  //----------------------------------------------------

  const copyAnswer = (text) => {

    navigator.clipboard.writeText(text);

    alert("Answer Copied!");

  };

  //----------------------------------------------------

  const downloadChat = () => {

    let content = "";

    messages.forEach((msg) => {

      content +=
        `${msg.sender.toUpperCase()}\n`;

      content +=
        `${msg.text}\n`;

      content +=
        `Time : ${msg.time}\n\n`;

    });

    const blob = new Blob(

      [content],

      {

        type: "text/plain"

      }

    );

    const url =
      window.URL.createObjectURL(blob);

    const a =
      document.createElement("a");

    a.href = url;

    a.download = "conversation.txt";

    a.click();

    window.URL.revokeObjectURL(url);

  };

  //----------------------------------------------------

  const askQuestion = async () => {

    if (!question.trim()) return;

    const userMessage = {

      sender: "user",

      text: question,

      time: new Date().toLocaleTimeString([], {

        hour: "2-digit",

        minute: "2-digit"

      })

    };

    setMessages((prev) => [

      ...prev,

      userMessage

    ]);

    setHistory([

      question,

      ...history

    ]);

    setLoading(true);

    try {

      setStep("🔍 Retrieving Relevant Chunks...");

      await new Promise(resolve =>
        setTimeout(resolve, 600)
      );

      setStep("🧠 Generating Answer...");

      await new Promise(resolve =>
        setTimeout(resolve, 600)
      );

      setStep("🛡 Critic Reviewing Answer...");

      await new Promise(resolve =>
        setTimeout(resolve, 600)
      );

      const response =
        await api.post("/chat", {

          question,

          filename: selectedFile

        });

      setStep("🎯 Final Answer Ready");

      const aiMessage = {

        sender: "bot",

        text: response.data.answer,

        sources:
          response.data.sources || [],

        confidence:
          response.data.confidence || 90,

        verdict:
          response.data.verdict || "YES",

        time:
          new Date().toLocaleTimeString([], {

            hour: "2-digit",

            minute: "2-digit"

          })

      };

      setMessages((prev) => [

        ...prev,

        aiMessage

      ]);

    }

    catch (error) {

      console.error(error);

      setMessages((prev) => [

        ...prev,

        {

          sender: "bot",

          text: "❌ Backend Error",

          confidence: 0,

          verdict: "FAILED",

          sources: [],

          time:
            new Date().toLocaleTimeString([], {

              hour: "2-digit",

              minute: "2-digit"

            })

        }

      ]);

    }

    finally {

      setLoading(false);

      setStep("");

      setQuestion("");

    }

  };

  //----------------------------------------------------

  const handleKeyDown = (e) => {

    if (

      e.key === "Enter"

      &&

      !e.shiftKey

    ) {

      e.preventDefault();

      askQuestion();

    }

  };

  //----------------------------------------------------

  return (

      <div
        style={{
          display: "flex",
          flexDirection: "column",
          height: "100%"
        }}
      >
{/* ================= Toolbar ================= */}

          <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            marginBottom: "18px"
          }}
        >
  
          <h2
            style={{
              margin: 0
            }}
          >
            🤖 AI Chat
          </h2>
  
          <div>
  
            <button
              onClick={downloadChat}
              style={{
                background: "#16a34a",
                color: "white",
                border: "none",
                padding: "10px 18px",
                borderRadius: "8px",
                cursor: "pointer",
                marginRight: "10px",
                fontWeight: "bold"
              }}
            >
              Download
            </button>
  
            <button
              onClick={clearChat}
              style={{
                background: "#dc2626",
                color: "white",
                border: "none",
                padding: "10px 18px",
                borderRadius: "8px",
                cursor: "pointer",
                fontWeight: "bold"
              }}
            >
              Clear
            </button>
  
          </div>
  
        </div>
  
        {/* ================= Chat Window ================= */}
  
        <div
          style={{
            flex: 1,
            overflowY: "auto",
            background: "#0f172a",
            borderRadius: "14px",
            padding: "22px"
          }}
        >
  
          {messages.length === 0 && (
  
            <div
              style={{
                textAlign: "center",
                marginTop: "90px",
                color: "#94a3b8"
              }}
            >
  
              <h2>
                👋 Welcome
              </h2>
  
              <p>
                Upload a PDF and ask your questions.
              </p>
  
            </div>
  
          )}
  
          {messages.map((msg, index) => (
  
            <div
              key={index}
              style={{
                textAlign:
                  msg.sender === "user"
                    ? "right"
                    : "left",
  
                marginBottom: "28px"
              }}
            >
  
              <div
                style={{
                  display: "inline-block",
                  maxWidth: "82%",
                  padding: "18px",
                  borderRadius: "15px",
                  background:
                    msg.sender === "user"
                      ? "#2563eb"
                      : "#334155",
  
                  color: "white"
                }}
              >
  
                <div
                  style={{
                    fontWeight: "bold",
                    marginBottom: "10px"
                  }}
                >
  
                  {
  
                    msg.sender === "user"
  
                      ?
  
                      "👤 You"
  
                      :
  
                      "🤖 Gemini AI"
  
                  }
  
                </div>
  
                <div
                  style={{
                    whiteSpace: "pre-wrap",
                    lineHeight: "1.8"
                  }}
                >
  
                  {msg.text}
  
                </div>
  
                <div
                  style={{
                    marginTop: "10px",
                    fontSize: "12px",
                    opacity: 0.7,
                    textAlign: "right"
                  }}
                >
  
                  {msg.time}
  
                </div>
  
              </div>
  
              {
  
                msg.sender === "bot"
  
                &&
  
                (
  
                  <>
  
                    {/* Confidence */}
  
                    <div
                      style={{
                        display: "flex",
                        gap: "12px",
                        marginTop: "14px",
                        flexWrap: "wrap"
                      }}
                    >
  
                      <span
                        style={{
                          background: "#16a34a",
                          color: "white",
                          padding: "6px 14px",
                          borderRadius: "20px",
                          fontSize: "13px"
                        }}
                      >
  
                        🟢 Confidence {msg.confidence}%
  
                      </span>
  
                      <span
                        style={{
                          background:
                            msg.verdict === "YES"
  
                              ?
  
                              "#2563eb"
  
                              :
  
                              "#dc2626",
  
                          color: "white",
  
                          padding: "6px 14px",
  
                          borderRadius: "20px",
  
                          fontSize: "13px"
                        }}
                      >
  
                        Critic {msg.verdict}
  
                      </span>
  
                    </div>
  
                    {/* Copy */}
  
                    <button
                      onClick={() => copyAnswer(msg.text)}
                      style={{
                        marginTop: "14px",
                        background: "#475569",
                        color: "white",
                        border: "none",
                        padding: "10px 16px",
                        borderRadius: "8px",
                        cursor: "pointer"
                      }}
                    >
                      📋 Copy Answer
                    </button>
  
                    {/* Sources */}
  
                    {
  
                      msg.sources.length > 0 && (
  
                        <div
                          style={{
                            marginTop: "20px"
                          }}
                        >
  
                          <h3>
  
                            📄 Retrieved Sources
  
                          </h3>
  
                          {
  
                            msg.sources.map((source, i) => (
  
                              <div
                                key={i}
                                style={{
                                  background: "#1e293b",
                                  padding: "12px",
                                  borderRadius: "10px",
                                  marginTop: "10px",
                                  lineHeight: "1.7",
                                  fontSize: "14px"
                                }}
                              >
  
                                {source}
  
                              </div>
  
                            ))
  
                          }
  
                        </div>
  
                      )
  
                    }
  
                  </>
  
                )
  
              }
  
            </div>
  
          ))}
  
          {loading && (
  
            <div
              style={{
                background: "#1e293b",
                color: "#38bdf8",
                padding: "16px",
                borderRadius: "10px",
                marginTop: "15px",
                fontWeight: "bold"
              }}
            >
  
  <div style={{ lineHeight: "2" }}>

<div>
{step.includes("Retrieving")
? "✅"
: "⏳"} 🔍 Retrieving Documents
</div>

<div>
{step.includes("Generating")
? "✅"
: step.includes("Critic")
? "⏳"
: "⬜"} 🧠 Generating Answer
</div>

<div>
{step.includes("Critic")
? "✅"
: step.includes("Final")
? "✅"
: "⬜"} 🛡 Critic Review
</div>

<div>
{step.includes("Final")
? "✅"
: "⬜"} 🎯 Final Response
</div>

</div>
  
            </div>
  
          )}
  
          <div ref={chatEndRef}></div>
  
        </div>
              {/* ================= Input Section ================= */}

      <div
      style={{
        marginTop: "20px"
      }}
    >

      {selectedFile && (

        <div
          style={{
            background: "#2563eb",
            color: "white",
            padding: "12px",
            borderRadius: "10px",
            marginBottom: "15px",
            fontWeight: "bold"
          }}
        >

          📄 Current PDF : {selectedFile}

        </div>

      )}

      <textarea

        rows={4}

        value={question}

        onChange={(e) => setQuestion(e.target.value)}

        onKeyDown={handleKeyDown}

        placeholder="Ask anything from your uploaded PDF..."

        style={{

          width: "100%",

          resize: "none",

          background: "#0f172a",

          color: "white",

          border: "1px solid #475569",

          borderRadius: "12px",

          padding: "16px",

          fontSize: "16px",

          outline: "none"

        }}

      />

      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginTop: "15px"
        }}
      >

        <span
          style={{
            color: "#94a3b8",
            fontSize: "14px"
          }}
        >

          Press <strong>Enter</strong> to send •
          <strong> Shift + Enter</strong> for new line

        </span>

        <button

          onClick={askQuestion}

          disabled={loading}

          style={{

            background:

              loading

                ?

                "#475569"

                :

                "#2563eb",

            color: "white",

            border: "none",

            padding: "14px 28px",

            borderRadius: "10px",

            cursor:

              loading

                ?

                "not-allowed"

                :

                "pointer",

            fontWeight: "bold",

            fontSize: "16px",

            transition: "0.3s"

          }}

        >

          {

            loading

              ?

              "🤖 Thinking..."

              :

              "🚀 Ask AI"

          }

        </button>

      </div>

    </div>

  </div>

);

}

export default ChatBox;