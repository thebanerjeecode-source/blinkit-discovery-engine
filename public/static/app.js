document.addEventListener('DOMContentLoaded', () => {
  fetchMetrics();
  fetchHypotheses();
  loadEvidence('all');

  const form = document.getElementById('researchQueryForm');
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const query = document.getElementById('queryInput').value.trim();
    if (query) {
      runResearchQuery(query);
    }
  });
});

async function fetchMetrics() {
  try {
    const res = await fetch('/api/v1/metrics');
    if (res.ok) {
      const data = await res.json();
      document.getElementById('metricRawCount').textContent = data.total_raw_scraped.toLocaleString();
      document.getElementById('metricCleanCount').textContent = data.total_cleaned_chunks.toLocaleString();
      
      const plats = Object.keys(data.platform_breakdown).map(p => p.replace('_', ' ').toUpperCase());
      if (plats.length > 0) {
        document.getElementById('metricPlatforms').textContent = plats.join(' • ');
      }
    }
  } catch (err) {
    console.error('Error fetching metrics:', err);
  }
}

async function fetchHypotheses() {
  try {
    const res = await fetch('/api/v1/hypotheses');
    if (res.ok) {
      const hypotheses = await res.json();
      renderHypotheses(hypotheses);
    }
  } catch (err) {
    console.error('Error fetching hypotheses:', err);
  }
}

function setPresetQuery(queryText) {
  document.getElementById('queryInput').value = queryText;
  runResearchQuery(queryText);
}

async function runResearchQuery(query) {
  const loadingState = document.getElementById('loadingState');
  const resultsWorkspace = document.getElementById('resultsWorkspace');
  const btnSubmit = document.getElementById('btnSubmitQuery');

  loadingState.classList.remove('hidden');
  resultsWorkspace.style.opacity = '0.5';
  btnSubmit.disabled = true;

  try {
    const res = await fetch('/api/v1/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: query, top_k: 15 })
    });

    if (!res.ok) {
      throw new Error(`API Error: ${res.statusText}`);
    }

    const data = await res.json();
    renderQueryResults(data);
  } catch (err) {
    alert(`Failed to run research query: ${err.message}`);
  } finally {
    loadingState.classList.add('hidden');
    resultsWorkspace.style.opacity = '1';
    btnSubmit.disabled = false;
  }
}

function renderQueryResults(data) {
  // Confidence Box
  document.getElementById('badgeConfidence').textContent = `${data.confidence_level} CONFIDENCE`;
  document.getElementById('textRationale').textContent = data.confidence_rationale;

  // Executive Summary
  document.getElementById('textExecSummary').textContent = data.executive_summary;

  // Render 4 Core Insights with Verbatim Evidence attachments!
  const insights = data.synthesized_insights || {};

  renderInsightBlock('insightRepeat', 'quotesRepeat', insights.why_repeat_purchases);
  renderInsightBlock('insightBarriers', 'quotesBarriers', insights.barriers_to_exploration);
  renderInsightBlock('insightHabits', 'quotesHabits', insights.role_of_habits);
  renderInsightBlock('insightNeeds', 'quotesNeeds', insights.unmet_needs);

  // Render Top 10 Growth User Hypotheses
  if (data.growth_hypotheses && data.growth_hypotheses.length > 0) {
    renderHypotheses(data.growth_hypotheses);
  }

  // Themes
  const themesContainer = document.getElementById('themesContainer');
  themesContainer.innerHTML = '';
  (data.identified_themes || []).forEach(theme => {
    const themeEl = document.createElement('div');
    themeEl.className = 'theme-chip-item';
    themeEl.innerHTML = `
      <div class="theme-header">
        <strong>${theme.theme_name}</strong>
        <span class="doc-count">${theme.document_count} quotes</span>
      </div>
      <p class="sample-quote">"${theme.sample_quotes[0] || ''}"</p>
    `;
    themesContainer.appendChild(themeEl);
  });

  // Contradictions
  const contradictionsContainer = document.getElementById('contradictionsContainer');
  contradictionsContainer.innerHTML = '';
  const contradictions = data.cross_platform_contradictions || [];
  if (contradictions.length === 0) {
    contradictionsContainer.innerHTML = '<p class="text-muted">No major platform contradictions detected for this query.</p>';
  } else {
    contradictions.forEach(c => {
      const cEl = document.createElement('div');
      cEl.className = 'contradiction-item';
      cEl.innerHTML = `
        <h5>Topic: ${c.topic}</h5>
        <div class="plat-views">
          <div class="plat-a"><strong>${c.platform_a}</strong></div>
          <div class="plat-b"><strong>${c.platform_b}</strong></div>
        </div>
      `;
      contradictionsContainer.appendChild(cEl);
    });
  }

  // Audit Scores
  if (data.audit) {
    document.getElementById('auditTraceability').textContent = `${data.audit.traceability.traceability_score_pct}%`;
    document.getElementById('auditHallucination').textContent = `${data.audit.hallucination_guard.hallucination_rate_pct}%`;
  }

  // Ground-Truth Citations
  const citationsList = document.getElementById('citationsList');
  citationsList.innerHTML = '';
  (data.evidence_citations || []).forEach(cite => {
    const citeEl = document.createElement('div');
    citeEl.className = 'citation-item';
    citeEl.innerHTML = `
      <div class="cite-header">
        <span class="item-platform ${cite.source_platform}">${cite.source_platform.replace('_', ' ')}</span>
        <span class="rating">★ ${cite.rating || 'N/A'}</span>
      </div>
      <p class="quote-text">"${cite.quote}"</p>
    `;
    citationsList.appendChild(citeEl);
  });
}

function renderHypotheses(hypotheses) {
  const grid = document.getElementById('hypothesesGrid');
  if (!grid) return;
  grid.innerHTML = '';

  if (!hypotheses || hypotheses.length === 0) {
    grid.innerHTML = '<p style="color:#8b949e;">No hypotheses generated.</p>';
    return;
  }

  hypotheses.forEach(h => {
    const card = document.createElement('div');
    card.className = 'hypothesis-card-item';
    
    let quotesHtml = '';
    (h.supporting_quotes || []).forEach(q => {
      const plat = (q.platform || 'play_store').replace('_', ' ').toUpperCase();
      quotesHtml += `<li style="margin-bottom:4px;"><span class="item-platform ${q.platform}" style="font-size:0.65rem; padding:1px 6px; margin-right:4px;">${plat}</span> "${q.quote}"</li>`;
    });

    card.innerHTML = `
      <div class="hypo-header">
        <span class="hypo-badge">${h.id}</span>
        <span class="hypo-title">${h.title}</span>
      </div>
      <div style="margin-bottom:8px;"><span style="background:rgba(163,113,247,0.15); color:#a371f7; font-size:0.75rem; padding:2px 8px; border-radius:12px; font-weight:600;">👤 User Segment: ${h.user_segment}</span></div>
      <p class="hypo-statement"><b>🧠 User Belief & Behavior:</b> ${h.user_belief_and_behavior}</p>
      <p class="hypo-statement" style="color:#f85149;"><b>⚠️ Root Cause Friction:</b> ${h.root_cause_friction}</p>
      <div class="hypo-metric"><b>💡 PM Validation Opportunity:</b> 🎯 ${h.validation_opportunity}</div>
      <div class="hypo-quotes">
        <strong>🗣️ Supporting Verbatim Customer Quotes:</strong>
        <ul style="padding-left:16px; margin-top:4px; font-size:0.85rem; color:#8b949e;">
          ${quotesHtml}
        </ul>
      </div>
    `;
    grid.appendChild(card);
  });
}

function renderInsightBlock(textId, quotesId, insightObj) {
  const textEl = document.getElementById(textId);
  const quotesEl = document.getElementById(quotesId);
  
  if (!insightObj) return;

  if (typeof insightObj === 'string') {
    textEl.textContent = insightObj;
    quotesEl.innerHTML = '';
    return;
  }

  textEl.textContent = insightObj.summary || '';
  quotesEl.innerHTML = '';

  const quotes = insightObj.quotes || [];
  if (quotes.length > 0) {
    let html = '<div style="margin-top:12px; padding-top:10px; border-top:1px solid #30363d;">';
    html += '<strong style="color:#f7c600; font-size:0.8rem; text-transform:uppercase; letter-spacing:0.5px;">🗣️ Verbatim Customer Evidence:</strong><ul style="padding-left:16px; margin-top:6px; font-size:0.85rem; color:#8b949e;">';
    quotes.forEach(q => {
      const platName = (q.platform || 'play_store').replace('_', ' ').toUpperCase();
      html += `<li style="margin-bottom:6px;"><span class="item-platform ${q.platform}" style="font-size:0.7rem; padding:1px 6px; margin-right:4px;">${platName}</span> "${q.quote}"</li>`;
    });
    html += '</ul></div>';
    quotesEl.innerHTML = html;
  }
}

async function filterEvidence(platform, btnEl) {
  document.querySelectorAll('.explorer-controls .filter-btn').forEach(b => b.classList.remove('active'));
  if (btnEl) btnEl.classList.add('active');

  loadEvidence(platform);
}

async function loadEvidence(platform) {
  const grid = document.getElementById('evidenceGrid');
  grid.innerHTML = '<p class="loading-text">Loading evidence...</p>';

  try {
    const res = await fetch(`/api/v1/evidence?platform=${platform}`);
    if (!res.ok) throw new Error('Could not load evidence');

    const data = await res.json();
    grid.innerHTML = '';

    (data.items || []).forEach(item => {
      const card = document.createElement('div');
      card.className = 'evidence-item-card';
      card.innerHTML = `
        <span class="item-platform ${item.source_platform}">${item.source_platform.replace('_', ' ')}</span>
        <span style="float:right; font-size:0.8rem; color:#8b949e;">★ ${item.rating || 'N/A'}</span>
        <p class="item-text">"${item.cleaned_text}"</p>
        <small style="color:#8b949e; font-size:0.75rem;">${item.author_anonymized}</small>
      `;
      grid.appendChild(card);
    });
  } catch (err) {
    grid.innerHTML = `<p style="color:#f85149;">Error: ${err.message}</p>`;
  }
}
