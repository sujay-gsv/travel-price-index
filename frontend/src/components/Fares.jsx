import { useState } from "react";
import { MODE_LABEL, inr, when } from "../api.js";
import { useApi } from "../useApi.js";
import { ErrorBox, LiveBadge, Loading, SampleBadge } from "./Status.jsx";
import BookingModal from "./BookingModal.jsx";

const MODES = [
  { key: "", label: "All modes" },
  { key: "flight", label: "Flight" },
  { key: "train", label: "Train" },
  { key: "bus", label: "Bus" },
];

function EarlyCell({ pct }) {
  if (pct == null) return <td className="r muted">—</td>;
  if (Math.abs(pct) < 0.5) return <td className="r muted">same</td>;
  const cheaper = pct < 0;
  return (
    <td className={`r ${cheaper ? "down" : "up"}`}>
      {cheaper ? "save" : "pay"} {Math.abs(pct).toFixed(1)}%
    </td>
  );
}

export default function Fares() {
  const [mode, setMode] = useState("");
  const [sort, setSort] = useState("cheapest");
  const { data, error, loading } = useApi("/api/fares", {
    mode,
    sort,
    limit: 24,
  });
  const items = data?.items ?? [];
  const [booking, setBooking] = useState(null);

  function openBus(f) {
    setBooking({
      origin: f.origin,
      dest: f.dest,
      originName: f.origin_name,
      destName: f.dest_name,
      fare: f.median_7_inr,
      leadDays: 7,
    });
  }

  return (
    <section className="panel">
      <div className="panel-head">
        <h2>
          {sort === "cheapest"
            ? "Cheapest routes right now"
            : "Most expensive routes right now"}
        </h2>
        <div className="chips">
          {MODES.map((m) => (
            <button
              key={m.key}
              className={mode === m.key ? "on" : ""}
              onClick={() => setMode(m.key)}
            >
              {m.label}
            </button>
          ))}
        </div>
      </div>
      <div className="toolbar">
        <span className="muted small">Sort by typical fare</span>
        <div className="chips">
          <button
            className={sort === "cheapest" ? "on" : ""}
            onClick={() => setSort("cheapest")}
          >
            Cheapest first
          </button>
          <button
            className={sort === "dearest" ? "on" : ""}
            onClick={() => setSort("dearest")}
          >
            Most expensive first
          </button>
        </div>
      </div>
      {loading && <Loading />}
      {error && <ErrorBox message={error} />}
      {data && items.length === 0 && (
        <p className="muted">No fares collected yet.</p>
      )}
      {items.length > 0 && (
        <>
          <table>
            <thead>
              <tr>
                <th>Route</th>
                <th>Mode</th>
                <th className="r">Typical fare, 7 days ahead</th>
                <th className="r">Lowest, 7 days ahead</th>
                <th className="r">Typical fare, 30 days ahead</th>
                <th className="r">Booking 30 days early</th>
                <th>
                  <span className="sr-only">Book</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {items.map((f) => (
                <tr
                  key={f.id}
                  className={f.mode === "bus" ? "clickable" : ""}
                  onClick={f.mode === "bus" ? () => openBus(f) : undefined}
                >
                  <td>
                    {f.origin_name} → {f.dest_name}
                  </td>
                  <td className="nowrap">
                    {MODE_LABEL[f.mode]}{" "}
                    {f.is_sample ? <SampleBadge /> : <LiveBadge />}
                  </td>
                  <td className="r mono">{inr(f.median_7_inr)}</td>
                  <td className="r mono">{inr(f.min_7_inr)}</td>
                  <td className="r mono">{inr(f.median_30_inr)}</td>
                  <EarlyCell pct={f.early_vs_late_pct} />
                  <td className="r">
                    {f.mode === "bus" && (
                      <button
                        className="btn-seat small-btn"
                        onClick={(e) => {
                          e.stopPropagation();
                          openBus(f);
                        }}
                      >
                        Select seats
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="muted small">
            "Save" means the typical fare for travel 30 days from now is lower
            than for travel 7 days from now, based on the latest collection (
            {when(items[0].observed_at)}).
          </p>
        </>
      )}
      {booking && (
        <BookingModal route={booking} onClose={() => setBooking(null)} />
      )}
    </section>
  );
}
