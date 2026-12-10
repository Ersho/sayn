/**
 * Shared style presets for Sayn's interactive intro and generated apps' DESIGN.md preview.
 * Each pack maps 1:1 between the live phone demos in IntroStudio and concrete mobile UI tokens.
 */

export type StylePackId = "tactile" | "obsidian" | "editorial";
export type MotionFeel = "calm" | "snappy" | "bouncy";
export type ThemeMode = "auto" | "light" | "dark";
export type CornerFeel = "crisp" | "plush";

export type StyleProfile = {
  pack: StylePackId;
  motion: MotionFeel;
  mode: ThemeMode;
  corners: CornerFeel;
};

export const DEFAULT_STYLE: StyleProfile = {
  pack: "tactile",
  motion: "snappy",
  mode: "auto",
  corners: "plush",
};

export const STYLE_STORAGE_KEY = "sayn_style_profile_v1";
export const NOTES_STORAGE_KEY = "sayn_memory_notes_v1";
export const INTRO_DONE_KEY = "sayn_intro_done_v1";

export const MEMORY_SUGGESTIONS = [
  "Use metric units (km, kg, °C)",
  "Keep screens calm and uncluttered",
  "Use larger text and easy-to-tap buttons",
  "Keep bottom navigation to 3 tabs max",
  "Prefer bottom sheets over long forms",
  "Default to 24-hour time format",
];

export function loadMemoryNotes(): string[] {
  try {
    const raw = localStorage.getItem(NOTES_STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed.map((x) => String(x).trim()).filter(Boolean) : [];
  } catch {
    return [];
  }
}

export function saveMemoryNotes(notes: string[]): void {
  try {
    localStorage.setItem(NOTES_STORAGE_KEY, JSON.stringify(notes));
  } catch {
    // ignore
  }
}

export type StylePackMeta = {
  id: StylePackId;
  name: string;
  tagline: string;
  inspiredBy: string;
  defaultMode: "light" | "dark";
  accent: string;
  accentSoft: string;
  surface: string;
  ink: string;
  samplePrompt: string;
  sampleName: string;
  tokens: {
    lightBg: string;
    lightCard: string;
    darkBg: string;
    darkCard: string;
    typography: string;
    navigation: string;
    signature: string;
  };
};

export const STYLE_PACKS: StylePackMeta[] = [
  {
    id: "tactile",
    name: "Soft Tactile",
    tagline: "Bright, inviting, physical depth",
    inspiredBy: "Airbnb · Copilot",
    defaultMode: "light",
    accent: "#FF385C",
    accentSoft: "#FFF0F3",
    surface: "#FFFFFF",
    ink: "#1A1A1A",
    sampleName: "Weekend Spots",
    samplePrompt:
      "A personal weekend getaway planner where I save favorite cabins, beaches, and cafes with photos, ratings, tags, and a packing checklist.",
    tokens: {
      lightBg: "#FFFFFF",
      lightCard: "#FFFFFF (elevated soft shadow, 0px border)",
      darkBg: "#121214",
      darkCard: "#1D1E22 (subtle top highlight)",
      typography: "Clean geometric sans (Plus Jakarta Sans / SF Pro), bold tight titles, tabular prices",
      navigation: "Floating pill search bar at top + crisp 4-icon bottom tab bar",
      signature: "Unbordered photo/hero cards, soft real-world shadows, spring heart/save micro-interactions",
    },
  },
  {
    id: "obsidian",
    name: "Sleek Obsidian",
    tagline: "Dark, fast, high-contrast edge",
    inspiredBy: "MILES · Opal · Flighty",
    defaultMode: "dark",
    accent: "#D4FF3E",
    accentSoft: "rgba(212, 255, 62, 0.14)",
    surface: "#0D0E12",
    ink: "#F7F8FA",
    sampleName: "City Move",
    samplePrompt:
      "A sleek dark commute & bike trip tracker with live route timer, distance stats, favorite stops, and a one-tap quick-start bottom sheet.",
    tokens: {
      lightBg: "#F4F5F7",
      lightCard: "#FFFFFF (1px crisp hairline)",
      darkBg: "#0C0D10",
      darkCard: "#17191F (1px specular border rgba(255,255,255,0.08))",
      typography: "Sharp grotesque sans + monospace tabular metrics for live numbers",
      navigation: "Edge-to-edge canvas + draggable rounded bottom sheet & top filter pills",
      signature: "High-contrast primary CTA pill, glowing status indicators, zero decorative clutter",
    },
  },
  {
    id: "editorial",
    name: "Warm Editorial",
    tagline: "Calm, literary, handcrafted paper",
    inspiredBy: "Stoic · Craft · Day One",
    defaultMode: "light",
    accent: "#1F5E3F",
    accentSoft: "#E6EFE9",
    surface: "#F6F2EA",
    ink: "#1F1D1A",
    sampleName: "Quiet Journal",
    samplePrompt:
      "A calm daily reflection journal with one thoughtful prompt each evening, tactile mood check-ins, and a clean reading timeline.",
    tokens: {
      lightBg: "#F6F2EA",
      lightCard: "#FFFDF9 (warm hairline #E7E0D3)",
      darkBg: "#161513",
      darkCard: "#211F1B (warm border #322E28)",
      typography: "Editorial serif display headings paired with warm readable sans body",
      navigation: "Minimal header with generous margins + quiet floating compose pill",
      signature: "Generous negative space, hairline dividers, organic muted tints, soothing pacing",
    },
  },
];

export function getStylePack(id: StylePackId): StylePackMeta {
  return STYLE_PACKS.find((p) => p.id === id) ?? STYLE_PACKS[0];
}

export function loadStyleProfile(): StyleProfile {
  try {
    const raw = localStorage.getItem(STYLE_STORAGE_KEY);
    if (!raw) return DEFAULT_STYLE;
    const parsed = JSON.parse(raw);
    return {
      pack: STYLE_PACKS.some((p) => p.id === parsed.pack) ? parsed.pack : DEFAULT_STYLE.pack,
      motion: ["calm", "snappy", "bouncy"].includes(parsed.motion) ? parsed.motion : DEFAULT_STYLE.motion,
      mode: ["auto", "light", "dark"].includes(parsed.mode) ? parsed.mode : DEFAULT_STYLE.mode,
      corners: ["crisp", "plush"].includes(parsed.corners) ? parsed.corners : DEFAULT_STYLE.corners,
    };
  } catch {
    return DEFAULT_STYLE;
  }
}

export function saveStyleProfile(profile: StyleProfile): void {
  try {
    localStorage.setItem(STYLE_STORAGE_KEY, JSON.stringify(profile));
  } catch {
    // ignore storage quota errors
  }
}

export function isIntroDone(): boolean {
  try {
    return localStorage.getItem(INTRO_DONE_KEY) === "1";
  } catch {
    return false;
  }
}

export function markIntroDone(): void {
  try {
    localStorage.setItem(INTRO_DONE_KEY, "1");
  } catch {
    // ignore
  }
}

/** Fallback DESIGN/memory markdown when the local backend is offline. */
export function buildDesignSpec(profile: StyleProfile, notes: string[] = []): string {
  const pack = getStylePack(profile.pack);
  const resolvedMode =
    profile.mode === "auto" ? `${pack.defaultMode} default (supports system appearance)` : `${profile.mode} mode`;
  const motionSpec: Record<MotionFeel, string> = {
    calm: "Calm & subtle — gentle 260–340ms ease-out fades, damped Reanimated springs (damping: 26, stiffness: 180), zero bounce.",
    snappy: "Snappy & native — responsive 170–210ms transitions, crisp Reanimated springs (damping: 20, stiffness: 320), subtle 0.965 press scale.",
    bouncy: "Bouncy & tactile — expressive Reanimated springs (damping: 14, stiffness: 260), lively icon pops and 0.93 press scale.",
  };
  const radiusSpec =
    profile.corners === "plush"
      ? "Plush & rounded — hero cards 22–24px, rows 16px, sheets 28px, buttons/pills 999px."
      : "Crisp & structured — hero cards 12–14px, rows 10px, sheets 16px, buttons/chips 10px.";

  const base = `## User taste & memory

### Visual style: ${pack.name} (${pack.inspiredBy})
- Aesthetic: ${pack.tagline}
- Appearance: ${resolvedMode}
- Surfaces: Light ${pack.tokens.lightBg} / ${pack.tokens.lightCard} · Dark ${pack.tokens.darkBg} / ${pack.tokens.darkCard}
- Primary Accent: ${pack.accent}
- Typography: ${pack.tokens.typography}
- Navigation: ${pack.tokens.navigation}
- Signature Craft: ${pack.tokens.signature}
- Geometry: ${radiusSpec}
- Motion (Reanimated): ${motionSpec[profile.motion]}
- Mobile UI baseline: Use vector icons (never emojis as UI chrome), generous safe-area spacing, clear hierarchy, and tactile press states.`;

  if (!notes.length) return base;
  return `${base}\n\n### Personal preferences to remember\n${notes.map((n) => `- ${n}`).join("\n")}`;
}
