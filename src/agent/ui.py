"""The Orchestrator's repo-URL UI, served at ``GET /``.

A single, self-contained HTML page (no external assets): paste a GitHub repo URL
(or an org), submit, and the orchestrator classifies + routes to the matching CI
worker and renders the report. It posts to the same ``/run`` endpoint the API
uses, so there is one code path. This is the shared, single entry point for both
the .NET Core and .NET Framework CI agents — the user never picks a stack.
"""

INDEX_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Agentic CI/CD — Orchestrator</title>
<style>
  :root { --fg:#1f2933; --muted:#7b8794; --line:#e4e7eb; --accent:#2563eb; --ok:#047857; --err:#b91c1c; --warn:#b45309; }
  * { box-sizing: border-box; }
  body { font-family: -apple-system, Segoe UI, Roboto, sans-serif; color: var(--fg); max-width: 760px; margin: 3rem auto; padding: 0 1.25rem; }
  h1 { font-size: 1.4rem; margin: 0 0 .25rem; }
  p.sub { color: var(--muted); margin: 0 0 1.5rem; line-height: 1.5; }
  form { display: flex; gap: .5rem; margin-bottom: .6rem; }
  input[type=text] { flex: 1; padding: .6rem .7rem; border: 1px solid var(--line); border-radius: 8px; font-size: 1rem; }
  button { padding: .6rem 1.15rem; border: 0; border-radius: 8px; background: var(--accent); color: #fff; font-size: 1rem; cursor: pointer; }
  button:disabled { opacity: .6; cursor: default; }
  label.org { color: var(--muted); font-size: .9rem; display: flex; align-items: center; gap: .45rem; margin-bottom: 1.5rem; }
  .card { border: 1px solid var(--line); border-radius: 10px; padding: .7rem .95rem; margin: .5rem 0; }
  .outcome { font-weight: 600; }
  .pr_opened { color: var(--ok); } .no_change { color: var(--muted); } .exception { color: var(--err); }
  .repo { font-family: ui-monospace, SFMono-Regular, monospace; font-size: .92rem; }
  a { color: var(--accent); }
  h3 { margin: 1.6rem 0 .5rem; font-size: 1rem; }
  .muted { color: var(--muted); }
  .detail { color: var(--warn); font-size: .88rem; margin-top: .25rem; }
</style>
</head>
<body>
  <h1>Agentic CI/CD — Orchestrator</h1>
  <p class="sub">Paste a GitHub repository URL. It is classified (.NET Core or .NET Framework) and routed to the matching CI agent, which opens a pull request adding the pipeline. Repos outside the supported stacks go to the exception list — nothing is silently dropped.</p>

  <form id="f">
    <input id="url" type="text" placeholder="https://github.com/owner/repo" autofocus required />
    <button id="go" type="submit">Run</button>
  </form>
  <label class="org"><input id="org" type="checkbox" /> treat the value as a GitHub organization (process every repo)</label>

  <div id="out"></div>

<script>
const form = document.getElementById('f');
const out = document.getElementById('out');
const go = document.getElementById('go');

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const val = document.getElementById('url').value.trim();
  if (!val) return;
  const input = document.getElementById('org').checked ? { org: val } : { repo_url: val };
  go.disabled = true; out.innerHTML = '<p class="muted">Running…</p>';
  try {
    const res = await fetch('/run', {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ input })
    });
    const data = await res.json();
    render(data.result || data);
  } catch (err) {
    out.innerHTML = '<p class="exception">Request failed: ' + esc(err) + '</p>';
  } finally { go.disabled = false; }
});

function name(repo) { return esc((repo && (repo.owner + '/' + repo.name)) || '?'); }

function render(report) {
  const results = report.results || [];
  const exceptions = report.exceptions || [];
  let html = '<h3>Results <span class="muted">(' + results.length + ')</span></h3>';
  if (!results.length) html += '<p class="muted">None.</p>';
  for (const r of results) {
    const pr = r.pull_request_url ? ' &middot; <a href="' + esc(r.pull_request_url) + '" target="_blank" rel="noopener">pull request</a>' : '';
    html += '<div class="card"><span class="repo">' + name(r.repo) + '</span> — '
          + '<span class="outcome ' + esc(r.outcome) + '">' + esc((r.outcome || '').replace('_', ' ')) + '</span>' + pr + '</div>';
  }
  html += '<h3>Exceptions <span class="muted">(' + exceptions.length + ')</span></h3>';
  if (!exceptions.length) html += '<p class="muted">None.</p>';
  for (const x of exceptions) {
    html += '<div class="card"><span class="repo">' + name(x.repo) + '</span> — '
          + '<span class="exception">' + esc(x.stage) + ': ' + esc(x.reason) + '</span>'
          + (x.detail ? '<div class="detail">' + esc(x.detail) + '</div>' : '') + '</div>';
  }
  out.innerHTML = html;
}

function esc(s) { return (s == null ? '' : String(s)).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c])); }
</script>
</body>
</html>
"""
