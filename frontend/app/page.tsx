"use client";

/**
 * Ref Call — Football Rules Explainer
 * Full frontend MVP — connects to FastAPI backend at localhost:8000
 */

import { useState, useRef, useCallback } from "react";

const API_BASE = "http://127.0.0.1:8000";

type ControversyType =
  | "OFFSIDE"
  | "HANDBALL"
  | "FOUL_SEVERITY"
  | "SIMULATION"
  | "PENALTY"
  | "KEEPER_ENCROACHMENT"
  | "VAR_PROTOCOL";

type Verdict = "VALID_DECISION" | "INCORRECT_DECISION" | "DEBATABLE";

interface IncidentResponse {
  title: string;
  controversy_type: ControversyType;
  verdict: Verdict;
  verdict_reason: string;
  what_happened: string;
  the_rule: string;
  why_fans_are_confused: string;
  the_real_answer: string;
  law_reference: string;
  key_takeaway: string;
  confidence: number;
}

interface Controversy {
  id: string;
  tag: ControversyType;
  match: string;
  title: string;
  desc: string;
  description: string;
}

// ── Design tokens ─────────────────────────────────────────────────────────────
const T = {
  pitch: "#0A0F0A",
  surface: "#111811",
  surface2: "#1A221A",
  surface3: "#202E20",
  green: "#00FF87",
  greenDim: "#00C86A",
  white: "#F0F4F0",
  muted: "#6B7A6B",
  border: "#1E2B1E",
  border2: "#253225",
  red: "#FF4444",
  amber: "#FFB347",
};

// ── Famous controversies ──────────────────────────────────────────────────────
const CONTROVERSIES: Controversy[] = [
  {
    id: "arg_egy",
    tag: "OFFSIDE",
    match: "Argentina vs Egypt, WC2026",
    title: "Goal allowed despite offside claims",
    desc: "Everyone said it was rigged. What did Law 11 actually say?",
    description:
      "The goal was allowed but many fans claimed the player was clearly offside from the replay. Was the goal legal?",
  },
  {
    id: "handball",
    tag: "HANDBALL",
    match: "General rule",
    title: "Handball — natural arm position",
    desc: "Why do identical incidents get opposite decisions?",
    description:
      "A player's arm was struck by the ball in the penalty area. The referee did not award a penalty. Was this correct?",
  },
  {
    id: "var_offside",
    tag: "OFFSIDE",
    match: "General rule",
    title: "Armpit offside — why millimetres matter",
    desc: "How semi-automated offside technology draws the line.",
    description:
      "The VAR drew an offside line showing the attacker's armpit was ahead of the defender. Is the armpit really offside?",
  },
  {
    id: "simulation",
    tag: "SIMULATION",
    match: "General rule",
    title: "Simulation vs embellishment",
    desc: "When does going to ground become cheating?",
    description:
      "A player went to ground after minimal contact and received a yellow card for simulation. Was this the right call?",
  },
  {
    id: "keeper",
    tag: "KEEPER_ENCROACHMENT",
    match: "General rule",
    title: "Keeper off the line on a penalty",
    desc: "The 2023 rule change most fans don't know about.",
    description:
      "The goalkeeper moved off the goal line before the penalty was taken and the kick was saved. Should the penalty be retaken?",
  },
  {
    id: "red_card",
    tag: "FOUL_SEVERITY",
    match: "General rule",
    title: "Studs-up challenge — yellow or red?",
    desc: "What referees look for in tackle severity.",
    description:
      "A player made a studs-up tackle and received only a yellow card. Many fans felt it deserved a red. What does the law say?",
  },
];

const tagStyle = (tag: string) => {
  const map: Record<string, { bg: string; color: string; label: string }> = {
    OFFSIDE: { bg: "#0D2B1A", color: "#00FF87", label: "Offside" },
    HANDBALL: { bg: "#2B1A0D", color: "#FFB347", label: "Handball" },
    SIMULATION: { bg: "#2B0D0D", color: "#FF4444", label: "Simulation" },
    FOUL_SEVERITY: { bg: "#1A1A2B", color: "#A78BFA", label: "Foul" },
    PENALTY: { bg: "#2B1A2B", color: "#F472B6", label: "Penalty" },
    KEEPER_ENCROACHMENT: { bg: "#1A2B2B", color: "#38BDF8", label: "Encroachment" },
    VAR_PROTOCOL: { bg: "#2B2B0D", color: "#FDE047", label: "VAR" },
  };
  return map[tag] || { bg: "#1A1A1A", color: "#6B7A6B", label: tag };
};

const verdictStyle = (verdict: Verdict) => {
  if (verdict === "VALID_DECISION")
    return { color: T.green, label: "✓ Valid decision", border: T.green };
  if (verdict === "INCORRECT_DECISION")
    return { color: T.red, label: "✗ Incorrect call", border: T.red };
  return { color: T.amber, label: "~ Debatable", border: T.amber };
};

function Tag({ type }: { type: string }) {
  const s = tagStyle(type);
  return (
    <span
      style={{
        background: s.bg,
        color: s.color,
        fontSize: 11,
        fontWeight: 600,
        padding: "3px 10px",
        borderRadius: 20,
        letterSpacing: "0.04em",
        textTransform: "uppercase",
        fontFamily: "JetBrains Mono, monospace",
      }}
    >
      {s.label}
    </span>
  );
}

function Section({ label, text }: { label: string; text: string }) {
  return (
    <div style={{ marginBottom: 16 }}>
      <div
        style={{
          fontSize: 11,
          fontWeight: 600,
          color: T.muted,
          letterSpacing: "0.08em",
          textTransform: "uppercase",
          marginBottom: 5,
          fontFamily: "JetBrains Mono, monospace",
        }}
      >
        {label}
      </div>
      <p style={{ color: T.white, fontSize: 14, margin: 0, lineHeight: 1.7 }}>
        {text}
      </p>
    </div>
  );
}

function VerdictCard({ result }: { result: IncidentResponse }) {
  const [followup, setFollowup] = useState("");
  const [followupResult, setFollowupResult] = useState<IncidentResponse | null>(
    null
  );
  const [followupLoading, setFollowupLoading] = useState(false);
  const v = verdictStyle(result.verdict);

  const handleFollowup = async () => {
    if (!followup.trim()) return;
    setFollowupLoading(true);
    try {
      const res = await fetch(`${API_BASE}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ description: followup }),
      });
      if (!res.ok) throw new Error("Follow-up failed");
      const data: IncidentResponse = await res.json();
      setFollowupResult(data);
    } catch (e) {
      console.error(e);
    }
    setFollowupLoading(false);
    setFollowup("");
  };

  return (
    <div
      style={{
        background: T.surface,
        border: `1px solid ${T.border2}`,
        borderRadius: 12,
        overflow: "hidden",
        animation: "fadeSlideIn 0.35s ease",
      }}
    >
      <div
        style={{
          height: 3,
          background: v.color,
          animation: "sweepIn 0.6s ease",
        }}
      />

      <div
        style={{
          padding: "20px 24px 16px",
          borderBottom: `1px solid ${T.border}`,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 12,
            marginBottom: 10,
          }}
        >
          <Tag type={result.controversy_type} />
          <span
            style={{
              fontFamily: "JetBrains Mono, monospace",
              fontSize: 11,
              color: T.muted,
            }}
          >
            confidence {(result.confidence * 100).toFixed(0)}%
          </span>
        </div>
        <h2
          style={{
            color: T.white,
            fontSize: 20,
            fontWeight: 600,
            margin: 0,
            fontFamily: "Space Grotesk, sans-serif",
          }}
        >
          {result.title}
        </h2>
      </div>

      <div
        style={{
          padding: "14px 24px",
          background: T.surface2,
          borderBottom: `1px solid ${T.border}`,
          display: "flex",
          alignItems: "flex-start",
          gap: 14,
        }}
      >
        <span
          style={{
            color: v.color,
            fontWeight: 700,
            fontSize: 13,
            fontFamily: "Space Grotesk, sans-serif",
            whiteSpace: "nowrap",
            paddingTop: 2,
          }}
        >
          {v.label}
        </span>
        <p style={{ color: T.white, fontSize: 14, margin: 0, lineHeight: 1.6 }}>
          {result.verdict_reason}
        </p>
      </div>

      <div style={{ padding: "20px 24px" }}>
        <Section label="What happened" text={result.what_happened} />
        <Section label="The rule" text={result.the_rule} />
        <Section label="Why fans are confused" text={result.why_fans_are_confused} />

        <div
          style={{
            background: T.surface2,
            border: `1px solid ${T.border2}`,
            borderRadius: 8,
            padding: "14px 16px",
            marginBottom: 16,
          }}
        >
          <div
            style={{
              fontSize: 11,
              fontWeight: 600,
              color: T.muted,
              letterSpacing: "0.08em",
              textTransform: "uppercase",
              marginBottom: 6,
              fontFamily: "JetBrains Mono, monospace",
            }}
          >
            The real answer
          </div>
          <p style={{ color: T.white, fontSize: 14, margin: 0, lineHeight: 1.7 }}>
            {result.the_real_answer}
          </p>
        </div>

        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 6,
            background: T.surface2,
            border: `1px solid ${T.border2}`,
            borderRadius: 20,
            padding: "4px 12px",
            marginBottom: 16,
          }}
        >
          <span
            style={{
              fontSize: 11,
              color: T.muted,
              fontFamily: "JetBrains Mono, monospace",
            }}
          >
            📋 {result.law_reference}
          </span>
        </div>

        <div
          style={{
            background: "#001A0D",
            border: "1px solid #003320",
            borderRadius: 8,
            padding: "12px 16px",
          }}
        >
          <span
            style={{
              color: T.green,
              fontSize: 13,
              fontWeight: 500,
              fontFamily: "Space Grotesk, sans-serif",
            }}
          >
            Share this: &quot;{result.key_takeaway}&quot;
          </span>
        </div>
      </div>

      <div style={{ padding: "0 24px 20px" }}>
        <div style={{ display: "flex", gap: 8, marginTop: 4 }}>
          <input
            value={followup}
            onChange={(e) => setFollowup(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleFollowup()}
            placeholder="Ask a follow-up about this ruling…"
            style={{
              flex: 1,
              background: T.surface2,
              border: `1px solid ${T.border2}`,
              borderRadius: 8,
              color: T.white,
              fontSize: 13,
              padding: "10px 14px",
              outline: "none",
              fontFamily: "Inter, sans-serif",
            }}
          />
          <button
            onClick={handleFollowup}
            disabled={followupLoading || !followup.trim()}
            style={{
              background: followupLoading ? T.surface2 : T.surface3,
              border: `1px solid ${T.border2}`,
              color: T.white,
              borderRadius: 8,
              padding: "10px 16px",
              fontSize: 13,
              cursor: "pointer",
              fontFamily: "Space Grotesk, sans-serif",
            }}
          >
            {followupLoading ? "…" : "Ask"}
          </button>
        </div>

        {followupResult && (
          <div
            style={{
              marginTop: 12,
              padding: "14px 16px",
              background: T.surface2,
              borderRadius: 8,
              border: `1px solid ${T.border2}`,
            }}
          >
            <div
              style={{
                fontSize: 11,
                color: T.muted,
                marginBottom: 6,
                fontFamily: "JetBrains Mono, monospace",
                textTransform: "uppercase",
                letterSpacing: "0.08em",
              }}
            >
              Follow-up answer
            </div>
            <p
              style={{
                color: T.white,
                fontSize: 14,
                margin: 0,
                lineHeight: 1.65,
              }}
            >
              {followupResult.the_real_answer}
            </p>
            <div
              style={{
                marginTop: 8,
                fontSize: 12,
                color: T.muted,
                fontFamily: "JetBrains Mono, monospace",
              }}
            >
              {followupResult.law_reference}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function LoadingState() {
  return (
    <div
      style={{
        background: T.surface,
        border: `1px solid ${T.border2}`,
        borderRadius: 12,
        padding: "32px 24px",
        textAlign: "center",
      }}
    >
      <div style={{ marginBottom: 12 }}>
        <div
          style={{
            width: 40,
            height: 40,
            border: `2px solid ${T.border2}`,
            borderTopColor: T.green,
            borderRadius: "50%",
            animation: "spin 0.8s linear infinite",
            margin: "0 auto",
          }}
        />
      </div>
      <p
        style={{
          color: T.muted,
          fontSize: 14,
          margin: 0,
          fontFamily: "Space Grotesk, sans-serif",
        }}
      >
        Checking the rulebook…
      </p>
      <p
        style={{
          color: T.muted,
          fontSize: 12,
          margin: "4px 0 0",
          fontFamily: "JetBrains Mono, monospace",
        }}
      >
        classifier → retrieval → generation
      </p>
    </div>
  );
}

function AnalyzeView({ onResult }: { onResult: (r: IncidentResponse) => void }) {
  const [description, setDescription] = useState("");
  const [matchName, setMatchName] = useState("");
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<IncidentResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const handleFile = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setImageFile(file);
    const reader = new FileReader();
    reader.onload = (ev) => setImagePreview(ev.target?.result as string);
    reader.readAsDataURL(file);
  };

  const handleAnalyze = async () => {
    if (!description.trim() && !imageFile) return;
    setLoading(true);
    setResult(null);
    setError(null);

    try {
      const body: Record<string, string> = {
        description,
        match_name: matchName,
      };

      if (imageFile) {
        const b64 = await new Promise<string>((resolve) => {
          const reader = new FileReader();
          reader.onload = (ev) => {
            const result = ev.target?.result as string;
            resolve(result.split(",")[1]);
          };
          reader.readAsDataURL(imageFile);
        });
        body.image_base64 = b64;
        body.image_media_type = imageFile.type;
      }

      const res = await fetch(`${API_BASE}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Analysis failed");
      }

      const data: IncidentResponse = await res.json();
      setResult(data);
      onResult(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Analysis failed");
    }
    setLoading(false);
  };

  return (
    <div>
      <div
        onClick={() => fileRef.current?.click()}
        style={{
          border: `1.5px dashed ${imagePreview ? T.green : T.border2}`,
          borderRadius: 10,
          padding: "24px",
          textAlign: "center",
          cursor: "pointer",
          background: imagePreview ? "#001A0D" : T.surface,
          marginBottom: 14,
          transition: "all 0.2s",
        }}
      >
        <input
          ref={fileRef}
          type="file"
          accept="image/*"
          onChange={handleFile}
          style={{ display: "none" }}
        />
        {imagePreview ? (
          <div>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={imagePreview}
              alt="Upload preview"
              style={{
                maxHeight: 180,
                maxWidth: "100%",
                borderRadius: 6,
                objectFit: "contain",
              }}
            />
            <p
              style={{
                color: T.green,
                fontSize: 12,
                margin: "8px 0 0",
                fontFamily: "JetBrains Mono, monospace",
              }}
            >
              Screenshot uploaded ✓
            </p>
          </div>
        ) : (
          <>
            <div style={{ fontSize: 28, marginBottom: 8 }}>📷</div>
            <p
              style={{
                color: T.muted,
                fontSize: 14,
                margin: 0,
                fontFamily: "Space Grotesk, sans-serif",
              }}
            >
              Drop a screenshot or VAR freeze frame
            </p>
            <p style={{ color: T.muted, fontSize: 12, margin: "4px 0 0" }}>
              PNG, JPG — or just describe it below
            </p>
          </>
        )}
      </div>

      <input
        value={matchName}
        onChange={(e) => setMatchName(e.target.value)}
        placeholder="Match name  (e.g. Argentina vs Egypt, WC2026)"
        style={{
          width: "100%",
          background: T.surface,
          border: `1px solid ${T.border2}`,
          borderRadius: 8,
          color: T.white,
          fontSize: 14,
          padding: "11px 14px",
          outline: "none",
          fontFamily: "Inter, sans-serif",
          marginBottom: 10,
          boxSizing: "border-box",
        }}
      />

      <textarea
        value={description}
        onChange={(e) => setDescription(e.target.value)}
        placeholder="Describe the controversial moment… (e.g. The goal was allowed but the player looked offside from the replay)"
        rows={3}
        style={{
          width: "100%",
          background: T.surface,
          border: `1px solid ${T.border2}`,
          borderRadius: 8,
          color: T.white,
          fontSize: 14,
          padding: "11px 14px",
          outline: "none",
          fontFamily: "Inter, sans-serif",
          resize: "vertical",
          marginBottom: 12,
          boxSizing: "border-box",
        }}
      />

      <button
        onClick={handleAnalyze}
        disabled={loading || (!description.trim() && !imageFile)}
        style={{
          width: "100%",
          background: loading ? T.surface2 : T.green,
          color: loading ? T.muted : T.pitch,
          border: "none",
          borderRadius: 8,
          padding: "13px",
          fontSize: 15,
          fontWeight: 700,
          cursor: loading ? "not-allowed" : "pointer",
          fontFamily: "Space Grotesk, sans-serif",
          letterSpacing: "0.02em",
          transition: "all 0.15s",
        }}
      >
        {loading ? "Analyzing…" : "Check the rules →"}
      </button>

      {error && (
        <div
          style={{
            marginTop: 12,
            background: "#2B0D0D",
            border: "1px solid #5B1A1A",
            borderRadius: 8,
            padding: "12px 16px",
            color: T.red,
            fontSize: 13,
            fontFamily: "JetBrains Mono, monospace",
          }}
        >
          Error: {error}
        </div>
      )}

      <div style={{ marginTop: 20 }}>
        {loading && <LoadingState />}
        {result && !loading && <VerdictCard result={result} />}
      </div>
    </div>
  );
}

function BrowseView({ onResult }: { onResult: (r: IncidentResponse) => void }) {
  const [selected, setSelected] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<IncidentResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async (c: Controversy) => {
    setSelected(c.id);
    setLoading(true);
    setResult(null);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          description: c.description,
          match_name: c.match,
        }),
      });
      if (!res.ok) throw new Error("Analysis failed");
      const data: IncidentResponse = await res.json();
      setResult(data);
      onResult(data);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Analysis failed");
    }
    setLoading(false);
  };

  return (
    <div>
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: 10,
          marginBottom: 20,
        }}
      >
        {CONTROVERSIES.map((c) => {
          const isSelected = selected === c.id;
          return (
            <div
              key={c.id}
              onClick={() => handleAnalyze(c)}
              style={{
                background: isSelected ? T.surface2 : T.surface,
                border: `1px solid ${isSelected ? T.green : T.border2}`,
                borderRadius: 10,
                padding: "14px",
                cursor: "pointer",
                transition: "all 0.15s",
              }}
            >
              <Tag type={c.tag} />
              <h3
                style={{
                  color: T.white,
                  fontSize: 13,
                  fontWeight: 600,
                  margin: "8px 0 4px",
                  fontFamily: "Space Grotesk, sans-serif",
                  lineHeight: 1.4,
                }}
              >
                {c.title}
              </h3>
              <p
                style={{
                  color: T.muted,
                  fontSize: 12,
                  margin: 0,
                  lineHeight: 1.4,
                }}
              >
                {c.desc}
              </p>
            </div>
          );
        })}
      </div>

      {loading && <LoadingState />}
      {error && (
        <div
          style={{
            color: T.red,
            fontSize: 13,
            padding: "12px 16px",
            background: "#2B0D0D",
            borderRadius: 8,
            fontFamily: "JetBrains Mono, monospace",
          }}
        >
          {error}
        </div>
      )}
      {result && !loading && <VerdictCard result={result} />}
    </div>
  );
}

function HistoryView({
  history,
  onSelect,
}: {
  history: IncidentResponse[];
  onSelect: (item: IncidentResponse) => void;
}) {
  if (history.length === 0) {
    return (
      <div style={{ textAlign: "center", padding: "48px 0", color: T.muted }}>
        <div style={{ fontSize: 32, marginBottom: 12 }}>📋</div>
        <p style={{ fontFamily: "Space Grotesk, sans-serif", fontSize: 14 }}>
          No analyses yet. Run one from the Analyze tab.
        </p>
      </div>
    );
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
      {history.map((item, i) => {
        const v = verdictStyle(item.verdict);
        return (
          <div
            key={i}
            onClick={() => onSelect(item)}
            style={{
              background: T.surface,
              border: `1px solid ${T.border2}`,
              borderRadius: 8,
              padding: "14px 16px",
              cursor: "pointer",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              transition: "border-color 0.15s",
            }}
          >
            <div>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  marginBottom: 4,
                }}
              >
                <Tag type={item.controversy_type} />
                <span
                  style={{
                    color: v.color,
                    fontSize: 12,
                    fontWeight: 600,
                    fontFamily: "JetBrains Mono, monospace",
                  }}
                >
                  {v.label}
                </span>
              </div>
              <p
                style={{
                  color: T.white,
                  fontSize: 13,
                  margin: 0,
                  fontFamily: "Space Grotesk, sans-serif",
                }}
              >
                {item.title}
              </p>
            </div>
            <span style={{ color: T.muted, fontSize: 18 }}>→</span>
          </div>
        );
      })}
    </div>
  );
}

export default function RefCallApp() {
  const [tab, setTab] = useState<"analyze" | "browse" | "history">("analyze");
  const [history, setHistory] = useState<IncidentResponse[]>([]);
  const [historyView, setHistoryView] = useState<IncidentResponse | null>(null);

  const addToHistory = useCallback((result: IncidentResponse) => {
    setHistory((prev) => {
      const exists = prev.find((r) => r.title === result.title);
      if (exists) return prev;
      return [result, ...prev].slice(0, 30);
    });
  }, []);

  const navItems = [
    { id: "analyze" as const, label: "Analyze moment", icon: "🔍" },
    { id: "browse" as const, label: "Famous controversies", icon: "⚡" },
    { id: "history" as const, label: "My searches", icon: "📋" },
  ];

  return (
    <>
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500&family=JetBrains+Mono:wght@400;600&display=swap');

        * { box-sizing: border-box; margin: 0; padding: 0; }

        ::-webkit-scrollbar { width: 4px; }
        ::-webkit-scrollbar-track { background: ${T.pitch}; }
        ::-webkit-scrollbar-thumb { background: ${T.border2}; border-radius: 2px; }

        input::placeholder, textarea::placeholder { color: ${T.muted}; }
        input:focus, textarea:focus { border-color: ${T.green} !important; }

        @keyframes sweepIn {
          from { width: 0; }
          to   { width: 100%; }
        }

        @keyframes fadeSlideIn {
          from { opacity: 0; transform: translateY(8px); }
          to   { opacity: 1; transform: translateY(0); }
        }

        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        .nav-item:hover {
          background: ${T.surface2} !important;
          color: ${T.white} !important;
        }
      `}</style>

      <div style={{ display: "flex", minHeight: "100vh" }}>
        <div
          style={{
            width: 240,
            background: T.surface,
            borderRight: `1px solid ${T.border}`,
            display: "flex",
            flexDirection: "column",
            padding: "28px 16px",
            flexShrink: 0,
          }}
        >
          <div style={{ marginBottom: 36, paddingLeft: 8 }}>
            <div
              style={{
                fontFamily: "Space Grotesk, sans-serif",
                fontSize: 22,
                fontWeight: 700,
                color: T.white,
                letterSpacing: "-0.02em",
                lineHeight: 1,
              }}
            >
              Ref<span style={{ color: T.green }}>Call</span>
            </div>
            <div
              style={{
                fontFamily: "JetBrains Mono, monospace",
                fontSize: 10,
                color: T.muted,
                marginTop: 4,
                letterSpacing: "0.06em",
              }}
            >
              IFAB LAWS 2026/27
            </div>
          </div>

          <nav style={{ display: "flex", flexDirection: "column", gap: 4 }}>
            {navItems.map((n) => (
              <button
                key={n.id}
                className="nav-item"
                onClick={() => {
                  setTab(n.id);
                  setHistoryView(null);
                }}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 10,
                  padding: "10px 12px",
                  borderRadius: 8,
                  background: tab === n.id ? T.surface2 : "transparent",
                  border:
                    tab === n.id
                      ? `1px solid ${T.border2}`
                      : "1px solid transparent",
                  color: tab === n.id ? T.white : T.muted,
                  fontSize: 14,
                  fontFamily: "Space Grotesk, sans-serif",
                  fontWeight: tab === n.id ? 500 : 400,
                  cursor: "pointer",
                  textAlign: "left",
                  transition: "all 0.15s",
                }}
              >
                <span style={{ fontSize: 16 }}>{n.icon}</span>
                {n.label}
              </button>
            ))}
          </nav>

          <div style={{ flex: 1 }} />

          <div
            style={{
              borderTop: `1px solid ${T.border}`,
              paddingTop: 16,
              paddingLeft: 8,
            }}
          >
            <div
              style={{
                fontSize: 11,
                color: T.muted,
                fontFamily: "JetBrains Mono, monospace",
                lineHeight: 1.6,
              }}
            >
              <div>Backend: FastAPI</div>
              <div>RAG: Qdrant + MiniLM</div>
              <div>LLM: Llama 3.2 → Claude</div>
            </div>
          </div>
        </div>

        <div style={{ flex: 1, overflowY: "auto" }}>
          <div
            style={{ maxWidth: 680, margin: "0 auto", padding: "32px 24px" }}
          >
            <div style={{ marginBottom: 28 }}>
              {tab === "analyze" && (
                <>
                  <h1
                    style={{
                      fontFamily: "Space Grotesk, sans-serif",
                      fontSize: 28,
                      fontWeight: 700,
                      color: T.white,
                      letterSpacing: "-0.02em",
                      lineHeight: 1.2,
                      marginBottom: 6,
                    }}
                  >
                    Was it really cheating?
                  </h1>
                  <p
                    style={{
                      color: T.muted,
                      fontSize: 15,
                      lineHeight: 1.6,
                    }}
                  >
                    Upload a screenshot or describe the incident. Get the actual
                    IFAB rule, not a pundit&apos;s opinion.
                  </p>
                </>
              )}
              {tab === "browse" && (
                <>
                  <h1
                    style={{
                      fontFamily: "Space Grotesk, sans-serif",
                      fontSize: 28,
                      fontWeight: 700,
                      color: T.white,
                      letterSpacing: "-0.02em",
                      marginBottom: 6,
                    }}
                  >
                    Famous controversies
                  </h1>
                  <p
                    style={{
                      color: T.muted,
                      fontSize: 15,
                      lineHeight: 1.6,
                    }}
                  >
                    The decisions that broke the internet — explained by the
                    Laws of the Game.
                  </p>
                </>
              )}
              {tab === "history" && (
                <>
                  <h1
                    style={{
                      fontFamily: "Space Grotesk, sans-serif",
                      fontSize: 28,
                      fontWeight: 700,
                      color: T.white,
                      letterSpacing: "-0.02em",
                      marginBottom: 6,
                    }}
                  >
                    My searches
                  </h1>
                  <p
                    style={{
                      color: T.muted,
                      fontSize: 15,
                      lineHeight: 1.6,
                    }}
                  >
                    Your previous rulings, all in one place.
                  </p>
                </>
              )}
            </div>

            {tab === "analyze" && (
              <AnalyzeView onResult={addToHistory} />
            )}
            {tab === "browse" && <BrowseView onResult={addToHistory} />}
            {tab === "history" && (
              <>
                {historyView ? (
                  <div>
                    <button
                      onClick={() => setHistoryView(null)}
                      style={{
                        background: "transparent",
                        border: `1px solid ${T.border2}`,
                        color: T.muted,
                        borderRadius: 8,
                        padding: "8px 14px",
                        fontSize: 13,
                        cursor: "pointer",
                        marginBottom: 16,
                        fontFamily: "Space Grotesk, sans-serif",
                      }}
                    >
                      ← Back to list
                    </button>
                    <VerdictCard result={historyView} />
                  </div>
                ) : (
                  <HistoryView
                    history={history}
                    onSelect={(item) => setHistoryView(item)}
                  />
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </>
  );
}
