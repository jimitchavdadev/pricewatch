<script lang="ts">
  import type { PlotlyTrace } from '$lib/types';

  interface Props {
    traces: PlotlyTrace[];
  }
  let { traces }: Props = $props();

  const colors = ['#38bdf8', '#34d399', '#fbbf24', '#f87171', '#a78bfa'];

  let commodities = $derived(traces.length > 0 ? traces[0].x : []);
  let maxPrice = $derived(
    Math.max(1, ...traces.flatMap((t) => t.y.map((v) => (Number.isFinite(v) ? v : 0))))
  );
</script>

<div class="pw-card" style="margin-bottom:20px;">
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
    <h2 style="margin:0;font-size:17px;">Regional Price Spread (Chart Telemetry)</h2>
    <div style="display:flex;gap:12px;flex-wrap:wrap;font-size:12px;">
      {#each traces as trace, idx}
        <span style="display:flex;align-items:center;gap:4px;color:#cbd5e1;">
          <span style="width:10px;height:10px;border-radius:2px;background:{colors[idx % colors.length]};display:inline-block;"></span>
          {trace.name}
        </span>
      {/each}
    </div>
  </div>
  {#if commodities.length === 0 || traces.length === 0}
    <p style="color:#94a3b8;font-size:13px;margin:0;">No chart series available for the selected region.</p>
  {:else}
    <div style="overflow-x:auto;">
      <svg viewBox="0 0 640 200" style="width:100%;max-height:200px;display:block;" role="img" aria-label="Regional Price Comparison Chart">
        {#each commodities as name, cIdx}
          {@const groupW = 600 / Math.max(1, commodities.length)}
          {@const barW = Math.max(6, (groupW - 14) / Math.max(1, traces.length))}
          {#each traces as trace, tIdx}
            {@const val = trace.y[cIdx] ?? 0}
            {@const barH = Math.max(2, (val / maxPrice) * 140)}
            {@const x = 30 + cIdx * groupW + tIdx * barW}
            {@const y = 160 - barH}
            <rect {x} {y} width={barW - 2} height={barH} rx="2" fill={colors[tIdx % colors.length]}>
              <title>{name} ({trace.name}): ${val.toFixed(2)}</title>
            </rect>
          {/each}
          <text x={30 + cIdx * groupW + groupW / 2 - 4} y="180" fill="#94a3b8" font-size="10" text-anchor="middle">
            {name.length > 14 ? `${name.slice(0, 12)}..` : name}
          </text>
        {/each}
      </svg>
    </div>
  {/if}
</div>
