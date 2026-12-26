<script lang="ts">
  interface Props {
    onLogin: (username: string, password: string) => Promise<void>;
    loading: boolean;
    error: string;
  }
  let { onLogin, loading, error }: Props = $props();
  let username = $state('');
  let password = $state('');

  async function handleSubmit(e: Event) {
    e.preventDefault();
    await onLogin(username.trim(), password);
  }
</script>

<section class="pw-card" style="margin-bottom:20px;">
  <h2 style="margin:0 0 8px;font-size:16px;color:#f8fafc;">Operator / Admin Sign In</h2>
  <p style="margin:0 0 12px;font-size:13px;color:#94a3b8;">
    Sign in to ingest price feeds (<code>OPERATOR</code>/<code>ADMIN</code>) or run ML outlier scans (<code>ADMIN</code>).
  </p>
  {#if error}
    <div role="alert" style="padding:8px 12px;border-radius:8px;background:#450a0a;border:1px solid #dc2626;color:#fecaca;margin-bottom:10px;font-size:13px;">
      {error}
    </div>
  {/if}
  <form onsubmit={handleSubmit} class="pw-login-row">
    <label class="pw-field">
      Username
      <input id="login-username" class="pw-input" required bind:value={username} placeholder="operator or admin" />
    </label>
    <label class="pw-field">
      Password
      <input id="login-password" class="pw-input" type="password" required bind:value={password} placeholder="Password" />
    </label>
    <button type="submit" disabled={loading} class="pw-btn pw-btn-primary">
      {loading ? 'Signing in...' : 'Sign In'}
    </button>
  </form>
</section>
