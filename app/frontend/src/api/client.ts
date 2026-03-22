/** 开发时走 Vite proxy；生产可设 VITE_API_BASE */
const BASE = import.meta.env.VITE_API_BASE ?? "";

export async function uploadMicroplastics(form: FormData) {
  const res = await fetch(`${BASE}/api/upload-microplastics`, {
    method: "POST",
    body: form,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as { detail?: string }).detail ?? res.statusText);
  return data;
}

export async function searchDatasets() {
  const res = await fetch(`${BASE}/api/search-datasets`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getStatistics(accession: string, version?: number, source?: string) {
  const p = new URLSearchParams();
  if (version != null) p.set("version", String(version));
  if (source) p.set("source", source);
  const q = p.toString();
  const res = await fetch(
    `${BASE}/api/datasets/${encodeURIComponent(accession)}/statistics${q ? `?${q}` : ""}`
  );
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function uploadStatistics(accession: string, file: File, version?: number) {
  const fd = new FormData();
  fd.append("statistics_file", file);
  if (version != null) fd.append("version", String(version));
  const res = await fetch(
    `${BASE}/api/datasets/${encodeURIComponent(accession)}/upload-statistics`,
    { method: "POST", body: fd }
  );
  const data = await res.json();
  if (data.status === "error") return data;
  if (!res.ok) throw new Error((data as { detail?: string }).detail ?? res.statusText);
  return data;
}

export async function aggregateStatistics(accession: string, version?: number, force = false) {
  const p = new URLSearchParams();
  if (version != null) p.set("version", String(version));
  if (force) p.set("force", "true");
  const res = await fetch(
    `${BASE}/api/datasets/${encodeURIComponent(accession)}/aggregate-statistics?${p}`,
    { method: "POST" }
  );
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function llmEvaluate(
  accession: string,
  modes: string[],
  version?: number
) {
  const p = version != null ? `?version=${version}` : "";
  const res = await fetch(
    `${BASE}/api/datasets/${encodeURIComponent(accession)}/llm/evaluate${p}`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ modes }),
    }
  );
  const data = await res.json();
  if (!res.ok) throw new Error((data as { detail?: string }).detail ?? res.statusText);
  return data;
}

export async function llmHistory(accession: string, version?: number) {
  const p = version != null ? `?version=${version}` : "";
  const res = await fetch(
    `${BASE}/api/datasets/${encodeURIComponent(accession)}/llm/history${p}`
  );
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function listGuides() {
  const res = await fetch(`${BASE}/api/guides`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function fetchGuideMarkdown(url: string) {
  const res = await fetch(url.startsWith("http") ? url : `${BASE}${url}`);
  if (!res.ok) throw new Error(await res.text());
  return res.text();
}
