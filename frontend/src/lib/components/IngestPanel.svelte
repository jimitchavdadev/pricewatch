<script lang="ts">
  import type { AuthUser, SourceType } from '$lib/types';

  interface Props {
    user: AuthUser | null;
    sources: Array<{ id: number; name: string; source_type: string; confidence_score: number }>;
    submitting: boolean;
    onIngest: (item: {
      raw_product_name: string;
      raw_price: number;
      raw_unit: string;
      region: string;
      source_name: string;
      source_type: SourceType;
    }) => Promise<void>;
  }
  let { user, sources, submitting, onIngest }: Props = $props();

  let rawName = $state('Organic Basmati Rice');
  let rawPrice = $state(1.45);
  let rawUnit = $state('500g');
  let region = $state('North');
  let sourceName = $state('Regional Wholesale Hub');
  let sourceType = $state<SourceType>('wholesale');

  async function handleSubmit(e: Event) {
    e.preventDefault();
    await onIngest({
      raw_product_name: rawName,
      raw_price: Number(rawPrice),
      raw_unit: rawUnit,
      region,
      source_name: sourceName,
      source_type: sourceType
    });
  }
</script>

<div class="pw-card">
  <h2 style="margin:0 0 12px;font-size:18px;">Ingest Price Feed</h2>
  {#if !user}
    <p style="color:#94a3b8;font-size:13px;margin:0 0 12px;">
      Sign in as an <code>OPERATOR</code> or <code>ADMIN</code> to submit new observations.
    </p>
  {/if}
  <form onsubmit={handleSubmit} style="display:flex;flex-direction:column;gap:10px;">
    <label class="pw-field">
      Product Name
      <input id="ingest-name" class="pw-input" required minlength="2" maxlength="160" bind:value={rawName} />
    </label>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <label class="pw-field" style="flex:1;min-width:110px;">
        Price (USD)
        <input id="ingest-price" class="pw-input" type="number" step="0.01" min="0.01" max="1000000" required bind:value={rawPrice} />
      </label>
      <label class="pw-field" style="width:120px;">
        Unit
        <select id="ingest-unit" class="pw-input" bind:value={rawUnit}>
          <option value="kg">kg</option>
          <option value="500g">500g</option>
          <option value="250g">250g</option>
          <option value="g">g</option>
          <option value="L">L</option>
          <option value="500ml">500ml</option>
          <option value="ml">ml</option>
        </select>
      </label>
    </div>
    <div style="display:flex;gap:8px;flex-wrap:wrap;">
      <label class="pw-field" style="flex:1;min-width:110px;">
        Region
        <select id="ingest-region" class="pw-input" bind:value={region}>
          <option value="North">North</option>
          <option value="South">South</option>
          <option value="East">East</option>
          <option value="West">West</option>
        </select>
      </label>
      <label class="pw-field" style="flex:1;min-width:110px;">
        Source Type
        <select id="ingest-source-type" class="pw-input" bind:value={sourceType}>
          <option value="wholesale">wholesale</option>
          <option value="government">government</option>
          <option value="retail">retail</option>
          <option value="crowd">crowd</option>
        </select>
      </label>
    </div>
    <label class="pw-field">
      Source Name
      <input id="ingest-source" class="pw-input" required minlength="2" maxlength="120" bind:value={sourceName} />
    </label>
    <button type="submit" disabled={!user || submitting} class="pw-btn pw-btn-success">
      {submitting ? 'Submitting...' : 'Submit & Normalize'}
    </button>
  </form>

  <h3 style="margin:20px 0 8px;font-size:15px;color:#cbd5e1;">Source Confidence</h3>
  {#if sources.length === 0}
    <p style="color:#94a3b8;font-size:13px;margin:0;">No sources recorded.</p>
  {:else}
    {#each sources as s}
      <div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #1e293b;font-size:13px;">
        <span>{s.name} ({s.source_type})</span>
        <span style="color:#34d399;font-weight:600;">{Math.round(s.confidence_score * 100)}%</span>
      </div>
    {/each}
  {/if}
</div>
