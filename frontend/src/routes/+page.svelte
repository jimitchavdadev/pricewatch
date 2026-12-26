<script lang="ts">
  import { onMount } from 'svelte';
  import '../app.css';
  import {
    API_URL,
    fetchOverview,
    ingestObservation,
    loginUser,
    triggerOutlierScan
  } from '$lib/api';
  import ComparisonTable from '$lib/components/ComparisonTable.svelte';
  import IngestPanel from '$lib/components/IngestPanel.svelte';
  import KpiGrid from '$lib/components/KpiGrid.svelte';
  import LoginPanel from '$lib/components/LoginPanel.svelte';
  import ObservationsFeed from '$lib/components/ObservationsFeed.svelte';
  import RegionalChart from '$lib/components/RegionalChart.svelte';
  import type { AuthUser, OverviewData, SourceType } from '$lib/types';

  let data: OverviewData | null = $state(null);
  let selectedRegion = $state('ALL');
  let loading = $state(true);
  let scanning = $state(false);
  let submitting = $state(false);
  let authLoading = $state(false);
  let statusMsg = $state('');
  let errorMsg = $state('');
  let authError = $state('');
  let showLogin = $state(false);
  let token = $state('');
  let user: AuthUser | null = $state(null);

  let exportHref = $derived(
    selectedRegion !== 'ALL'
      ? `${API_URL}/api/prices/export.csv?region=${encodeURIComponent(selectedRegion)}`
      : `${API_URL}/api/prices/export.csv`
  );

  async function loadOverview() {
    loading = true;
    errorMsg = '';
    try {
      data = await fetchOverview(selectedRegion);
    } catch (err) {
      errorMsg = err instanceof Error ? err.message : 'Failed to load PriceWatch API';
    } finally {
      loading = false;
    }
  }

  async function handleLogin(username: string, password: string) {
    authLoading = true;
    authError = '';
    try {
      const res = await loginUser(username, password);
      token = res.access_token;
      user = res.user;
      localStorage.setItem('pricewatch_token', res.access_token);
      localStorage.setItem('pricewatch_user', JSON.stringify(res.user));
      showLogin = false;
      statusMsg = `Signed in as ${res.user.username} (${res.user.role}).`;
    } catch (err) {
      authError = err instanceof Error ? err.message : 'Sign-in failed';
    } finally {
      authLoading = false;
    }
  }

  function logout() {
    token = '';
    user = null;
    localStorage.removeItem('pricewatch_token');
    localStorage.removeItem('pricewatch_user');
    statusMsg = 'Signed out.';
    errorMsg = '';
  }

  async function handleIngest(item: {
    raw_product_name: string;
    raw_price: number;
    raw_unit: string;
    region: string;
    source_name: string;
    source_type: SourceType;
  }) {
    if (!token) {
      errorMsg = 'Please sign in first to ingest observations.';
      return;
    }
    submitting = true;
    errorMsg = '';
    statusMsg = 'Ingesting & normalizing price feed...';
    try {
      await ingestObservation(token, item);
      statusMsg = 'Price observation ingested and normalized.';
      await loadOverview();
    } catch (err) {
      statusMsg = '';
      errorMsg = err instanceof Error ? err.message : 'Ingestion failed';
    } finally {
      submitting = false;
    }
  }

  async function handleOutlierScan() {
    if (!token) {
      errorMsg = 'Please sign in as ADMIN to run the outlier scan.';
      return;
    }
    scanning = true;
    errorMsg = '';
    statusMsg = 'Running scikit-learn IsolationForest scan...';
    try {
      const body = await triggerOutlierScan(token);
      statusMsg = `Checked ${body.checked} records (${body.outliers_flagged} outliers flagged).`;
      await loadOverview();
    } catch (err) {
      statusMsg = '';
      errorMsg = err instanceof Error ? err.message : 'Outlier scan failed';
    } finally {
      scanning = false;
    }
  }

  onMount(() => {
    const savedToken = localStorage.getItem('pricewatch_token');
    const savedUser = localStorage.getItem('pricewatch_user');
    if (savedToken && savedUser) {
      try {
        token = savedToken;
        user = JSON.parse(savedUser);
      } catch {
        localStorage.removeItem('pricewatch_token');
        localStorage.removeItem('pricewatch_user');
      }
    }
    loadOverview();
  });
</script>

<main class="pw-main">
  <header class="pw-header">
    <div>
      <h1 style="margin:0;font-size:28px;color:#38bdf8;">PriceWatch</h1>
      <p style="margin:4px 0 0;color:#94a3b8;">Essential Goods Price Intelligence &amp; Regional Anomaly Monitor</p>
    </div>
    <div class="pw-controls">
      <select aria-label="Filter by region" bind:value={selectedRegion} onchange={loadOverview} class="pw-input">
        <option value="ALL">All Regions</option>
        <option value="North">North</option>
        <option value="South">South</option>
        <option value="East">East</option>
        <option value="West">West</option>
      </select>
      <button onclick={handleOutlierScan} disabled={scanning || !user || user.role !== 'ADMIN'} class="pw-btn pw-btn-primary">
        {scanning ? 'Scanning...' : 'Run Outlier Scan'}
      </button>
      <a href={exportHref} class="pw-btn pw-btn-secondary">Export CSV</a>
      {#if user}
        <span style="font-size:12px;color:#cbd5e1;">{user.username} ({user.role})</span>
        <button onclick={logout} class="pw-btn pw-btn-secondary">Sign Out</button>
      {:else}
        <button onclick={() => (showLogin = !showLogin)} class="pw-btn pw-btn-secondary">
          {showLogin ? 'Close Sign In' : 'Sign In'}
        </button>
      {/if}
    </div>
  </header>

  {#if showLogin && !user}
    <LoginPanel onLogin={handleLogin} loading={authLoading} error={authError} />
  {/if}

  {#if errorMsg}
    <div role="alert" style="padding:10px 14px;border-radius:8px;background:#450a0a;border:1px solid #dc2626;margin-bottom:16px;color:#fecaca;display:flex;justify-content:space-between;align-items:center;gap:10px;">
      <span>{errorMsg}</span>
      <button onclick={loadOverview} class="pw-btn pw-btn-secondary">Retry</button>
    </div>
  {/if}

  {#if statusMsg}
    <div role="status" style="padding:10px 14px;border-radius:8px;background:#0f172a;border:1px solid #0284c7;margin-bottom:16px;color:#bae6fd;">
      {statusMsg}
    </div>
  {/if}

  {#if loading && !data}
    <p>Loading PriceWatch telemetry...</p>
  {:else if data}
    <KpiGrid metrics={data.metrics} rows={data.regional_comparison} />

    <RegionalChart traces={data.plotly_chart?.data ?? []} />

    <section class="pw-grid-2">
      <ComparisonTable rows={data.regional_comparison} />
      <IngestPanel {user} sources={data.sources} {submitting} onIngest={handleIngest} />
    </section>

    <ObservationsFeed outliers={data.outliers} recentObservations={data.recent_observations} />
  {/if}
</main>
