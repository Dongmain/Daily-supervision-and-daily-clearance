import type {
  ProviderMeta,
  ReportSubmissionResponse,
  ScoreboardResponse,
  TaskGenerationResponse,
} from "../types/api";

function resolveApiBase() {
  const configured = import.meta.env.VITE_API_BASE?.trim();
  if (!configured) {
    return "/api";
  }
  return configured.endsWith("/") ? configured.slice(0, -1) : configured;
}

const API_BASE = resolveApiBase();

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function fetchProviders() {
  return request<ProviderMeta[]>("/providers");
}

export function fetchCurrentTasks() {
  return request<TaskGenerationResponse | Record<string, never>>("/tasks/current");
}

export async function generateTasks(provider: string, file?: File | null) {
  const formData = new FormData();
  formData.append("provider", provider);
  if (file) {
    formData.append("strategy_file", file);
  }
  return request<TaskGenerationResponse>("/tasks/generate", {
    method: "POST",
    body: formData,
  });
}

export async function submitReport(
  provider: string,
  reportText: string,
  attachments: File[],
) {
  const formData = new FormData();
  formData.append("provider", provider);
  formData.append("report_text", reportText);
  attachments.forEach((file) => formData.append("attachments", file));
  return request<ReportSubmissionResponse>("/reports/submit", {
    method: "POST",
    body: formData,
  });
}

export function fetchScoreboard() {
  return request<ScoreboardResponse>("/scoreboard");
}
