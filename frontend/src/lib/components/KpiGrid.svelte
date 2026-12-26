<script lang="ts">
  import type { OverviewData } from '$lib/types';

  interface Props {
    metrics: OverviewData['metrics'];
    rows: OverviewData['regional_comparison'];
  }
  let { metrics, rows }: Props = $props();
</script>

<section class="pw-kpis">
  <div class="pw-card">
    <div style="color:#94a3b8;font-size:13px;">Observations</div>
    <div style="font-size:28px;font-weight:700;">{metrics.total_observations}</div>
  </div>
  <div class="pw-card">
    <div style="color:#94a3b8;font-size:13px;">Tracked Commodities</div>
    <div style="font-size:28px;font-weight:700;">{metrics.tracked_commodities}</div>
  </div>
  <div class="pw-card">
    <div style="color:#94a3b8;font-size:13px;">Active Sources</div>
    <div style="font-size:28px;font-weight:700;">{metrics.active_sources}</div>
  </div>
  <div class="pw-card">
    <div style="color:#94a3b8;font-size:13px;">Outlier Alerts</div>
    <div style="font-size:28px;font-weight:700;color:#f87171;">{metrics.outlier_alerts}</div>
  </div>
</section>
