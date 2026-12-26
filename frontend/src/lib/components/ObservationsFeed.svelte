<script lang="ts">
  import type { OutlierRow, RecentObservation } from '$lib/types';

  interface Props {
    outliers: OutlierRow[];
    recentObservations: RecentObservation[];
  }
  let { outliers, recentObservations }: Props = $props();
</script>

<section class="pw-card" style="margin-bottom:20px;">
  <h2 style="margin:0 0 12px;font-size:18px;">Flagged Price Outliers</h2>
  {#if outliers.length === 0}
    <p style="color:#94a3b8;margin:0;">No price anomalies detected.</p>
  {:else}
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:12px;">
      {#each outliers as out}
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

<section class="pw-card">
  <h2 style="margin:0 0 12px;font-size:18px;">Recent Observations</h2>
  {#if recentObservations.length === 0}
    <p style="color:#94a3b8;margin:0;">No observations found for this filter.</p>
  {:else}
    <div style="overflow-x:auto;">
      <table style="width:100%;border-collapse:collapse;font-size:13px;">
        <thead>
          <tr style="text-align:left;border-bottom:1px solid #1f2937;color:#94a3b8;">
            <th style="padding:8px;">Commodity</th>
            <th style="padding:8px;">Raw Label</th>
            <th style="padding:8px;">Region</th>
            <th style="padding:8px;">Source</th>
            <th style="padding:8px;">Normalized</th>
            <th style="padding:8px;">Status</th>
          </tr>
        </thead>
        <tbody>
          {#each recentObservations.slice(0, 15) as obs}
            <tr style="border-bottom:1px solid #1e293b;">
              <td style="padding:8px;">{obs.commodity_name}</td>
              <td style="padding:8px;color:#cbd5e1;">{obs.raw_product_name} ({obs.raw_unit})</td>
              <td style="padding:8px;">{obs.region}</td>
              <td style="padding:8px;">{obs.source_name}</td>
              <td style="padding:8px;font-weight:600;color:#38bdf8;">${obs.normalized_price.toFixed(2)}/{obs.standard_unit}</td>
              <td style="padding:8px;">
                <span style="color:{obs.is_outlier ? '#f87171' : '#34d399'};font-weight:600;">
                  {obs.is_outlier ? 'OUTLIER' : 'NORMAL'}
                </span>
              </td>
            </tr>
          {/each}
        </tbody>
      </table>
    </div>
  {/if}
</section>
