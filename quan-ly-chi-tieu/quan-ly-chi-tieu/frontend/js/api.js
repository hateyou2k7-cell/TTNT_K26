// Các module dùng chung cách xử lý JSON và lỗi HTTP.
async function apiRequest(path, options = {}) {
  const settings = { ...options };
  if (settings.body && typeof settings.body !== "string") {
    settings.body = JSON.stringify(settings.body);
  }
  const headers = new Headers(settings.headers);
  headers.set("Accept", "application/json");
  if (settings.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(path, { ...settings, headers });
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json") ? await response.json() : null;
  if (!response.ok) {
    throw new Error(data?.error || `Yêu cầu thất bại (HTTP ${response.status}).`);
  }
  return data;
}

function getApi(path, params = {}) {
  const query = new URLSearchParams(params).toString();
  return apiRequest(query ? `${path}?${query}` : path);
}
