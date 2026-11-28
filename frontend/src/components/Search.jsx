import { useEffect, useRef, useState } from "react";
import { MODE_LABEL, inr, when } from "../api.js";
import { useApi } from "../useApi.js";
import { ArrowIcon, ModeIcon } from "./Icons.jsx";
import BookingModal from "./BookingModal.jsx";
import { ErrorBox, LiveBadge, Loading, SampleBadge } from "./Status.jsx";

const WHEN = [
  { days: 7, label: "Next week", hint: "about 7 days ahead" },
  { days: 30, label: "Next month", hint: "about 30 days ahead" },
];

function pct(a, b) {
  return b ? ((a - b) / b) * 100 : null;
}

function OtherWindow({ main, other, lead }) {
  if (!other) return null;
  const diff = pct(other.median_inr, main.median_inr);
  const label = lead === 7 ? "Next month" : "Next week";
  const cls = diff > 0.5 ? "up" : diff < -0.5 ? "down" : "";
  return (
    <div className="result-other">
      <span>{label}</span>
      <strong>{inr(other.median_inr)}</strong>
      <span className={`delta ${cls}`}>
        {Math.abs(diff) < 0.5
          ? "same"
          : `${diff > 0 ? "+" : "−"}${Math.abs(diff).toFixed(0)}%`}
      </span>
    </div>
  );
}

function Results({ q }) {
  const main = useApi("/api/compare", {
    origin: q.origin,
    dest: q.dest,
    lead_days: q.lead,
  });
  const other = useApi("/api/compare", {
    origin: q.origin,
    dest: q.dest,
    lead_days: q.lead === 7 ? 30 : 7,
  });
  const options = main.data?.options ?? [];
  const otherBy = Object.fromEntries(
    (other.data?.options ?? []).map((o) => [o.mode, o]),
  );
  const cheapest = options[0];
  const dearest = options[options.length - 1];
  const hint = WHEN.find((w) => w.days === q.lead).hint;
  const ref = useRef(null);
  const [booking, setBooking] = useState(null);

  // Bring the results into view once the fares have loaded.
  const loaded = Boolean(main.data);
  useEffect(() => {
    if (loaded) {
      ref.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [loaded]);

  return (
    <section className="results container" ref={ref}>
      <div className="results-head">
        <h2>
          {q.originName} <ArrowIcon /> {q.destName}
        </h2>
        <p className="muted">
          Typical fares for travel {hint}
          {cheapest && <> · prices collected {when(cheapest.observed_at)}</>}
        </p>
      </div>
      {main.loading && <Loading />}
      {main.error && <ErrorBox message={main.error} />}
      {main.data && options.length === 0 && (
        <p className="muted">No prices collected yet for this route.</p>
      )}
      <div className="result-grid">
        {options.map((o) => (
          <article
            key={o.mode}
            className={`result-card mode-${o.mode} ${o === cheapest ? "is-cheapest" : ""}`}
          >
            {o === cheapest && options.length > 1 && (
              <span className="cheapest-tag">Cheapest</span>
            )}
            <div className="result-top">
              <span className="mode-icon">
                <ModeIcon mode={o.mode} />
              </span>
              <span className="result-mode">{MODE_LABEL[o.mode]}</span>
              {o.is_sample ? <SampleBadge /> : <LiveBadge />}
            </div>
            <div className="result-price">{inr(o.median_inr)}</div>
            <div className="muted small">
              typical fare · lowest seen {inr(o.min_inr)}
            </div>
            <OtherWindow main={o} other={otherBy[o.mode]} lead={q.lead} />
            {o.mode === "bus" && (
              <button
                className="btn-seat"
                onClick={() =>
                  setBooking({
                    origin: q.origin,
                    dest: q.dest,
                    originName: q.originName,
                    destName: q.destName,
                    fare: o.median_inr,
                    leadDays: q.lead,
                  })
                }
              >
                Select seats
              </button>
            )}
          </article>
        ))}
      </div>
      {options.length > 1 && cheapest.median_inr < dearest.median_inr && (
        <p className="saving">
          Going by <strong>{MODE_LABEL[cheapest.mode].toLowerCase()}</strong>{" "}
          instead of {MODE_LABEL[dearest.mode].toLowerCase()} saves about{" "}
          <strong>{inr(dearest.median_inr - cheapest.median_inr)}</strong> per
          person.
          {(cheapest.is_sample || dearest.is_sample) && (
            <span className="muted small">
              {" "}
              (Includes sample fares, so treat this as an example.)
            </span>
          )}
        </p>
      )}
      {booking && (
        <BookingModal route={booking} onClose={() => setBooking(null)} />
      )}
    </section>
  );
}

function Change({ value }) {
  if (value == null) return <span className="change">—</span>;
  const cls = value > 0 ? "up" : value < 0 ? "down" : "";
  return (
    <span className={`change ${cls}`}>
      {value > 0 ? "▲" : value < 0 ? "▼" : "•"} {Math.abs(value).toFixed(2)}
    </span>
  );
}

function IndexStrip({ onOpenIndex }) {
  const { data, error } = useApi("/api/index/latest", { lead_days: 7 });
  if (error) return <ErrorBox message={error} />;
  if (!data) return <Loading />;
  const cards = [
    { key: "overall", label: "All-India", ...data.overall },
    ...data.modes.map((m) => ({
      key: m.mode,
      label: MODE_LABEL[m.mode],
      ...m,
    })),
  ];
  return (
    <section className="container">
      <div className="section-head">
        <h2>Travel price index today</h2>
        <button className="link-btn" onClick={onOpenIndex}>
          See full index <ArrowIcon size={16} />
        </button>
      </div>
      <div className="kpis">
        {cards.map((c) => (
          <div key={c.key} className={`kpi mode-${c.key}`}>
            <div className="kpi-top">
              {c.key !== "overall" && (
                <span className="mode-icon small-icon">
                  <ModeIcon mode={c.key} size={18} />
                </span>
              )}
              <span>{c.label}</span>
              {c.key !== "overall" &&
                (c.is_sample ? <SampleBadge /> : <LiveBadge />)}
            </div>
            <div className="kpi-value">{c.value?.toFixed(1) ?? "—"}</div>
            <Change value={c.change} />
          </div>
        ))}
      </div>
      <p className="muted small">
        100 = price level when tracking began · travel about 7 days ahead ·
        updated {when(data.computed_at)}
      </p>
    </section>
  );
}

export default function Search({ onOpenIndex }) {
  const pairs = useApi("/api/pairs");
  const list = pairs.data?.pairs ?? [];
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [lead, setLead] = useState(7);
  const [query, setQuery] = useState(null);

  // From: every city that starts a tracked route. To: only cities tracked from there.
  const origins = [
    ...new Map(list.map((p) => [p.origin, p.origin_name])).entries(),
  ];
  const origin = from || list[0]?.origin;
  const dests = list.filter((p) => p.origin === origin);
  const dest = dests.some((p) => p.dest === to) ? to : dests[0]?.dest;

  function run(pair, days) {
    setQuery({
      origin: pair.origin,
      dest: pair.dest,
      originName: pair.origin_name,
      destName: pair.dest_name,
      lead: days,
    });
  }

  function submit(e) {
    e.preventDefault();
    const pair = dests.find((p) => p.dest === dest);
    if (pair) run(pair, lead);
  }

  return (
    <>
      <section className="hero">
        <div className="container">
          <h1>Compare what it costs to travel across India</h1>
          <p className="hero-sub">
            Flight, train and bus fares between major cities, tracked every 3
            hours and combined into one price index.
          </p>
          {pairs.error && <ErrorBox message={pairs.error} />}
          <form className="search-card" onSubmit={submit}>
            <label className="field">
              <span className="field-label">From</span>
              <select
                value={origin ?? ""}
                onChange={(e) => setFrom(e.target.value)}
                disabled={!list.length}
              >
                {origins.map(([code, name]) => (
                  <option key={code} value={code}>
                    {name}
                  </option>
                ))}
              </select>
            </label>
            <label className="field">
              <span className="field-label">To</span>
              <select
                value={dest ?? ""}
                onChange={(e) => setTo(e.target.value)}
                disabled={!list.length}
              >
                {dests.map((p) => (
                  <option key={p.dest} value={p.dest}>
                    {p.dest_name}
                  </option>
                ))}
              </select>
            </label>
            <div className="field">
              <span className="field-label">When</span>
              <div className="segmented" role="group" aria-label="Travel date">
                {WHEN.map((w) => (
                  <button
                    key={w.days}
                    type="button"
                    className={lead === w.days ? "on" : ""}
                    onClick={() => setLead(w.days)}
                  >
                    {w.label}
                  </button>
                ))}
              </div>
            </div>
            <button
              className="btn-primary"
              type="submit"
              disabled={!list.length}
            >
              Search fares
            </button>
          </form>
          {list.length > 0 && (
            <div className="popular">
              <span>Popular:</span>
              {list.slice(0, 6).map((p) => (
                <button
                  key={`${p.origin}-${p.dest}`}
                  type="button"
                  onClick={() => {
                    setFrom(p.origin);
                    setTo(p.dest);
                    run(p, lead);
                  }}
                >
                  {p.origin_name} → {p.dest_name}
                </button>
              ))}
            </div>
          )}
        </div>
      </section>
      {query && (
        <Results
          key={`${query.origin}-${query.dest}-${query.lead}`}
          q={query}
        />
      )}
      <IndexStrip onOpenIndex={onOpenIndex} />
    </>
  );
}
