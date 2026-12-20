<script lang="ts">
  import { onMount } from 'svelte';

  const API_URL = 'http://127.0.0.1:14207';

  interface OverviewData {
    metrics: {
      total_observations: number;
      tracked_commodities: number;
      active_sources: number;
      outlier_alerts: number;
    };
    sources: Array<{ id: number; name: string; source_type: string; confidence_score: number }>;
    regional_comparison: Array<{
      commodity: string;
      region: string;
      avg_price: number;
      min_price: number;
      max_price: number;
      samples: number;
    }>;
    outliers: Array<{
      id: number;
      commodity_name: string;
      region: string;
      source_name: string;
      normalized_price: number;
      outlier_score: number;
    }>;
    recent_observations: Array<{
      id: number;
      commodity_name: string;
      region: string;
      source_name: string;
      raw_product_name: string;
      raw_unit: string;
      normalized_price: number;
      standard_unit: string;
      is_outlier: boolean;
    }>;
  }

  let data: OverviewData | null = $state(null);
  let selectedRegion = $state('ALL');
  let loading = $state(true);
  let statusMsg = $state('');

  let rawName = $state('Organic Basmati Rice');
  let rawPrice = $state(1.45);
  let rawUnit = $state('500g');
  let region = $state('North');
  let sourceName = $state('Regional Wholesale Hub');

  async function loadOverview() {
    loading = true;
    try {
      const qs = selectedRegion !== 'ALL' ? `?region=${encodeURIComponent(selectedRegion)}` : '';
      const res = await fetch(`${API_URL}/api/prices/overview${qs}`);
      data = await res.json();
    } catch (err) {
      statusMsg = 'Failed to load PriceWatch API';
    } finally {
      loading = false;
    }
  }

  async function submitObservation(e: Event) {
    e.preventDefault();
    statusMsg = 'Ingesting & normalizing price feed...';
    const res = await fetch(`${API_URL}/api/prices/ingest`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        items: [
          {
            raw_product_name: rawName,
            raw_price: Number(rawPrice),
            raw_unit: rawUnit,
            region,
            source_name: sourceName,
            source_type: 'wholesale'
          }
        ]
      })
    });
    if (res.ok) {
      statusMsg = 'Price observation ingested and normalized.';
      await loadOverview();
    }
  }

  async function runOutlierScan() {
    statusMsg = 'Running scikit-learn IsolationForest scan...';
    const res = await fetch(`${API_URL}/api/prices/detect-outliers`, { method: 'POST' });
    if (res.ok) {
      const body = await res.json();
      statusMsg = `Checked ${body.checked} records (${body.outliers_flagged} outliers flagged).`;
      await loadOverview();
    }
  }

  onMount(loadOverview);
</script>

<main style="max-width:1200px;margin:0 auto;padding:24px;">
  <header style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:24px;">
    <div>
      <h1 style="margin:0;font-size:28px;color:#38bdf8;">PriceWatch</h1>
      <p style="margin:4px 0 0;color:#94a3b8;">Essential Goods Price Intelligence &amp; Regional Anomaly Monitor</p>
    </div>
    <div style="display:flex;gap:10px;align-items:center;">
      <select bind:value={selectedRegion} onchange={loadOverview} style="padding:8px 12px;border-radius:8px;background:#1e293b;color:#f8fafc;border:1px solid #334155;">
        <option value="ALL">All Regions</option>
        <option value="North">North</option>
        <option value="South">South</option>
        <option value="East">East</option>
        <option value="West">West</option>
      </select>
      <button onclick={runOutlierScan} style="padding:8px 14px;border-radius:8px;border:none;background:#0284c7;color:white;font-weight:600;cursor:pointer;">
        Run Outlier Scan
      </button>
      <a href={`${API_URL}/api/prices/export.csv`} style="padding:8px 14px;border-radius:8px;background:#1e293b;color:#38bdf8;text-decoration:none;border:1px solid #334155;font-weight:600;">
        Export CSV
      </a>
    </div>
  </header>

  {#if statusMsg}
    <div style="padding:10px 14px;border-radius:8px;background:#0f172a;border:1px solid #0284c7;margin-bottom:16px;color:#bae6fd;">
      {statusMsg}
    </div>
  {/if}

  {#if loading && !data}
    <p>Loading PriceWatch telemetry...</p>
  {:else if data}
    <section style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin-bottom:24px;">
      <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:16px;">
        <div style="color:#94a3b8;font-size:13px;">Observations</div>
        <div style="font-size:28px;font-weight:700;">{data.metrics.total_observations}</div>
      </div>
      <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:16px;">
        <div style="color:#94a3b8;font-size:13px;">Tracked Commodities</div>
        <div style="font-size:28px;font-weight:700;">{data.metrics.tracked_commodities}</div>
      </div>
      <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:16px;">
        <div style="color:#94a3b8;font-size:13px;">Active Sources</div>
        <div style="font-size:28px;font-weight:700;">{data.metrics.active_sources}</div>
      </div>
      <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:16px;">
        <div style="color:#94a3b8;font-size:13px;">Outlier Alerts</div>
        <div style="font-size:28px;font-weight:700;color:#f87171;">{data.metrics.outlier_alerts}</div>
      </div>
    </section>

    <section style="display:grid;grid-template-columns:2fr 1fr;gap:20px;margin-bottom:24px;">
      <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:16px;">
        <h2 style="margin:0 0 12px;font-size:18px;">Regional Price Comparison (Normalized USD)</h2>
        <table style="width:100%;border-collapse:collapse;font-size:14px;">
          <thead>
            <tr style="text-align:left;border-bottom:1px solid #1f2937;color:#94a3b8;">
              <th style="padding:8px;">Commodity</th>
              <th style="padding:8px;">Region</th>
              <th style="padding:8px;">Avg</th>
              <th style="padding:8px;">Range</th>
              <th style="padding:8px;">Samples</th>
            </tr>
          </thead>
          <tbody>
            {#each data.regional_comparison.slice(0, 12) as row}
              <tr style="border-bottom:1px solid #1e293b;">
                <td style="padding:8px;">{row.commodity}</td>
                <td style="padding:8px;">{row.region}</td>
                <td style="padding:8px;font-weight:600;color:#38bdf8;">${row.avg_price.toFixed(2)}</td>
                <td style="padding:8px;">${row.min_price.toFixed(2)} - ${row.max_price.toFixed(2)}</td>
                <td style="padding:8px;">{row.samples}</td>
              </tr>
            {/each}
          </tbody>
        </table>
      </div>

      <div style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:16px;">
        <h2 style="margin:0 0 12px;font-size:18px;">Ingest Price Feed</h2>
        <form onsubmit={submitObservation} style="display:flex;flex-direction:column;gap:10px;">
          <input bind:value={rawName} placeholder="Raw Product Name" style="padding:8px;border-radius:6px;background:#1e293b;color:white;border:1px solid #334155;" />
          <div style="display:flex;gap:8px;">
            <input type="number" step="0.01" bind:value={rawPrice} style="flex:1;padding:8px;border-radius:6px;background:#1e293b;color:white;border:1px solid #334155;" />
            <input bind:value={rawUnit} placeholder="Unit (kg, 500g, L)" style="width:110px;padding:8px;border-radius:6px;background:#1e293b;color:white;border:1px solid #334155;" />
          </div>
          <select bind:value={region} style="padding:8px;border-radius:6px;background:#1e293b;color:white;border:1px solid #334155;">
            <option value="North">North</option>
            <option value="South">South</option>
            <option value="East">East</option>
            <option value="West">West</option>
          </select>
          <input bind:value={sourceName} placeholder="Source Name" style="padding:8px;border-radius:6px;background:#1e293b;color:white;border:1px solid #334155;" />
          <button type="submit" style="padding:10px;border-radius:8px;border:none;background:#10b981;color:#052e16;font-weight:700;cursor:pointer;">
            Submit &amp; Normalize
          </button>
        </form>

        <h3 style="margin:20px 0 8px;font-size:15px;color:#cbd5e1;">Source Confidence</h3>
        {#each data.sources as s}
          <div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #1e293b;font-size:13px;">
            <span>{s.name} ({s.source_type})</span>
            <span style="color:#34d399;font-weight:600;">{Math.round(s.confidence_score * 100)}%</span>
          </div>
        {/each}
      </div>
    </section>

    <section style="background:#111827;border:1px solid #1f2937;border-radius:12px;padding:16px;">
      <h2 style="margin:0 0 12px;font-size:18px;">Flagged Price Outliers</h2>
      {#if data.outliers.length === 0}
        <p style="color:#94a3b8;">No price anomalies detected.</p>
      {:else}
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;">
          {#each data.outliers as out}
            <div style="background:#1f2937;border-left:4px solid #ef4444;border-radius:8px;padding:12px;">
              <div style="font-weight:700;">{out.commodity_name}</div>
              <div style="font-size:13px;color:#cbd5e1;">{out.region} • {out.source_name}</div>
              <div style="margin-top:6px;font-size:18px;color:#f87171;font-weight:700;">${out.normalized_price.toFixed(2)}</div>
              <div style="font-size:12px;color:#94a3b8;">Isolation score: {out.outlier_score}</div>
            </div>
          {/each}
        </div>
      {/if}
    </section>
  {/if}
</main>
