import { useState } from "react";
import {
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
} from "chart.js";
import { Line } from "react-chartjs-2";
import { MODE_LABEL, when } from "../api.js";
import { useApi } from "../useApi.js";
import { ErrorBox, LiveBadge, Loading, SampleBadge } from "./Status.jsx";
import IndexStats from "./IndexStats.jsx";

ChartJS.register(
  LineElement,
  PointElement,
  LinearScale,
  CategoryScale,
  Tooltip,
  Legend,
);

const SERIES = [
  { key: "overall", label: "All modes", color: "#0e4a44" },
  { key: "flight", label: "Flight", color: "#1f6fb2" },
  { key: "train", label: "Train", color: "#b4521f" },
  { key: "bus", label: "Bus", color: "#5e7f1f" },
];

function Change({ value }) {
  if (value == null) return <span className="change">no earlier reading</span>;
  const cls = value > 0 ? "up" : value < 0 ? "down" : "";
  const sign = value > 0 ? "+" : "";
  return (
    <span className={`change ${cls}`}>
      {sign}
      {value.toFixed(2)} since last update
    </span>
  );
}

function History({ leadDays }) {
  const [series, setSeries] = useState("overall");
  const params =
    series === "overall"
      ? { scope: "overall", lead_days: leadDays }
      : { scope: "mode", mode: series, lead_days: leadDays };
  const { data, error, loading } = useApi("/api/index/history", params);
  const meta = SERIES.find((s) => s.key === series);

  return (
    <section className="panel">
      <div className="panel-head">
        <h2>Index over time</h2>
        <div className="chips">
          {SERIES.map((s) => (
            <button
              key={s.key}
              className={series === s.key ? "on" : ""}
              onClick={() => setSeries(s.key)}
            >
              {s.label}
            </button>
          ))}
        </div>
      </div>
      {loading && <Loading />}
      {error && <ErrorBox message={error} />}
      {data && data.points.length < 2 && (
        <p className="muted">
          Only {data.points.length} reading so far. A new point is added every 3
          hours.
        </p>
      )}
      {data && data.points.length > 0 && (
        <div className="chart">
          <Line
            data={{
              labels: data.points.map((p) => when(p.computed_at)),
              datasets: [
                {
                  label: meta.label,
                  data: data.points.map((p) => p.value),
                  borderColor: meta.color,
                  backgroundColor: meta.color,
                  borderWidth: 2.5,
                  pointRadius: 4,
                  pointHoverRadius: 6,
                  tension: 0.25,
                },
              ],
            }}
            options={{
              maintainAspectRatio: false,
              plugins: { legend: { display: false } },
              scales: {
                y: {
                  title: { display: true, text: "Index (base = 100)" },
                  grid: { color: "#e6e9e4" },
                },
                x: { ticks: { maxTicksLimit: 6 }, grid: { display: false } },
              },
            }}
          />
        </div>
      )}
    </section>
  );
}

export default function Overview({ leadDays }) {
  const { data, error, loading } = useApi("/api/index/latest", {
    lead_days: leadDays,
  });

  return (
    <>
      {loading && <Loading />}
      {error && <ErrorBox message={error} />}
      {data && (
        <section className="headline">
          <div className="big">
            <span className="label">All-India travel index</span>
            <span className="num">{data.overall.value?.toFixed(1) ?? "—"}</span>
            <Change value={data.overall.change} />
            <span className="muted small">
              Updated {when(data.computed_at)}. 100 = the price level when
              tracking began.
            </span>
          </div>
          <div className="modes">
            {data.modes.map((m) => (
              <div key={m.mode} className={`mode mode-${m.mode}`}>
                <span className="label">
                  {MODE_LABEL[m.mode]}{" "}
                  {m.is_sample ? <SampleBadge /> : <LiveBadge />}
                </span>
                <span className="num">{m.value?.toFixed(1) ?? "—"}</span>
                <Change value={m.change} />
              </div>
            ))}
          </div>
        </section>
      )}
      <History leadDays={leadDays} />
      <IndexStats leadDays={leadDays} />
    </>
  );
}
