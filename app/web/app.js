const form = document.getElementById("pipeline-form");
const statusEl = document.getElementById("status");
const submitBtn = document.getElementById("submit-btn");

const summaryCard = document.getElementById("summary-card");
const marketCard = document.getElementById("market-card");
const productCard = document.getElementById("product-card");
const marketingCard = document.getElementById("marketing-card");
const analyticsCard = document.getElementById("analytics-card");
const financeCard = document.getElementById("finance-card");

const summaryContent = document.getElementById("summary-content");
const marketContent = document.getElementById("market-content");
const productContent = document.getElementById("product-content");
const marketingContent = document.getElementById("marketing-content");
const analyticsContent = document.getElementById("analytics-content");
const financeContent = document.getElementById("finance-content");

const historyContent = document.getElementById("history-content");
const configContent = document.getElementById("config-content");

function money(value) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(value);
}

function pct(value) {
  return `${(value * 100).toFixed(1)}%`;
}

function showCards() {
  [summaryCard, marketCard, productCard, marketingCard, analyticsCard, financeCard].forEach((el) => el.classList.remove("hidden"));
}

function bullets(items) {
  return `<ul>${items.map((item) => `<li>${item}</li>`).join("")}</ul>`;
}

function renderSummary(data) {
  const s = data.executive_summary;
  summaryContent.innerHTML = `
    <p><strong>Generated:</strong> ${new Date(data.created_at).toLocaleString()}</p>
    <p><strong>Top Problem in This Topic:</strong> ${s.top_problem}</p>
    <p><strong>Recommended Direction:</strong> ${s.product_pitch}</p>
    <p><strong>Go-to-Market Direction:</strong> ${s.go_to_market}</p>
    <p><strong>Data Note:</strong> ${s.data_quality_note}</p>
    <h3>Next 7 Days</h3>
    ${bullets(s.next_7_day_actions)}
    <h3>Key Risks</h3>
    ${bullets(s.key_risks)}
  `;
}

function renderMarket(data) {
  const validation = data.market_research.validation_status.replaceAll("_", " ");
  const rows = data.market_research.signals.map((s) => `
    <tr>
      <td>${s.problem}</td>
      <td>${(s.demand_score * 100).toFixed(0)}%</td>
      <td>${s.mentions}</td>
      <td>${s.source}</td>
    </tr>
  `).join("");
  const quotes = (data.market_research.evidence_quotes || []).map((q) => `
    <li>
      "${q.quote}"<br>
      <small>${q.source}${q.url ? ` - <a href="${q.url}" target="_blank" rel="noreferrer">source</a>` : ""}</small>
    </li>
  `).join("");
  marketContent.innerHTML = `
    <p><strong>Recommended Problem:</strong> ${data.market_research.recommended_problem}</p>
    <p><strong>Validation Status:</strong> ${validation}</p>
    <p><strong>Confidence:</strong> ${(data.market_research.confidence * 100).toFixed(0)}% | <strong>TAM Hint:</strong> ${money(data.market_research.tam_hint_usd)}</p>
    <p><strong>Sources Used:</strong> ${data.market_research.sources_used.join(", ") || "none"} | <strong>Signals:</strong> ${data.market_research.real_signal_count}</p>
    <table>
      <thead><tr><th>Signal</th><th>Demand</th><th>Mentions</th><th>Source</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>
    <h3>Real User Evidence</h3>
    ${quotes ? `<ul>${quotes}</ul>` : "<p>No reliable quotes found for this query yet.</p>"}
  `;
}

function renderProduct(data) {
  const product = data.product;
  productContent.innerHTML = `
    <p><strong>Suggested Offer Name:</strong> ${product.product_name}</p>
    <p><strong>Ideal Customer Profile:</strong> ${product.ideal_customer_profile}</p>
    <p><strong>Positioning:</strong> ${product.one_liner}</p>
    <h3>Recommended Features</h3>
    ${bullets(product.features)}
    <h3>Suggested Pricing</h3>
    <p>Starter ${money(product.pricing_tiers.starter)} | Growth ${money(product.pricing_tiers.growth)} | Scale ${money(product.pricing_tiers.scale)}</p>
  `;
}

function renderMarketing(data) {
  const rows = data.marketing.initial_campaigns.map((c) => `
    <tr><td>${c.channel}</td><td>${c.campaign_name}</td><td>${money(c.daily_budget_usd)}</td></tr>
  `).join("");
  marketingContent.innerHTML = `
    <p><strong>Channels:</strong> ${data.marketing.channels.join(", ")}</p>
    <h3>Budget Split</h3>
    <p>Google ${money(data.marketing.budget_split.google)} | LinkedIn ${money(data.marketing.budget_split.linkedin)} | Meta ${money(data.marketing.budget_split.meta)}</p>
    <h3>Ad Angles</h3>
    ${bullets(data.marketing.ad_creatives)}
    <h3>Initial Campaigns</h3>
    <table>
      <thead><tr><th>Channel</th><th>Name</th><th>Daily Budget</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>
  `;
}

function renderAnalytics(data) {
  const f = data.analytics.funnel_metrics;
  const b = data.analytics.benchmark_used;
  analyticsContent.innerHTML = `
    <div class="metric-grid">
      <div class="metric"><span>Spend</span><strong>${money(f.ad_spend_usd)}</strong></div>
      <div class="metric"><span>Clicks</span><strong>${Math.round(f.clicks)}</strong></div>
      <div class="metric"><span>Signups</span><strong>${Math.round(f.signups)}</strong></div>
      <div class="metric"><span>Paid</span><strong>${Math.round(f.paid_conversions)}</strong></div>
      <div class="metric"><span>Signup Rate</span><strong>${pct(f.signup_rate)}</strong></div>
      <div class="metric"><span>Paid Rate</span><strong>${pct(f.paid_rate)}</strong></div>
    </div>
    <h3>Bottlenecks</h3>
    ${bullets(data.analytics.bottlenecks)}
    <h3>Benchmark Assumptions Used</h3>
    <p>CPC ${money(b.cpc_usd)} | Signup ${pct(b.signup_rate)} | Paid ${pct(b.paid_rate)}</p>
    <h3>Recommendations</h3>
    ${bullets(data.analytics.recommendations)}
  `;
}

function renderFinance(data) {
  const head = data.finance.monthly_projection.slice(0, 6).map((row) => `
    <tr>
      <td>${row.month}</td>
      <td>${money(row.mrr_usd)}</td>
      <td>${money(row.opex_usd)}</td>
      <td>${money(row.profit_usd)}</td>
    </tr>
  `).join("");
  const breakEven = data.finance.break_even_month > 0 ? data.finance.break_even_month : "Not reached in 12 months";
  financeContent.innerHTML = `
    <p><strong>Break-even:</strong> ${breakEven} | <strong>Runway:</strong> ${data.finance.runway_months} months</p>
    <table>
      <thead><tr><th>Month</th><th>MRR</th><th>OPEX</th><th>Profit</th></tr></thead>
      <tbody>${head}</tbody>
    </table>
  `;
}

async function loadHistory() {
  try {
    const res = await fetch("/pipeline/runs?limit=8");
    if (!res.ok) throw new Error("Failed to load runs.");
    const runs = await res.json();
    if (!runs.length) {
      historyContent.textContent = "No runs yet.";
      return;
    }
    historyContent.innerHTML = `
      <table>
        <thead><tr><th>ID</th><th>Topic</th><th>Budget</th><th>When</th></tr></thead>
        <tbody>
          ${runs.map((r) => `
            <tr>
              <td>#${r.run_id}</td>
              <td>${r.topic}</td>
              <td>${money(r.budget_usd)}</td>
              <td>${new Date(r.created_at).toLocaleString()}</td>
            </tr>
          `).join("")}
        </tbody>
      </table>
    `;
  } catch (error) {
    historyContent.textContent = error.message;
  }
}

async function loadConfig() {
  try {
    const res = await fetch("/config/requirements");
    if (!res.ok) throw new Error("Failed to load config requirements.");
    const config = await res.json();
    const optional = config.optional_credentials.map((item) => `
      <li><strong>${item.name}</strong> (${item.cost}) - ${item.use_case}</li>
    `).join("");
    const components = config.analysis_components.map((item) => `
      <li>${item}</li>
    `).join("");
    configContent.innerHTML = `
      <p><strong>Current free sources:</strong> ${config.free_data_sources_in_use.join(", ")}</p>
      <p><strong>How insights are generated:</strong></p>
      <ul>${components}</ul>
      <p><strong>Credentials required:</strong> none</p>
      <p><strong>Optional GenAI enhancers:</strong></p>
      <ul>${optional}</ul>
    `;
  } catch (error) {
    configContent.textContent = error.message;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  statusEl.textContent = "Running full pipeline...";
  submitBtn.disabled = true;

  const payload = {
    topic: document.getElementById("topic").value.trim(),
    budget_usd: Number(document.getElementById("budget_usd").value),
    target_region: document.getElementById("target_region").value.trim() || "US",
    use_llm: document.getElementById("use_llm").checked,
  };

  try {
    const response = await fetch("/pipeline/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      const errBody = await response.text();
      throw new Error(`Pipeline failed (${response.status}): ${errBody}`);
    }
    const result = await response.json();
    renderSummary(result);
    renderMarket(result);
    renderProduct(result);
    renderMarketing(result);
    renderAnalytics(result);
    renderFinance(result);
    showCards();
    statusEl.textContent = "Completed. Insights are ready below.";
    await loadHistory();
  } catch (error) {
    statusEl.textContent = error.message;
  } finally {
    submitBtn.disabled = false;
  }
});

loadHistory();
loadConfig();
