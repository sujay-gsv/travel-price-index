export function Loading() {
  return <p className="muted">Loading…</p>;
}

export function ErrorBox({ message }) {
  return <p className="error">{message}</p>;
}

export function SampleBadge() {
  return (
    <span
      className="badge"
      title="Simulated data: no permitted live source yet for this mode"
    >
      SAMPLE
    </span>
  );
}

export function LiveBadge() {
  return <span className="badge live">LIVE</span>;
}
