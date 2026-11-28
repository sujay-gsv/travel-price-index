import { useState } from "react";
import { MODE_LABEL, inr, when } from "../api.js";
import { useApi } from "../useApi.js";
import { ErrorBox, LiveBadge, Loading, SampleBadge } from "./Status.jsx";
import BookingModal from "./BookingModal.jsx";

const PAGE_SIZE = 12;

function Runs() {
  const { data, error, loading } = useApi("/api/status", { limit: 9 });
  const [booking, setBooking] = useState(false);
  return (
    <section className="panel">
      <h2>Latest collection runs</h2>
      <p className="muted small">
        Tip: click a sample-bus row to try the demo seat booking.
      </p>
      {loading && <Loading />}
      {error && <ErrorBox message={error} />}
      {data && (
        <table>
          <thead>
            <tr>
              <th>Source</th>
              <th>When</th>
              <th>Status</th>
              <th className="r">Rows</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            {data.runs.map((r, i) => (
              <tr
                key={i}
                className={r.source === "sample-bus" ? "clickable" : ""}
                onClick={
                  r.source === "sample-bus" ? () => setBooking(true) : undefined
                }
                title={
                  r.source === "sample-bus"
                    ? "Open the demo seat booking"
                    : undefined
                }
              >
                <td>
                  {r.source} {r.is_sample ? <SampleBadge /> : <LiveBadge />}
                </td>
                <td>{when(r.started_at)}</td>
                <td className={`st st-${r.status}`}>{r.status}</td>
                <td className="r">{r.rows_saved}</td>
                <td className="muted small">{r.error ?? ""}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {booking && (
        <BookingModal route={null} onClose={() => setBooking(false)} />
      )}
    </section>
  );
}

function Basket() {
  const [page, setPage] = useState(1);
  const { data, error, loading } = useApi("/api/routes", {
    page,
    page_size: PAGE_SIZE,
  });
  const pages = data ? Math.ceil(data.total / PAGE_SIZE) : 1;
  return (
    <section className="panel">
      <h2>Routes in the basket</h2>
      {loading && <Loading />}
      {error && <ErrorBox message={error} />}
      {data && (
        <>
          <table>
            <thead>
              <tr>
                <th>Route</th>
                <th>Mode</th>
                <th className="r">Weight</th>
                <th className="r">Latest median (7 days)</th>
              </tr>
            </thead>
            <tbody>
              {data.items.map((r) => (
                <tr key={r.id}>
                  <td>
                    {r.origin} → {r.dest}
                  </td>
                  <td>{MODE_LABEL[r.mode]}</td>
                  <td className="r">{r.weight}</td>
                  <td className="r">{inr(r.latest_median_inr)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="pager">
            <button disabled={page <= 1} onClick={() => setPage(page - 1)}>
              Previous
            </button>
            <span className="muted small">
              Page {page} of {pages}
            </span>
            <button disabled={page >= pages} onClick={() => setPage(page + 1)}>
              Next
            </button>
          </div>
        </>
      )}
    </section>
  );
}

export default function DataStatus() {
  return (
    <>
      <section className="panel method">
        <h2>How the index is calculated</h2>
        <ol>
          <li>
            A fixed basket of 8 city pairs, each tracked by flight, train and
            bus.
          </li>
          <li>
            Fares are collected every 3 hours for travel about 7 and about 30
            days ahead.
          </li>
          <li>
            For each route we take the median fare, so one odd fare can't swing
            the result.
          </li>
          <li>
            Each route is compared with its first recorded price (its base =
            100).
          </li>
          <li>
            Mode index = weighted average of its routes. Overall = weighted
            average of modes (flight 30%, train 50%, bus 20%).
          </li>
          <li>
            If a mode can't be collected in a run, its last value is carried
            forward, so the overall index only moves when prices move.
          </li>
        </ol>
        <p className="note">
          <strong>Data honesty:</strong> flight fares are <LiveBadge /> from
          public ixigo route pages that robots.txt allows. Train and bus fares
          are <SampleBadge /> (simulated) because no train or bus site we
          checked allows automated collection. Weights are placeholders, to be
          replaced with DGCA and Indian Railways passenger data.
        </p>
      </section>
      <Runs />
      <Basket />
    </>
  );
}
