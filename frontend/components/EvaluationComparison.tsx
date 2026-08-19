"use client";

import { useState } from "react";

const metrics = [
  {
    task: "Reasoning",
    baseline: 93.8,
    candidate: 95.1,
    passed: true,
  },
  {
    task: "Citation",
    baseline: 98.9,
    candidate: 97.8,
    passed: false,
  },
  {
    task: "Retrieval",
    baseline: 96.7,
    candidate: 97.5,
    passed: true,
  },
  {
    task: "Extraction",
    baseline: 97.2,
    candidate: 97.6,
    passed: true,
  },
  {
    task: "Abstention",
    baseline: 90.4,
    candidate: 88.7,
    passed: false,
  },
];

export function EvaluationComparison() {
  const [selected, setSelected] = useState(
    "Citation",
  );

  const current = metrics.find(
    (metric) => metric.task === selected,
  )!;

  return (
    <section
      style={{
        display: "grid",
        gridTemplateColumns: "1fr 360px",
        gap: 24,
        marginTop: 28,
      }}
    >
      <div>
        {metrics.map((metric) => (
          <button
            key={metric.task}
            onClick={() =>
              setSelected(metric.task)
            }
            style={{
              width: "100%",
              display: "grid",
              gridTemplateColumns:
                "1fr 90px 90px 80px",
              padding: 14,
              border: "1px solid #ddd",
              background:
                selected === metric.task
                  ? "#f5f3f0"
                  : "white",
              textAlign: "left",
              marginBottom: 8,
            }}
          >
            <strong>{metric.task}</strong>
            <span>{metric.baseline}%</span>
            <span>{metric.candidate}%</span>
            <span>
              {metric.passed
                ? "PASS"
                : "BLOCK"}
            </span>
          </button>
        ))}
      </div>

      <aside
        style={{
          borderLeft: "1px solid #ddd",
          paddingLeft: 20,
        }}
      >
        <h2>{current.task}</h2>
        <p>
          Baseline: {current.baseline}%
        </p>
        <p>
          Candidate: {current.candidate}%
        </p>

        {!current.passed && (
          <>
            <strong>Promotion blocker</strong>
            <p>
              Inspect failing cases and traces before
              promotion.
            </p>
            <button>
              Open failing cases
            </button>
          </>
        )}
      </aside>
    </section>
  );
}
