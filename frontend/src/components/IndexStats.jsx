import { MODE_LABEL, when } from "../api.js";
import { useApi } from "../useApi.js";
import { ErrorBox, Loading } from "./Status.jsx";

const LABEL = { overall: "All modes", ...MODE_LABEL };

function Point({ point }) {
  if (!point) return <td className="r muted">—</td>;
  return (
    <td className="r">
      <span className="mono">{point.value.toFixed(2)}</span>
      <span className="muted small stat-date">{when(point.at)}</span>
    </td>
  );
}

export default function IndexStats({ leadDays }) {
  const { data, error, loading } = useApi("/api/index/stats", {
    lead_days: leadDays,
  });

  return (
    <section className="panel">
      <h2>Index readings</h2>
      {loading && <Loading />}
      {error && <ErrorBox message={error} />}
      {data && (
        <table>
          <thead>
            <tr>
              <th>Index</th>
              <th className="r">Latest</th>
              <th className="r">Previous</th>
              <th className="r">Highest</th>
              <th className="r">Lowest</th>
              <th className="r">Readings</th>
            </tr>
          </thead>
          <tbody>
            {data.series.map((s) => (
              <tr key={s.series}>
                <td>{LABEL[s.series]}</td>
                <Point point={s.latest} />
                <Point point={s.previous} />
                <Point point={s.highest} />
                <Point point={s.lowest} />
                <td className="r">{s.readings}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <p className="muted small">
        Base = 100 (first collection). Booking window: about {leadDays} days
        ahead.
      </p>
    </section>
  );
}
