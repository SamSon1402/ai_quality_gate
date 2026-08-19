import { EvaluationComparison } from "../components/EvaluationComparison";

export default function Page() {
  return (
    <main
      style={{
        maxWidth: 1120,
        margin: "40px auto",
        padding: 24,
      }}
    >
      <p
        style={{
          textTransform: "uppercase",
          fontSize: 11,
        }}
      >
        Quality Gate
      </p>
      <h1>Candidate v42 vs production v41</h1>
      <p>
        Promotion is blocked when safety-critical regressions exceed policy.
      </p>

      <EvaluationComparison />
    </main>
  );
}
