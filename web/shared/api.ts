export function getApiUrl(): string {
  if (process.env.NEXT_PUBLIC_API_URL) {
    return process.env.NEXT_PUBLIC_API_URL;
  }
  if (typeof window !== "undefined") {
    return window.location.origin;
  }
  return "http://127.0.0.1:3000";
}

export const API_URL = getApiUrl();

export type User = { id: number; email: string; name: string; role: string };

export type Assignment = {
  id: number;
  title: string;
  description: string;
  access_code: string;
  due_date: string | null;
  created_at: string;
  submission_count: number;
};

export type Submission = {
  id: number;
  assignment_id: number;
  student_name: string;
  student_email: string;
  ai_score: number;
  plagiarism_score: number;
  analysis_json: string;
  plagiarism_json: string;
  status: string;
  created_at: string;
  content_preview: string;
};

export type HumanizeResult = {
  humanized_text: string;
  orig_word_count: number;
  orig_sentence_count: number;
  new_word_count: number;
  new_sentence_count: number;
  words_added: number;
  sentences_added: number;
};

export type PdfDetectResult = {
  ai_score: number;
  percentages: Record<string, number>;
  sentence_count: number;
  word_count: number;
  extracted_preview: string;
};

async function request<T>(path: string, options: RequestInit = {}, token?: string): Promise<T> {
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (options.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }
  const res = await fetch(`${getApiUrl()}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(typeof err.detail === "string" ? err.detail : "Request failed");
  }
  return res.json();
}

async function uploadBlob(path: string, file: File): Promise<Blob> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${getApiUrl()}${path}`, { method: "POST", body: form });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(typeof err.detail === "string" ? err.detail : "Request failed");
  }
  return res.blob();
}

export const api = {
  register: (data: { email: string; name: string; password: string; role?: string }) =>
    request<{ access_token: string; user: User }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ ...data, role: data.role || "instructor" }),
    }),

  login: (email: string, password: string) =>
    request<{ access_token: string; user: User }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),

  me: (token: string) => request<User>("/auth/me", {}, token),

  listAssignments: (token: string) =>
    request<Assignment[]>("/assignments", {}, token),

  createAssignment: (token: string, data: { title: string; description: string }) =>
    request<Assignment>("/assignments", {
      method: "POST",
      body: JSON.stringify(data),
    }, token),

  getAssignment: (token: string, id: number) =>
    request<Assignment>(`/assignments/${id}`, {}, token),

  getAssignmentByCode: (code: string) =>
    request<Assignment>(`/assignments/by-code/${code}`),

  listSubmissions: (token: string, assignmentId: number) =>
    request<Submission[]>(`/assignments/${assignmentId}/submissions`, {}, token),

  submitText: (code: string, data: { student_name: string; student_email: string; text: string }) =>
    request<Submission>(`/submit/${code}`, {
      method: "POST",
      body: JSON.stringify(data),
    }),

  submitPdf: (code: string, form: FormData) =>
    request<Submission>(`/submit/${code}/pdf`, { method: "POST", body: form }),

  checkPlagiarism: (text: string, assignmentId?: number) =>
    request<{ plagiarism_score: number; matches: { submission_id: number; student_name: string; similarity: number }[]; flagged: boolean }>(
      "/plagiarism/check",
      { method: "POST", body: JSON.stringify({ text, assignment_id: assignmentId ?? null }) },
    ),

  humanize: (data: { text: string; p_syn?: number; p_trans?: number; preserve_linebreaks?: boolean }) =>
    request<HumanizeResult>("/humanize", {
      method: "POST",
      body: JSON.stringify({
        text: data.text,
        p_syn: data.p_syn ?? 0.2,
        p_trans: data.p_trans ?? 0.2,
        preserve_linebreaks: data.preserve_linebreaks ?? true,
      }),
    }),

  analyzePdf: async (file: File): Promise<PdfDetectResult> => {
    const form = new FormData();
    form.append("file", file);
    const res = await fetch(`${getApiUrl()}/tools/pdf/analyze`, { method: "POST", body: form });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(typeof err.detail === "string" ? err.detail : "Analysis failed");
    }
    return res.json();
  },

  downloadAnnotatedPdf: (file: File) => uploadBlob("/tools/pdf/annotated", file),
};
