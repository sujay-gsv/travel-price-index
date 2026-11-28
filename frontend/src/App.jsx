import { useState } from "react";
import Search from "./components/Search.jsx";
import Overview from "./components/Overview.jsx";
import Fares from "./components/Fares.jsx";
import DataStatus from "./components/DataStatus.jsx";

const PAGES = [
  { id: "search", label: "Search" },
  { id: "index", label: "Price index" },
  { id: "fares", label: "Cheapest fares" },
  { id: "method", label: "Data & method" },
];

function PageHead({ title, sub, children }) {
  return (
    <div className="page-head">
      <div>
        <h1>{title}</h1>
        {sub && <p className="muted">{sub}</p>}
      </div>
      {children}
    </div>
  );
}

export default function App() {
  const [page, setPage] = useState("search");
  const [leadDays, setLeadDays] = useState(7);

  return (
    <>
      <header className="topbar">
        <div className="container topbar-inner">
          <button className="brand" onClick={() => setPage("search")}>
            <span className="brand-mark" aria-hidden="true">
              ₹
            </span>
            <span className="brand-name">Bharat Travel Price Index</span>
          </button>
          <nav className="nav">
            {PAGES.map((p) => (
              <button
                key={p.id}
                className={page === p.id ? "on" : ""}
                onClick={() => setPage(p.id)}
              >
                {p.label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      {page === "search" && <Search onOpenIndex={() => setPage("index")} />}

      {page !== "search" && (
        <main className="container page">
          {page === "index" && (
            <>
              <PageHead
                title="Price index"
                sub="How travel prices moved since tracking began (100 = starting level)."
              >
                <div
                  className="segmented"
                  role="group"
                  aria-label="Booking window"
                >
                  {[7, 30].map((d) => (
                    <button
                      key={d}
                      className={leadDays === d ? "on" : ""}
                      onClick={() => setLeadDays(d)}
                    >
                      {d === 7 ? "Next week" : "Next month"}
                    </button>
                  ))}
                </div>
              </PageHead>
              <Overview leadDays={leadDays} />
            </>
          )}
          {page === "fares" && (
            <>
              <PageHead
                title="Cheapest fares"
                sub="Every tracked route, ranked by typical fare, and whether booking early pays off."
              />
              <Fares />
            </>
          )}
          {page === "method" && (
            <>
              <PageHead
                title="Data & method"
                sub="Where the numbers come from and how the index is calculated."
              />
              <DataStatus />
            </>
          )}
        </main>
      )}

      <footer className="footer">
        <div className="container">
          Flight fares are live from public ixigo route pages (allowed by
          robots.txt). Train and bus fares are simulated sample data, clearly
          marked. Hackathon prototype.
        </div>
      </footer>
    </>
  );
}
