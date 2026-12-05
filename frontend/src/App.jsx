import { useEffect, useState } from "react";
import { Download, Loader2, Moon, PanelLeft, Sun, Trash2 } from "lucide-react";

import Landing from "./components/Landing";
import AuthPage from "./components/AuthPage";
import Sidebar from "./components/Sidebar";
import ChatBox from "./components/ChatBox";
import {
  askQuestion,
  uploadPdf,
  errorMessage,
  fetchMe,
  getToken,
  logout,
  onUnauthorized,
} from "./services/api";

const newChat = () => ({ id: crypto.randomUUID(), title: "New chat", messages: [] });

export default function App() {
  /* ---------- theme ---------- */
  const [dark, setDark] = useState(() => {
    try {
      return localStorage.getItem("theme") !== "light";
    } catch {
      return true;
    }
  });

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    try {
      localStorage.setItem("theme", dark ? "dark" : "light");
    } catch {
      /* storage unavailable */
    }
  }, [dark]);

  /* ---------- landing page ---------- */
  const [started, setStarted] = useState(false);

  /* ---------- layout + data ---------- */
  const [sidebarOpen, setSidebarOpen] = useState(
    () => typeof window === "undefined" || window.innerWidth >= 768
  );
  const [chats, setChats] = useState(() => [newChat()]);
  const [activeChatId, setActiveChatId] = useState(chats[0].id);
  const [pdfs, setPdfs] = useState([]); // [{ id, name }]
  const [activePdfId, setActivePdfId] = useState(null);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);

  /* ---------- account ---------- */
  const [user, setUser] = useState(null);
  // If a saved token exists, wait for the server to confirm it before
  // deciding between the sign-in page and the chat.
  const [authChecked, setAuthChecked] = useState(() => !getToken());

  // Forget everything that belongs to the previous account.
  const resetWorkspace = () => {
    const c = newChat();
    setChats([c]);
    setActiveChatId(c.id);
    setPdfs([]);
    setActivePdfId(null);
  };

  useEffect(() => {
    // The server rejected our token (expired or invalid): back to sign in.
    onUnauthorized(() => {
      setUser(null);
      resetWorkspace();
    });

    if (!getToken()) return;
    fetchMe()
      .then(setUser)
      .catch(() => {})
      .finally(() => setAuthChecked(true));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleAuthed = (u) => {
    resetWorkspace();
    setUser(u);
  };

  const handleLogout = () => {
    logout();
    setUser(null);
    resetWorkspace();
  };

  const activeChat = chats.find((c) => c.id === activeChatId) ?? chats[0];
  const activePdf = pdfs.find((p) => p.id === activePdfId);

  const patchActive = (fn) =>
    setChats((all) =>
      all.map((c) => (c.id === activeChat.id ? fn(c) : c))
    );

  /* ---------- actions ---------- */
  const handleNewChat = () => {
    const c = newChat();
    setChats((all) => [c, ...all]);
    setActiveChatId(c.id);
  };

  // Shows a plain assistant message (used for errors and upload notices)
  const pushNotice = (content) =>
    patchActive((c) => ({
      ...c,
      messages: [
        ...c.messages,
        { id: crypto.randomUUID(), role: "assistant", content },
      ],
    }));

  const handleUpload = async (files) => {
    setUploading(true);
    try {
      for (const file of Array.from(files)) {
        try {
          const res = await uploadPdf(file);
          const item = {
            id: crypto.randomUUID(),
            name: res.name,
            chunks: res.chunks,
          };
          setPdfs((p) => [...p, item]);
          setActivePdfId(item.id);
          pushNotice(
            `${res.name} uploaded${res.chunks ? ` (${res.chunks} chunks)` : ""}. You can ask questions now.`
          );
        } catch (err) {
          pushNotice(`Could not upload ${file.name}. ${errorMessage(err)}`);
        }
      }
    } finally {
      setUploading(false);
    }
  };

  const handleSend = async (question) => {
    const userMsg = { id: crypto.randomUUID(), role: "user", content: question };
    patchActive((c) => ({
      ...c,
      title: c.messages.length === 0 ? question.slice(0, 40) : c.title,
      messages: [...c.messages, userMsg],
    }));
    setLoading(true);

    try {
      const data = await askQuestion(question);

      patchActive((c) => ({
        ...c,
        messages: [
          ...c.messages,
          {
            id: crypto.randomUUID(),
            role: "assistant",
            content: data.answer || "The server returned an empty answer.",
            confidence: data.confidence,
            criticPassed: data.criticPassed,
            attempts: data.attempts,
            refused: data.refused,
            sources: data.sources,
          },
        ],
      }));
    } catch (err) {
      pushNotice(errorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => patchActive((c) => ({ ...c, messages: [] }));

  const handleDownload = () => {
    const body = activeChat.messages
      .map((m) => `${m.role === "user" ? "You" : "Assistant"}: ${m.content}`)
      .join("\n\n");
    const url = URL.createObjectURL(new Blob([body], { type: "text/plain" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = "chat.txt";
    a.click();
    URL.revokeObjectURL(url);
  };

  /* ---------- render ---------- */
  if (!started) return <Landing onStart={() => setStarted(true)} />;

  if (!authChecked) {
    return (
      <div className="flex h-full items-center justify-center bg-neon">
        <Loader2 size={28} className="animate-spin text-cobalt" />
      </div>
    );
  }

  if (!user) {
    return (
      <AuthPage
        onAuthed={handleAuthed}
        onBack={() => setStarted(false)}
      />
    );
  }

  return (
    <div className="flex h-full overflow-hidden bg-app text-ink">
      <Sidebar
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        chats={chats}
        activeChatId={activeChat.id}
        onNewChat={handleNewChat}
        onSelectChat={setActiveChatId}
        pdfs={pdfs}
        activePdfId={activePdfId}
        onSelectPdf={setActivePdfId}
        user={user}
        onLogout={handleLogout}
      />

      <main className="flex min-w-0 flex-1 flex-col">
        {/* Top bar */}
        <header className="flex h-14 shrink-0 items-center gap-2 border-b border-line px-3">
          {!sidebarOpen && (
            <IconButton label="Open sidebar" onClick={() => setSidebarOpen(true)}>
              <PanelLeft size={18} />
            </IconButton>
          )}
          <h1 className="truncate px-1 text-sm font-medium">
            {activeChat.title}
          </h1>

          <div className="ml-auto flex items-center gap-1">
            <IconButton label="Download chat" onClick={handleDownload}>
              <Download size={18} />
            </IconButton>
            <IconButton label="Clear chat" onClick={handleClear}>
              <Trash2 size={18} />
            </IconButton>
            <IconButton
              label="Toggle theme"
              onClick={() => setDark((d) => !d)}
            >
              {dark ? <Sun size={18} /> : <Moon size={18} />}
            </IconButton>
          </div>
        </header>

        <ChatBox
          messages={activeChat.messages}
          loading={loading}
          uploading={uploading}
          activePdfName={activePdf?.name}
          onSend={handleSend}
          onUpload={handleUpload}
        />
      </main>
    </div>
  );
}

function IconButton({ label, onClick, children }) {
  return (
    <button
      onClick={onClick}
      aria-label={label}
      title={label}
      className="flex h-9 w-9 items-center justify-center rounded-lg text-muted transition hover:bg-surface-2 hover:text-ink"
    >
      {children}
    </button>
  );
}
