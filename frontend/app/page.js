"use client";

import { useState } from "react";
import { downloadSummaryPdf, fetchEarningsSummary } from "../lib/api";

export default function HomePage() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [error, setError] = useState("");
  const [summary, setSummary] = useState(null);

  async function onSubmit(event) {
    event.preventDefault();
    setError("");
    setSummary(null);

    if (!query.trim()) {
      setError("Enter a company name or ticker.");
      return;
    }

    setLoading(true);
    try {
      const data = await fetchEarningsSummary(query);
      setSummary(data);
    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  async function onDownloadPdf() {
    if (!summary) {
      return;
    }

    setDownloading(true);
    setError("");
    try {
      const blob = await downloadSummaryPdf(summary);
      const href = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = href;
      anchor.download = `${summary.ticker}_earnings_summary.pdf`;
      anchor.click();
      URL.revokeObjectURL(href);
    } catch (err) {
      setError(err.message || "Failed to generate PDF.");
    } finally {
      setDownloading(false);
    }
  }

  return (
    <main className="page">
      <section className="panel">
        <h1>Internal Earnings Tool</h1>
        <p className="subtitle">
          Search by ticker or company name, review AI summary, and export a PDF report.
        </p>

        <form onSubmit={onSubmit} className="searchForm">
          <input
            type="text"
            placeholder="Try AAPL or Microsoft"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            aria-label="Company name or ticker"
          />
          <button type="submit" disabled={loading}>
            {loading ? "Loading..." : "Search"}
          </button>
        </form>

        {error && <p className="error">{error}</p>}

        {summary && (
          <div className="results">
            <header className="resultsHeader">
              <div>
                <h2>
                  {summary.company_name} ({summary.ticker})
                </h2>
                <p>As of {summary.as_of_date}</p>
              </div>
              <button onClick={onDownloadPdf} disabled={downloading}>
                {downloading ? "Building PDF..." : "Generate PDF"}
              </button>
            </header>

            <article className="card">
              <h3>AI Summary</h3>
              <p>{summary.summary}</p>
            </article>

            <article className="card">
              <h3>Metrics</h3>
              <div className="metrics">
                {summary.metrics.map((metric) => (
                  <div className="metric" key={metric.label}>
                    <span>{metric.label}</span>
                    <strong>{metric.value}</strong>
                  </div>
                ))}
              </div>
            </article>

            <article className="card">
              <h3>Highlights</h3>
              <ul>
                {summary.highlights.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </article>

            <article className="card">
              <h3>Watchpoints</h3>
              <ul>
                {summary.watchpoints.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </article>

            <article className="card">
              <h3>Sources</h3>
              <ul>
                {summary.sources.map((source) => (
                  <li key={source.url}>
                    <a href={source.url} target="_blank" rel="noreferrer">
                      {source.label}
                    </a>
                  </li>
                ))}
              </ul>
            </article>
          </div>
        )}
      </section>
    </main>
  );
}
