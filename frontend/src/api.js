const API_URL = (
  import.meta.env.VITE_API_URL || "http://localhost:8000"
).replace(/\/$/, "");

export async function getJson(path, params = {}) {
  const query = new URLSearchParams(
    Object.entries(params).filter(
      ([, v]) => v !== undefined && v !== null && v !== "",
    ),
  );
  const url = `${API_URL}${path}${query.size ? `?${query}` : ""}`;
  let res;
  try {
    res = await fetch(url);
  } catch {
    throw new Error(
      "Cannot reach the server. It may be waking up, so try again in a minute.",
    );
  }
  const body = await res.json().catch(() => null);
  if (!res.ok)
    throw new Error(body?.error?.message || `Request failed (${res.status})`);
  return body;
}

export const MODE_LABEL = { flight: "Flight", train: "Train", bus: "Bus" };

export const inr = (n) =>
  n == null ? "—" : `₹${Math.round(n).toLocaleString("en-IN")}`;

export const when = (iso) =>
  new Date(iso).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  });
