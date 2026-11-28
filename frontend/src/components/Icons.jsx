// Small hand-drawn mode icons (inline SVG, no icon library, no emoji).
export function ModeIcon({ mode, size = 22 }) {
  const common = {
    width: size,
    height: size,
    viewBox: "0 0 24 24",
    "aria-hidden": true,
  };
  if (mode === "flight") {
    return (
      <svg {...common} fill="currentColor">
        <path d="M21 15.5v-1.8l-7.6-4.6V4a1.4 1.4 0 0 0-2.8 0v5.1L3 13.7v1.8l7.6-2.3v4.9l-2.1 1.5V21l3.5-1 3.5 1v-1.4l-2.1-1.5v-4.9z" />
      </svg>
    );
  }
  if (mode === "train") {
    return (
      <svg
        {...common}
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <rect x="5" y="3" width="14" height="14" rx="3" />
        <path d="M5 10h14" />
        <circle cx="9" cy="13.5" r="0.9" fill="currentColor" />
        <circle cx="15" cy="13.5" r="0.9" fill="currentColor" />
        <path d="M8.5 21l2-4M15.5 21l-2-4" />
      </svg>
    );
  }
  return (
    <svg
      {...common}
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <rect x="4" y="3" width="16" height="15" rx="2.5" />
      <path d="M4 11h16M4 7h16" />
      <circle cx="8" cy="14.5" r="0.9" fill="currentColor" />
      <circle cx="16" cy="14.5" r="0.9" fill="currentColor" />
      <path d="M7 18v2.5M17 18v2.5" />
    </svg>
  );
}

export function ArrowIcon({ size = 18 }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      <path d="M5 12h14M13 6l6 6-6 6" />
    </svg>
  );
}
