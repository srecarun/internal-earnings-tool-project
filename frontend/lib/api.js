const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

export async function fetchEarningsSummary(query) {
  const url = new URL("/api/earnings-summary", BACKEND_URL);
  url.searchParams.set("query", query);

  const res = await fetch(url.toString(), { cache: "no-store" });
  if (!res.ok) {
    const message = await parseError(res);
    throw new Error(message);
  }

  return res.json();
}

export async function downloadSummaryPdf(summary) {
  const url = new URL("/api/earnings-summary/pdf", BACKEND_URL);
  const res = await fetch(url.toString(), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ summary })
  });

  if (!res.ok) {
    const message = await parseError(res);
    throw new Error(message);
  }

  return res.blob();
}

async function parseError(res) {
  try {
    const data = await res.json();
    return data.detail || `Request failed with status ${res.status}`;
  } catch {
    return `Request failed with status ${res.status}`;
  }
}
