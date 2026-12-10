import { useState, type CSSProperties, type ReactNode } from "react";
import {
  STYLE_PACKS,
  buildDesignSpec,
  getStylePack,
  type CornerFeel,
  type MotionFeel,
  type StylePackId,
  type StyleProfile,
  type ThemeMode,
} from "./styles";
import "./intro.css";

type ScreenView = "today" | "stats" | "session";
export type IntroDest = "apps" | "inspire" | "games" | "new" | "devices";

type IntroProps = {
  profile: StyleProfile;
  onChangeProfile: (p: StyleProfile) => void;
  onComplete: (dest?: IntroDest) => void;
  existingAppsCount: number;
};

const MOTION_CSS: Record<MotionFeel, { dur: string; ease: string; press: string; label: string; note: string }> = {
  calm: {
    dur: "340ms",
    ease: "cubic-bezier(0.25, 0.1, 0.25, 1)",
    press: "0.985",
    label: "Calm",
    note: "Soft glides, zero bounce",
  },
  snappy: {
    dur: "200ms",
    ease: "cubic-bezier(0.22, 1, 0.36, 1)",
    press: "0.965",
    label: "Snappy",
    note: "Crisp native response",
  },
  bouncy: {
    dur: "320ms",
    ease: "cubic-bezier(0.34, 1.56, 0.64, 1)",
    press: "0.925",
    label: "Bouncy",
    note: "Playful tactile spring",
  },
};

function resolveDark(pack: StylePackId, mode: ThemeMode): boolean {
  if (mode === "dark") return true;
  if (mode === "light") return false;
  return pack === "obsidian";
}

function phoneVars(profile: StyleProfile): CSSProperties {
  const m = MOTION_CSS[profile.motion];
  return {
    "--m-dur": m.dur,
    "--m-ease": m.ease,
    "--m-press": m.press,
    "--r-card": profile.corners === "plush" ? "22px" : "12px",
    "--r-row": profile.corners === "plush" ? "16px" : "10px",
    "--r-pill": profile.corners === "plush" ? "999px" : "10px",
    "--r-sheet": profile.corners === "plush" ? "28px" : "16px",
  } as CSSProperties;
}

/* ---------- Crisp Lucide-grade SVG icon primitives ---------- */
const PI = {
  flame: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d="M12 3q1 4 4 6.5t3 5.5a1 1 0 0 1-14 0 5 5 0 0 1 1-3 1 1 0 0 0 5 0c0-2-1.5-3-1.5-5q0-2 2.5-4" />
    </svg>
  ),
  play: (
    <svg viewBox="0 0 24 24" fill="currentColor">
      <path d="M7.5 5.653c0-1.427 1.529-2.33 2.779-1.643l11.54 6.347c1.295.712 1.295 2.573 0 3.286L10.28 19.99c-1.25.687-2.779-.217-2.779-1.643V5.653Z" />
    </svg>
  ),
  pause: (
    <svg viewBox="0 0 24 24" fill="currentColor">
      <rect x="6" y="5" width="4.2" height="14" rx="1.4" />
      <rect x="13.8" y="5" width="4.2" height="14" rx="1.4" />
    </svg>
  ),
  check: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.8" strokeLinecap="round" strokeLinejoin="round">
      <path d="M20 6 9 17l-5-5" />
    </svg>
  ),
  sun: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2M12 20v2m-7.07-14.07 1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41" />
    </svg>
  ),
  zap: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
      <path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z" />
    </svg>
  ),
  book: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
      <path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20" />
    </svg>
  ),
  home: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
      <rect x="3" y="3" width="7" height="7" rx="2" />
      <rect x="14" y="3" width="7" height="7" rx="2" />
      <rect x="3" y="14" width="7" height="7" rx="2" />
      <rect x="14" y="14" width="7" height="7" rx="2" />
    </svg>
  ),
  chart: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
      <path d="M18 20V10M12 20V4M6 20v-6" />
    </svg>
  ),
  timer: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
      <circle cx="12" cy="13" r="8" />
      <path d="M12 9v4l2.5 1.5M9 2h6" />
    </svg>
  ),
  wifi: (
    <svg viewBox="0 0 20 15" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round">
      <path d="M2 5.2a11.5 11.5 0 0 1 16 0" />
      <path d="M5.2 8.4a7 7 0 0 1 9.6 0" />
      <circle cx="10" cy="12" r="1.2" fill="currentColor" stroke="none" />
    </svg>
  ),
  signal: (
    <svg viewBox="0 0 18 14" fill="currentColor">
      <rect x="1" y="9" width="2.6" height="4" rx="0.8" />
      <rect x="5.2" y="6.5" width="2.6" height="6.5" rx="0.8" />
      <rect x="9.4" y="3.8" width="2.6" height="9.2" rx="0.8" />
      <rect x="13.6" y="1" width="2.6" height="12" rx="0.8" opacity="0.35" />
    </svg>
  ),
  battery: (
    <svg viewBox="0 0 26 13" fill="none">
      <rect x="1" y="1" width="21" height="11" rx="3" stroke="currentColor" strokeWidth="1.4" opacity="0.55" />
      <rect x="3" y="3" width="15" height="7" rx="1.6" fill="currentColor" />
      <rect x="23" y="4.2" width="2" height="4.6" rx="1" fill="currentColor" opacity="0.55" />
    </svg>
  ),
};

/* ============================================================================
   UNIFIED SAMPLE APP DATA — 100% IDENTICAL ACROSS ALL 3 VISUAL STYLES
   Only visual design tokens, typography, surfaces, and chrome change.
   ============================================================================ */
const MODES = [
  { id: "focus", label: "Focus", title: "Deep Work", meta: "25 min · Ship core screen", cta: "Start 25m", pct: 74, time: "24:40" },
  { id: "move", label: "Move", title: "Morning Run", meta: "5.2 km · Easy river pace", cta: "Start run", pct: 86, time: "18:15" },
  { id: "read", label: "Read", title: "Evening Read", meta: "20 min · Chapter 4", cta: "Start 20m", pct: 62, time: "19:50" },
] as const;

const HABITS = [
  { id: 0, title: "Morning walk", sub: "15 min · Outdoors", icon: PI.sun },
  { id: 1, title: "Deep focus block", sub: "45 min · No phone", icon: PI.zap },
  { id: 2, title: "Read 15 pages", sub: "20 min · Before sleep", icon: PI.book },
];

const WEEK_DATA = [
  { day: "M", hrs: 1.8, pct: 56 },
  { day: "T", hrs: 2.4, pct: 76 },
  { day: "W", hrs: 1.5, pct: 48 },
  { day: "T", hrs: 2.9, pct: 92 },
  { day: "F", hrs: 2.2, pct: 70 },
  { day: "S", hrs: 1.6, pct: 52 },
  { day: "S", hrs: 2.6, pct: 84 },
];

type UnifiedPhoneProps = {
  pack: StylePackId;
  dark: boolean;
  profile: StyleProfile;
  syncedScreen?: ScreenView;
};

/**
 * The exact same "Today" personal focus & habits app rendered in Soft Tactile,
 * Sleek Obsidian, or Warm Editorial — so users pick purely on visual craft.
 */
function UnifiedPhone({ pack, dark, profile, syncedScreen }: UnifiedPhoneProps) {
  const [modeIdx, setModeIdx] = useState(0);
  const [checked, setChecked] = useState<number[]>([0, 1]);
  const [localTab, setLocalTab] = useState<"today" | "stats">("today");
  const [localSheet, setLocalSheet] = useState(false);
  const [running, setRunning] = useState(true);
  const [activeDay, setActiveDay] = useState(3);
  const [lastSynced, setLastSynced] = useState<ScreenView | undefined>(syncedScreen);

  // Sync with the top "Compare screen" switcher when the user clicks it
  if (syncedScreen !== lastSynced) {
    setLastSynced(syncedScreen);
    if (syncedScreen === "today") {
      setLocalTab("today");
      setLocalSheet(false);
    } else if (syncedScreen === "stats") {
      setLocalTab("stats");
      setLocalSheet(false);
    } else if (syncedScreen === "session") {
      setLocalTab("today");
      setLocalSheet(true);
    }
  }

  const mode = MODES[modeIdx];
  const completedCount = checked.length;
  const ringPct = Math.min(100, Math.round((mode.pct + completedCount * 8) / 1.15));
  const ringCircumference = 2 * Math.PI * 23;
  const ringOffset = ringCircumference * (1 - ringPct / 100);
  const selectedDay = WEEK_DATA[activeDay];

  const toggleHabit = (id: number) => {
    setChecked((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  };

  return (
    <div className="phone-hw" style={phoneVars(profile)}>
      <div className={`u-screen theme-${pack} ${dark ? "is-dark" : "is-light"}`}>
        {/* Authentic OS status bar */}
        <div className="u-status">
          <span className="u-time">9:41</span>
          <span className="u-island" aria-hidden="true" />
          <span className="u-sys-icons" aria-hidden="true">
            <span className="u-sys-ic">{PI.signal}</span>
            <span className="u-sys-ic">{PI.wifi}</span>
            <span className="u-sys-bat">{PI.battery}</span>
          </span>
        </div>

        {/* Main scrollable body */}
        <div className="u-body">
          {localTab === "today" ? (
            <>
              {/* Header */}
              <div className="u-header">
                <div>
                  <div className="u-eyebrow">Tuesday, Dec 9</div>
                  <h4 className="u-title">Today</h4>
                </div>
                <span className="u-streak">
                  <span className="u-ic-sm">{PI.flame}</span>
                  <span>{12 + (completedCount === 3 ? 1 : 0)}d</span>
                </span>
              </div>

              {/* Identical 3 mode filter pills */}
              <div className="u-modes" role="tablist" aria-label="Activity mode">
                {MODES.map((m, i) => (
                  <button
                    key={m.id}
                    type="button"
                    className={`u-mode-pill ${modeIdx === i ? "on" : ""}`}
                    onClick={(e) => {
                      e.stopPropagation();
                      setModeIdx(i);
                    }}
                  >
                    {m.label}
                  </button>
                ))}
              </div>

              {/* Hero Focus Card */}
              <div
                className="u-hero-card"
                onClick={(e) => {
                  e.stopPropagation();
                  setLocalSheet(true);
                  setRunning(true);
                }}
              >
                <div className="u-hero-top">
                  <div className="u-hero-copy">
                    <span className="u-hero-kicker">UP NEXT</span>
                    <div className="u-hero-title">{mode.title}</div>
                    <div className="u-hero-meta">{mode.meta}</div>
                  </div>

                  {/* Crisp SVG circular progress ring */}
                  <div className="u-ring-wrap">
                    <svg viewBox="0 0 56 56" className="u-ring-svg">
                      <circle cx="28" cy="28" r="23" className="u-ring-track" />
                      <circle
                        cx="28"
                        cy="28"
                        r="23"
                        className="u-ring-fill"
                        strokeDasharray={ringCircumference}
                        strokeDashoffset={ringOffset}
                      />
                    </svg>
                    <span className="u-ring-val">{ringPct}%</span>
                  </div>
                </div>

                <div className="u-hero-foot">
                  <span className="u-hero-done">{completedCount} of 3 rituals done</span>
                  <button
                    type="button"
                    className="u-cta"
                    onClick={(e) => {
                      e.stopPropagation();
                      setLocalSheet(true);
                      setRunning(true);
                    }}
                  >
                    <span className="u-ic-xs">{PI.play}</span>
                    {mode.cta}
                  </button>
                </div>
              </div>

              {/* Daily Habits List */}
              <div className="u-section-head">
                <span>Daily rituals</span>
                <span className="u-count">{completedCount}/3</span>
              </div>

              <div className="u-habits">
                {HABITS.map((h) => {
                  const done = checked.includes(h.id);
                  return (
                    <button
                      key={h.id}
                      type="button"
                      className={`u-habit ${done ? "done" : ""}`}
                      onClick={(e) => {
                        e.stopPropagation();
                        toggleHabit(h.id);
                      }}
                    >
                      <span className="u-habit-ic">{h.icon}</span>
                      <span className="u-habit-txt">
                        <b>{h.title}</b>
                        <small>{h.sub}</small>
                      </span>
                      <span className="u-check">{done && PI.check}</span>
                    </button>
                  );
                })}
              </div>
            </>
          ) : (
            /* WEEKLY STATS VIEW (same data across all 3 aesthetics) */
            <>
              <div className="u-header">
                <div>
                  <div className="u-eyebrow">This week</div>
                  <h4 className="u-title">Insights</h4>
                </div>
                <span className="u-delta">+18%</span>
              </div>

              <div className="u-stat-hero">
                <div className="u-stat-top">
                  <div>
                    <span className="u-hero-kicker">TOTAL FOCUS</span>
                    <div className="u-big-num">15.0 hrs</div>
                  </div>
                  <div className="u-day-readout">
                    <b>{selectedDay.hrs.toFixed(1)}h</b>
                    <span>Selected day</span>
                  </div>
                </div>

                <div className="u-bars">
                  {WEEK_DATA.map((d, i) => (
                    <button
                      key={i}
                      type="button"
                      className={`u-bar-col ${activeDay === i ? "on" : ""}`}
                      onClick={(e) => {
                        e.stopPropagation();
                        setActiveDay(i);
                      }}
                    >
                      <span className="u-bar-track">
                        <span className="u-bar-fill" style={{ height: `${d.pct}%` }} />
                      </span>
                      <span className="u-bar-day">{d.day}</span>
                    </button>
                  ))}
                </div>
              </div>

              <div className="u-mini-grid">
                <div className="u-mini-card">
                  <span className="u-mini-label">Best streak</span>
                  <b className="u-mini-val">19 days</b>
                </div>
                <div className="u-mini-card">
                  <span className="u-mini-label">Focus score</span>
                  <b className="u-mini-val">92 / 100</b>
                </div>
              </div>

              <button
                type="button"
                className="u-full-cta"
                onClick={(e) => {
                  e.stopPropagation();
                  setLocalTab("today");
                  setLocalSheet(true);
                }}
              >
                <span className="u-ic-xs">{PI.play}</span>
                Start {mode.title.toLowerCase()} session
              </button>
            </>
          )}
        </div>

        {/* Real 3-tab bottom navigation bar */}
        <div className="u-nav-wrap">
          <nav className="u-tabbar" aria-label="App navigation">
            <button
              type="button"
              className={`u-tab ${localTab === "today" && !localSheet ? "on" : ""}`}
              onClick={(e) => {
                e.stopPropagation();
                setLocalTab("today");
                setLocalSheet(false);
              }}
            >
              <span className="u-tab-ic">{PI.home}</span>
              <span>Today</span>
            </button>
            <button
              type="button"
              className={`u-tab ${localTab === "stats" && !localSheet ? "on" : ""}`}
              onClick={(e) => {
                e.stopPropagation();
                setLocalTab("stats");
                setLocalSheet(false);
              }}
            >
              <span className="u-tab-ic">{PI.chart}</span>
              <span>Insights</span>
            </button>
            <button
              type="button"
              className={`u-tab ${localSheet ? "on" : ""}`}
              onClick={(e) => {
                e.stopPropagation();
                setLocalSheet((v) => !v);
              }}
            >
              <span className="u-tab-ic">{PI.timer}</span>
              <span>Session</span>
            </button>
          </nav>
          <div className="u-home-bar" aria-hidden="true" />
        </div>

        {/* Interactive Focus Session Bottom Sheet */}
        {localSheet && (
          <div
            className="u-backdrop"
            onClick={(e) => {
              e.stopPropagation();
              setLocalSheet(false);
            }}
          />
        )}
        <div className={`u-sheet ${localSheet ? "open" : ""}`} onClick={(e) => e.stopPropagation()}>
          <div className="u-sheet-handle" onClick={() => setLocalSheet(false)} />
          <div className="u-sheet-head">
            <div>
              <span className="u-sheet-kicker">{running ? "IN PROGRESS" : "PAUSED"}</span>
              <h5>{mode.title}</h5>
            </div>
            <button type="button" className="u-sheet-close" onClick={() => setLocalSheet(false)}>
              ×
            </button>
          </div>
          <div className="u-timer-display">{mode.time}</div>
          <p className="u-sheet-sub">{mode.meta}</p>
          <div className="u-sheet-actions">
            <button type="button" className="u-sheet-sec" onClick={() => setRunning((r) => !r)}>
              <span className="u-ic-xs">{running ? PI.pause : PI.play}</span>
              {running ? "Pause" : "Resume"}
            </button>
            <button
              type="button"
              className="u-sheet-pri"
              onClick={() => {
                if (!checked.includes(1)) setChecked((c) => [...c, 1]);
                setLocalSheet(false);
              }}
            >
              Complete
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

/* ============================================================================
   MAIN 3-STEP INTERACTIVE INTRO STUDIO
   ============================================================================ */
export function IntroStudio({ profile, onChangeProfile, onComplete, existingAppsCount }: IntroProps) {
  const [step, setStep] = useState<1 | 2 | 3>(1);
  const [compareScreen, setCompareScreen] = useState<ScreenView>("today");
  const [showSpec, setShowSpec] = useState(false);
  const [pulseKey, setPulseKey] = useState(0);

  const chosenPack = getStylePack(profile.pack);

  const update = (patch: Partial<StyleProfile>) => {
    onChangeProfile({ ...profile, ...patch });
    setPulseKey((k) => k + 1);
  };

  const capabilities: {
    dest: IntroDest;
    tag: string;
    title: string;
    desc: string;
    cta: string;
    icon: ReactNode;
  }[] = [
    {
      dest: "inspire",
      tag: "Play Store · Free & ad-free",
      title: "Build your own version of popular apps",
      desc: "Browse top Play Store apps, keep what people love from reviews, and get your own private version with no ads or paywalls.",
      cta: "Browse inspiration",
      icon: (
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
          <path d="M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2Z" />
        </svg>
      ),
    },
    {
      dest: "games",
      tag: "3D & 2D · Play-tested",
      title: "Make playable phone games",
      desc: "Pick a game genre or hit title and sayn builds your own original game with custom visuals, sound, haptics, and zero energy timers.",
      cta: "Explore games",
      icon: (
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
          <path d="M6 11h4M8 9v4M15 12h.01M18 10h.01" />
          <path d="M17.32 5H6.68a4 4 0 0 0-3.978 3.59c-.006.052-.01.101-.017.152C2.604 9.416 2 14.456 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.414-1.414A2 2 0 0 1 9.828 16h4.344a2 2 0 0 1 1.414.586L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.545-.604-6.584-.685-7.258-.007-.05-.011-.1-.017-.151A4 4 0 0 0 17.32 5Z" />
        </svg>
      ),
    },
    {
      dest: "new",
      tag: "Plain words · Reference shots",
      title: "Turn any idea into a real app",
      desc: "Describe something you wish your phone could do — or drop in screenshots you like — and revise any screen in plain language later.",
      cta: "Start an idea",
      icon: (
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
          <path d="M12 3v18M3 12h18" />
        </svg>
      ),
    },
    {
      dest: "devices",
      tag: "Android & iPhone · Offline",
      title: "Installs right onto your home screen",
      desc: "No laptop needed once installed. Connect your phone whenever you’re ready — every app runs natively, offline, and stays yours.",
      cta: "See device setup",
      icon: (
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
          <rect x="6" y="2" width="12" height="20" rx="3" />
          <path d="M12 18h.01" />
        </svg>
      ),
    },
  ];

  return (
    <div className="intro-root">
      <div className="intro-ambient" aria-hidden="true" />

      {/* Minimal top studio bar */}
      <header className="intro-nav">
        <div className="intro-brand">
          <span className="intro-mark">s</span>
          <span>sayn</span>
          <span className="intro-beta">studio</span>
        </div>

        <nav className="intro-steps" aria-label="Intro steps">
          {(
            [
              [1, "Style"],
              [2, "Feel"],
              [3, "Explore"],
            ] as const
          ).map(([n, label]) => (
            <button
              key={n}
              type="button"
              className={`intro-step-pill ${step === n ? "on" : ""} ${step > n ? "done" : ""}`}
              onClick={() => setStep(n)}
            >
              <span className="intro-step-num">{step > n ? "✓" : n}</span>
              {label}
            </button>
          ))}
        </nav>

        <button type="button" className="intro-skip" onClick={() => onComplete("apps")}>
          {existingAppsCount > 0 ? "Back to studio" : "Skip intro"} →
        </button>
      </header>

      {/* STEP 1: Same app, 3 flagship aesthetics */}
      {step === 1 && (
        <section className="intro-stage stage-in" key="step-1">
          <div className="intro-hero">
            <p className="intro-eyebrow">Step 1 of 3 · Same app, three aesthetics</p>
            <h1>
              Pick the look you <em>don’t want to leave.</em>
            </h1>
            <p className="intro-sub">
              All three phones run the exact same app — only the visual language changes. Tap inside any phone or switch screens below to compare apples to apples.
            </p>

            {/* Synced screen switcher so users compare Home, Stats, and Bottom Sheet across all 3 styles */}
            <div className="compare-bar" role="group" aria-label="Compare screens across all styles">
              {(
                [
                  ["today", "Home screen"],
                  ["stats", "Weekly stats"],
                  ["session", "Focus sheet"],
                ] as [ScreenView, string][]
              ).map(([s, label]) => (
                <button
                  key={s}
                  type="button"
                  className={compareScreen === s ? "on" : ""}
                  onClick={() => setCompareScreen(s)}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          <div className="phone-stage-grid">
            {STYLE_PACKS.map((pack) => {
              const selected = profile.pack === pack.id;
              return (
                <div
                  key={pack.id}
                  className={`phone-column ${selected ? "selected" : ""}`}
                  onClick={() => update({ pack: pack.id })}
                >
                  <div className="phone-ring-halo">
                    <UnifiedPhone
                      pack={pack.id}
                      dark={resolveDark(pack.id, "auto")}
                      profile={profile}
                      syncedScreen={compareScreen}
                    />
                  </div>

                  <button
                    type="button"
                    className={`style-select-card ${selected ? "selected" : ""}`}
                    onClick={() => update({ pack: pack.id })}
                  >
                    <div className="style-select-top">
                      <span className="swatch" style={{ background: pack.accent }} />
                      <div className="style-select-meta">
                        <b>{pack.name}</b>
                        <span>{pack.tagline}</span>
                      </div>
                      <span className={`showcase-check ${selected ? "on" : ""}`}>{selected ? "✓" : ""}</span>
                    </div>
                    <div className="style-select-ref">Inspired by {pack.inspiredBy}</div>
                  </button>
                </div>
              );
            })}
          </div>

          <footer className="intro-footer">
            <span className="intro-choice-note">
              Selected: <b>{chosenPack.name}</b> — sets your default app aesthetic (always changeable per app).
            </span>
            <button type="button" className="intro-primary" onClick={() => setStep(2)}>
              Tune motion &amp; feel <span>→</span>
            </button>
          </footer>
        </section>
      )}

      {/* STEP 2: Tune motion, appearance, and geometry */}
      {step === 2 && (
        <section className="intro-stage stage-in" key="step-2">
          <div className="feel-layout">
            <div className="feel-controls">
              <p className="intro-eyebrow">Step 2 of 3 · Fine-tune the feel</p>
              <h1>
                Make <em>{chosenPack.name}</em> yours.
              </h1>
              <p className="intro-sub">
                Adjust motion physics, light/dark polarity, and surface roundness. Tap habits, tabs, and the Start button inside the phone to feel every change live.
              </p>

              <div className="tune-group">
                <label className="tune-label">Motion &amp; animation</label>
                <div className="tune-cards">
                  {(["calm", "snappy", "bouncy"] as MotionFeel[]).map((m) => (
                    <button
                      key={m}
                      type="button"
                      className={`tune-card ${profile.motion === m ? "on" : ""}`}
                      onClick={() => update({ motion: m })}
                    >
                      <b>{MOTION_CSS[m].label}</b>
                      <span>{MOTION_CSS[m].note}</span>
                    </button>
                  ))}
                </div>
              </div>

              <div className="tune-group">
                <label className="tune-label">Appearance</label>
                <div className="tune-pills">
                  {(
                    [
                      ["auto", `Auto (${chosenPack.defaultMode})`],
                      ["light", "Always light"],
                      ["dark", "Always dark"],
                    ] as [ThemeMode, string][]
                  ).map(([mode, label]) => (
                    <button
                      key={mode}
                      type="button"
                      className={`tune-pill ${profile.mode === mode ? "on" : ""}`}
                      onClick={() => update({ mode })}
                    >
                      {label}
                    </button>
                  ))}
                </div>
              </div>

              <div className="tune-group">
                <label className="tune-label">Surfaces &amp; corners</label>
                <div className="tune-pills">
                  {(
                    [
                      ["plush", "Plush & rounded"],
                      ["crisp", "Crisp & structured"],
                    ] as [CornerFeel, string][]
                  ).map(([corners, label]) => (
                    <button
                      key={corners}
                      type="button"
                      className={`tune-pill ${profile.corners === corners ? "on" : ""}`}
                      onClick={() => update({ corners })}
                    >
                      {label}
                    </button>
                  ))}
                </div>
              </div>

              <div className="spec-box">
                <button type="button" className="spec-toggle" onClick={() => setShowSpec((v) => !v)}>
                  <span>✦ Memory written into <code>AGENTS.md</code> for Claude &amp; Codex</span>
                  <span>{showSpec ? "Hide" : "Preview"}</span>
                </button>
                {showSpec && <pre className="spec-pre">{buildDesignSpec(profile)}</pre>}
              </div>

              <div className="feel-actions">
                <button type="button" className="intro-ghost" onClick={() => setStep(1)}>
                  ← Back to styles
                </button>
                <button type="button" className="intro-primary" onClick={() => setStep(3)}>
                  Looks great, continue <span>→</span>
                </button>
              </div>
            </div>

            <div className="feel-preview">
              <div className="feel-live-badge" key={pulseKey}>
                <span className="live-dot" />
                Live · {chosenPack.name} · {MOTION_CSS[profile.motion].label}
              </div>
              <UnifiedPhone
                pack={profile.pack}
                dark={resolveDark(profile.pack, profile.mode)}
                profile={profile}
              />
              <p className="feel-tip">Tap rituals, switch to Insights, or launch the Focus sheet.</p>
            </div>
          </div>
        </section>
      )}

      {/* STEP 3: What Sayn can do — invite exploration */}
      {step === 3 && (
        <section className="intro-stage intro-explore stage-in" key="step-3">
          <div className="explore-wrap">
            <div className="explore-hero">
              <p className="intro-eyebrow">Step 3 of 3 · Your studio is set</p>
              <h1>
                Everything you can make <em>with sayn.</em>
              </h1>
              <p className="intro-sub">
                Your design style is saved as your default. Jump straight into any corner of the studio below — or open your workspace to look around first.
              </p>

              <button type="button" className="saved-style-pill" onClick={() => setStep(1)}>
                <span className="swatch" style={{ background: chosenPack.accent }} />
                <span>
                  Default style: <b>{chosenPack.name}</b> · {MOTION_CSS[profile.motion].label} · {profile.corners}
                </span>
                <span className="style-chip-edit">Edit</span>
              </button>
            </div>

            <div className="cap-grid">
              {capabilities.map((c) => (
                <button
                  key={c.dest}
                  type="button"
                  className="cap-card"
                  onClick={() => onComplete(c.dest)}
                >
                  <div className="cap-top">
                    <span className="cap-ic">{c.icon}</span>
                    <span className="cap-tag">{c.tag}</span>
                  </div>
                  <h3>{c.title}</h3>
                  <p>{c.desc}</p>
                  <span className="cap-cta">
                    {c.cta} <span>→</span>
                  </span>
                </button>
              ))}
            </div>

            <footer className="intro-footer">
              <button type="button" className="intro-ghost" onClick={() => setStep(2)}>
                ← Back to feel
              </button>
              <button type="button" className="intro-primary" onClick={() => onComplete("apps")}>
                Enter Sayn Studio <span>→</span>
              </button>
            </footer>
          </div>
        </section>
      )}
    </div>
  );
}
