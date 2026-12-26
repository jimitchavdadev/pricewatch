<script lang="ts">
  import type { OverviewData } from '$lib/types';

  interface Props {
    rows: OverviewData['regional_comparison'];
  }
  let { rows }: Props = $props();
</script>

<div class="pw-card" style="overflow-x:auto;">
  <h2 style="margin:0 0 12px;font-size:18px;">Regional Price Comparison (Normalized USD)</h2>
  {#if rows.length === 0}
    <p style="color:#94a3b8;margin:0;">No comparison records available.</p>
  {:else}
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
        {#each rows.slice(0, 12) as row}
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
  {/if}
</div>
