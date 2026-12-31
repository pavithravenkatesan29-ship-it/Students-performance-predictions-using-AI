const configuredBase = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
const normalizedBase = /^https?:\/\//i.test(configuredBase)
  ? configuredBase
  : `https://${configuredBase}`;
const API_BASE = normalizedBase.replace(/\/+$/, "");

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
    });
  } catch {
    throw new Error("Could not reach the API. Check that the backend is running.");
  }

  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = body.detail;
    throw new Error(typeof detail === "string" ? detail : "The request could not be completed.");
  }
  return body;
}

export function createAssessment(payload) {
  return request("/api/assessments", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function askAcademicQuestion(studentId, question) {
  return request("/api/chat", {
    method: "POST",
    body: JSON.stringify({ student_id: studentId, question }),
  });
}
