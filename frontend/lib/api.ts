const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE
  ?? "http://localhost:8000";

export async function getEvaluationRun(
  runId: string,
) {
  const response = await fetch(
    `${API_BASE}/evaluation-runs/${runId}`,
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(
      "Failed to load evaluation run",
    );
  }

  return response.json();
}

export async function getPromotionDecision(
  runId: string,
) {
  const response = await fetch(
    `${API_BASE}/evaluation-runs/${runId}/promotion-decision`,
    { cache: "no-store" },
  );

  if (!response.ok) {
    throw new Error(
      "Failed to load promotion decision",
    );
  }

  return response.json();
}
