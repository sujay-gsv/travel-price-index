import { useEffect, useMemo, useState } from "react";
import { inr } from "../api.js";
import { useApi } from "../useApi.js";
import { ModeIcon } from "./Icons.jsx";
import { ErrorBox, Loading } from "./Status.jsx";

// DEMO ONLY. Seat availability is simulated and no payment gateway is connected:
// "Pay" just shows a confirmation. No card details or personal data are asked for.

const ROWS = 10;
const COLS = ["A", "B", "C", "D"]; // 2 + aisle + 2
const MAX_SEATS = 4;

// Same route always shows the same booked seats (simple string hash, not random each time).
// FNV-1a with a final mix step, so neighbouring seats get unrelated results.
function isBooked(routeKey, seat) {
  let h = 2166136261;
  for (const ch of `${routeKey}-${seat}`) {
    h ^= ch.charCodeAt(0);
    h = Math.imul(h, 16777619);
  }
  h ^= h >>> 13;
  h = Math.imul(h, 0x5bd1e995);
  h ^= h >>> 15;
  return (h >>> 0) % 100 < 40;
}

function travelDate(leadDays) {
  const d = new Date();
  d.setDate(d.getDate() + leadDays);
  return d.toLocaleDateString("en-IN", {
    weekday: "short",
    day: "numeric",
    month: "short",
  });
}

function SeatMap({ routeKey, selected, onToggle }) {
  return (
    <div className="bus" aria-label="Bus seat layout">
      <div className="bus-front">
        <span className="muted small">Front</span>
        <span className="steering" aria-hidden="true" />
      </div>
      {Array.from({ length: ROWS }, (_, r) => (
        <div className="bus-row" key={r}>
          {COLS.map((c, i) => {
            const id = `${r + 1}${c}`;
            const booked = isBooked(routeKey, id);
            const isSel = selected.includes(id);
            return (
              <span key={id} className="seat-wrap">
                {i === 2 && <span className="aisle" aria-hidden="true" />}
                <button
                  type="button"
                  className={`seat ${booked ? "booked" : ""} ${isSel ? "selected" : ""}`}
                  disabled={booked}
                  onClick={() => onToggle(id)}
                  aria-label={`Seat ${id}, ${booked ? "booked" : isSel ? "selected" : "available"}`}
                  aria-pressed={isSel}
                >
                  {id}
                </button>
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
}

function RoutePicker({ value, onChange }) {
  const { data, error, loading } = useApi("/api/fares", {
    mode: "bus",
    limit: 50,
  });
  const items = data?.items ?? [];
  const first = data?.items?.[0];
  // Pre-select the first bus route once the list arrives.
  useEffect(() => {
    if (!value && first) onChange(first);
  }, [value, first, onChange]);
  if (loading) return <Loading />;
  if (error) return <ErrorBox message={error} />;
  return (
    <label className="field">
      <span className="field-label">Bus route</span>
      <select
        value={value ? `${value.origin}-${value.dest}` : ""}
        onChange={(e) =>
          onChange(
            items.find((f) => `${f.origin}-${f.dest}` === e.target.value),
          )
        }
      >
        {items.map((f) => (
          <option key={f.id} value={`${f.origin}-${f.dest}`}>
            {f.origin_name} → {f.dest_name} · {inr(f.median_7_inr)}
          </option>
        ))}
      </select>
    </label>
  );
}

/**
 * route: { origin, dest, originName, destName, fare, leadDays } or null to let the user pick a bus route.
 */
export default function BookingModal({ route: givenRoute, onClose }) {
  const [picked, setPicked] = useState(null);
  const [step, setStep] = useState("seats");
  const [seats, setSeats] = useState([]);
  const [ref] = useState(
    () => `DEMO-${Math.random().toString(36).slice(2, 8).toUpperCase()}`,
  );

  const route =
    givenRoute ??
    (picked && {
      origin: picked.origin,
      dest: picked.dest,
      originName: picked.origin_name,
      destName: picked.dest_name,
      fare: picked.median_7_inr,
      leadDays: 7,
    });
  const routeKey = route ? `${route.origin}-${route.dest}` : "";
  const total = route ? Math.round(route.fare) * seats.length : 0;
  const date = useMemo(
    () => travelDate(route?.leadDays ?? 7),
    [route?.leadDays],
  );

  useEffect(() => {
    const onKey = (e) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => {
      window.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
  }, [onClose]);

  function toggle(id) {
    setSeats((s) =>
      s.includes(id)
        ? s.filter((x) => x !== id)
        : s.length < MAX_SEATS
          ? [...s, id]
          : s,
    );
  }

  function changeRoute(f) {
    setPicked(f);
    setSeats([]);
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-label="Bus seat booking (demo)"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="modal-head">
          <span className="mode-icon mode-bus-icon">
            <ModeIcon mode="bus" />
          </span>
          <div>
            <h2>
              {route
                ? `${route.originName} → ${route.destName}`
                : "Book a bus seat"}
            </h2>
            <p className="muted small">
              {date} · demo booking · seat availability is simulated
            </p>
          </div>
          <button className="modal-close" onClick={onClose} aria-label="Close">
            ×
          </button>
        </div>

        <ol className="steps">
          <li className={step === "seats" ? "on" : "done"}>Choose seats</li>
          <li className={step === "pay" ? "on" : step === "done" ? "done" : ""}>
            Review & pay
          </li>
          <li className={step === "done" ? "on" : ""}>Confirmed</li>
        </ol>

        {step === "seats" && (
          <>
            {!givenRoute && (
              <RoutePicker value={picked} onChange={changeRoute} />
            )}
            {route && (
              <div className="seat-step">
                <SeatMap
                  routeKey={routeKey}
                  selected={seats}
                  onToggle={toggle}
                />
                <div className="seat-side">
                  <ul className="legend">
                    <li>
                      <span className="seat demo" /> Available
                    </li>
                    <li>
                      <span className="seat demo booked" /> Booked
                    </li>
                    <li>
                      <span className="seat demo selected" /> Your seat
                    </li>
                  </ul>
                  <p className="muted small">
                    Up to {MAX_SEATS} seats. Fare per seat: {inr(route.fare)}{" "}
                    (typical fare for this route).
                  </p>
                  <div className="summary">
                    <span>
                      {seats.length
                        ? `Seats ${seats.join(", ")}`
                        : "No seat selected"}
                    </span>
                    <strong>{inr(total)}</strong>
                  </div>
                  <button
                    className="btn-primary"
                    disabled={!seats.length}
                    onClick={() => setStep("pay")}
                  >
                    Continue
                  </button>
                </div>
              </div>
            )}
          </>
        )}

        {step === "pay" && (
          <div className="pay-step">
            <dl className="review">
              <dt>Route</dt>
              <dd>
                {route.originName} → {route.destName}
              </dd>
              <dt>Travel date</dt>
              <dd>{date}</dd>
              <dt>Seats</dt>
              <dd>{seats.join(", ")}</dd>
              <dt>Fare</dt>
              <dd>
                {inr(route.fare)} × {seats.length}
              </dd>
              <dt>Total</dt>
              <dd className="total">{inr(total)}</dd>
            </dl>
            <p className="demo-note">
              No payment gateway is connected. Clicking Pay only shows a
              confirmation: no money is taken and no card details are asked for.
            </p>
            <div className="pay-actions">
              <button className="btn-ghost" onClick={() => setStep("seats")}>
                Back
              </button>
              <button className="btn-primary" onClick={() => setStep("done")}>
                Pay {inr(total)} (demo)
              </button>
            </div>
          </div>
        )}

        {step === "done" && (
          <div className="done-step">
            <div className="tick" aria-hidden="true">
              ✓
            </div>
            <h3>Booking confirmed (demo)</h3>
            <p>
              {route.originName} → {route.destName} · {date} · Seats{" "}
              {seats.join(", ")}
            </p>
            <p className="muted">
              Reference <strong>{ref}</strong> · {inr(total)} · nothing was
              charged
            </p>
            <button className="btn-primary" onClick={onClose}>
              Done
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
