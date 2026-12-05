import {
  FileText,
  LogOut,
  MessageSquare,
  PanelLeftClose,
  Plus,
} from "lucide-react";

/**
 * Props
 *  open, onClose
 *  chats: [{ id, title }]      activeChatId, onNewChat, onSelectChat(id)
 *  pdfs:  [{ id, name }]       activePdfId, onSelectPdf(id)
 *  user: { email }             onLogout()
 */
export default function Sidebar({
  open,
  onClose,
  chats,
  activeChatId,
  onNewChat,
  onSelectChat,
  pdfs,
  activePdfId,
  onSelectPdf,
  user,
  onLogout,
}) {
  return (
    <>
      {/* Mobile backdrop */}
      {open && (
        <div
          onClick={onClose}
          className="fixed inset-0 z-20 bg-black/50 md:hidden"
          aria-hidden="true"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-30 flex w-72 flex-col border-r border-line bg-surface transition-all duration-200 md:static ${
          open ? "translate-x-0 md:ml-0" : "-translate-x-full md:-ml-72"
        }`}
      >
        {/* Brand */}
        <div className="flex items-center justify-between px-4 py-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-neon text-sm font-bold text-black">
              S
            </div>
            <div className="leading-tight">
              <p className="text-sm font-semibold">Self-Healing RAG</p>
              <p className="text-xs text-muted">Document assistant</p>
            </div>
          </div>
          <button
            onClick={onClose}
            aria-label="Collapse sidebar"
            className="rounded-lg p-1.5 text-muted transition hover:bg-surface-2 hover:text-ink"
          >
            <PanelLeftClose size={18} />
          </button>
        </div>

        <div className="px-3">
          <button
            onClick={onNewChat}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-cobalt px-3 py-2.5 text-sm font-semibold text-white transition hover:bg-cobalt-dark"
          >
            <Plus size={16} /> New chat
          </button>
        </div>

        <div className="mt-5 flex-1 space-y-6 overflow-y-auto px-3 pb-4">
          {/* Documents */}
          <section>
            <h3 className="mb-1.5 px-3 text-xs font-semibold uppercase tracking-wider text-muted">
              Documents ({pdfs.length})
            </h3>
            {pdfs.length === 0 && (
              <p className="px-3 text-sm text-muted">No PDFs uploaded yet.</p>
            )}
            {pdfs.map((p) => (
              <Item
                key={p.id}
                active={p.id === activePdfId}
                onClick={() => onSelectPdf(p.id)}
                icon={<FileText size={16} />}
                label={p.name}
              />
            ))}
          </section>

          {/* History */}
          <section>
            <h3 className="mb-1.5 px-3 text-xs font-semibold uppercase tracking-wider text-muted">
              History
            </h3>
            {chats.map((c) => (
              <Item
                key={c.id}
                active={c.id === activeChatId}
                onClick={() => onSelectChat(c.id)}
                icon={<MessageSquare size={16} />}
                label={c.title}
              />
            ))}
          </section>
        </div>

        <div className="border-t border-line px-3 py-3">
          {user && (
            <div className="flex items-center gap-2.5 rounded-lg px-2 py-1.5">
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-cobalt text-xs font-bold uppercase text-white">
                {user.email?.[0] ?? "?"}
              </div>
              <div className="min-w-0 flex-1 leading-tight">
                <p className="truncate text-sm font-medium" title={user.email}>
                  {user.email}
                </p>
                <p className="text-xs text-muted">Signed in</p>
              </div>
              <button
                onClick={onLogout}
                aria-label="Sign out"
                title="Sign out"
                className="rounded-lg p-2 text-muted transition hover:bg-surface-2 hover:text-ink"
              >
                <LogOut size={16} />
              </button>
            </div>
          )}
          <p className="mt-2 px-2 text-xs text-muted">
            Developed by Harshitha Nadigatla
          </p>
        </div>
      </aside>
    </>
  );
}

function Item({ active, onClick, icon, label }) {
  return (
    <button
      onClick={onClick}
      className={`flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-left text-sm transition ${
        active
          ? "bg-surface-2 text-ink"
          : "text-muted hover:bg-surface-2 hover:text-ink"
      }`}
    >
      <span
        className={`h-4 w-0.5 shrink-0 rounded-full ${
          active ? "bg-cobalt dark:bg-neon" : "bg-transparent"
        }`}
      />
      <span className="shrink-0">{icon}</span>
      <span className="truncate">{label}</span>
    </button>
  );
}
