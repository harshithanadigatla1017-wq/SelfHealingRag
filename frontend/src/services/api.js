import axios from "axios";

/* ------------------------------------------------------------------
   Change these if your FastAPI routes or field names are different.
   Open http://127.0.0.1:8000/docs to see the exact names.
------------------------------------------------------------------- */
export const API_BASE = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8001";

const ENDPOINTS = {
  upload: "/upload",
  chat: "/chat",
  login: "/auth/login",
  signup: "/auth/signup",
  me: "/auth/me",
};

// Form field name your upload route expects (e.g. `file: UploadFile`)
const UPLOAD_FIELD = "file";

const http = axios.create({ baseURL: API_BASE, timeout: 120000 });

/* ---------- sign-in token ---------- */

const TOKEN_KEY = "auth_token";

export function getToken() {
  try {
    return localStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setToken(token) {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token);
    else localStorage.removeItem(TOKEN_KEY);
  } catch {
    /* storage unavailable */
  }
}

// App registers a function here to be called when the server says
// "not signed in" (expired or invalid token).
let unauthorizedHandler = null;
export function onUnauthorized(fn) {
  unauthorizedHandler = fn;
}

// Send the token with every request.
http.interceptors.request.use((config) => {
  const token = getToken();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// A 401 anywhere except the login/signup forms means the session is over.
http.interceptors.response.use(
  (res) => res,
  (err) => {
    const url = err.config?.url ?? "";
    const isAuthForm =
      url.startsWith(ENDPOINTS.login) || url.startsWith(ENDPOINTS.signup);
    if (err.response?.status === 401 && !isAuthForm) {
      setToken(null);
      unauthorizedHandler?.();
    }
    return Promise.reject(err);
  }
);

/* ---------- helpers ---------- */

const REFUSAL_TEXT =
  /(don'?t|do not|does not) (have|contain) enough (verified )?information|couldn'?t find a reliable answer|could not generate a sufficiently supported answer/i;
const REFUSAL_STATUS =
  /no_supporting|insufficient|refus|not_found|unsupported|validation_failed/i;

// Accepts 0-1 or 0-100, numbers or strings like "90%"
function toPercent(v) {
  if (v === undefined || v === null) return undefined;
  const n = Number(String(v).replace("%", "").trim());
  if (!Number.isFinite(n)) return undefined;
  return n <= 1 ? n * 100 : n;
}

// Accepts true / "YES" / "pass" / "valid" etc.
function toBool(v) {
  if (typeof v === "boolean") return v;
  if (v === undefined || v === null) return undefined;
  return /^(yes|true|pass|passed|valid|supported|ok)$/i.test(String(v).trim());
}

function toSourceText(s) {
  if (typeof s === "string") return s;
  return (
    s?.text ?? s?.content ?? s?.chunk ?? s?.document ?? JSON.stringify(s)
  );
}

export function errorMessage(err) {
  if (err.response) {
    const d = err.response.data?.detail ?? err.response.data;
    if (typeof d === "string") return d;
    if (Array.isArray(d)) return d.map((x) => x.msg ?? JSON.stringify(x)).join("; ");
    return `Server error (${err.response.status}).`;
  }
  if (err.request) {
    return `Cannot reach the backend at ${API_BASE}. Is uvicorn running?`;
  }
  return err.message ?? "Something went wrong.";
}

/* ---------- API calls ---------- */

export async function signup(email, password) {
  const { data } = await http.post(ENDPOINTS.signup, { email, password });
  setToken(data.token);
  return data.user;
}

export async function login(email, password) {
  const { data } = await http.post(ENDPOINTS.login, { email, password });
  setToken(data.token);
  return data.user;
}

export async function fetchMe() {
  const { data } = await http.get(ENDPOINTS.me);
  return data.user;
}

export function logout() {
  setToken(null);
}

export async function uploadPdf(file) {
  const form = new FormData();
  form.append(UPLOAD_FIELD, file);
  const { data } = await http.post(ENDPOINTS.upload, form);
  return {
    name: data?.filename ?? data?.file_name ?? data?.name ?? file.name,
    chunks: data?.chunks ?? data?.total_chunks ?? data?.num_chunks,
    characters: data?.characters ?? data?.total_characters,
  };
}

export async function askQuestion(question) {
  const { data } = await http.post(ENDPOINTS.chat, { question });

  const answer = data?.answer ?? data?.response ?? data?.result ?? "";
  const refused =
    data?.refused ??
    (REFUSAL_STATUS.test(String(data?.status ?? "")) ||
      REFUSAL_STATUS.test(String(data?.critic_reason ?? "")) ||
      REFUSAL_TEXT.test(answer));

  const rawSources = data?.sources ?? data?.chunks ?? data?.retrieved_chunks ?? [];
  const sources = (Array.isArray(rawSources) ? rawSources : [rawSources]).map(
    toSourceText
  );

  const critic = toBool(
    data?.validation ??
      data?.critic_passed ??
      data?.critic ??
      data?.verified ??
      data?.validated
  );

  return {
    answer,
    refused,
    confidence: toPercent(data?.confidence ?? data?.confidence_score),
    criticPassed: refused ? false : critic,
    attempts: data?.attempts ?? (data?.retries != null ? data.retries + 1 : 1),
    sources,
  };
}