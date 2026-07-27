(async function () {
  'use strict';

  const VOTO_LABEL = { favor: 'Sim', contra: 'Não', nao_votou: 'Não votou', licenciado: 'Licenciado', nao_aplicavel: '—' };

  let presencaData = null;
  let manifestacoesData = null;

  async function loadData() {
    const [presencaRes, manifestacoesRes] = await Promise.all([
      fetch('data/presenca_votacao.json'),
      fetch('data/manifestacoes.json'),
    ]);
    presencaData = await presencaRes.json();
    manifestacoesData = await manifestacoesRes.json();
  }

  // ---------- Relatores (Seção 2) ----------
  function renderRelatores() {
    const container = document.getElementById('relatoresGrid');
    const relatores = presencaData.deputados.filter((d) => d.relator);
    container.innerHTML = relatores
      .map((dep) => {
        const manifs = manifestacoesData[dep.slug] || [];
        const parecer = manifs.find((m) => m.tema.startsWith('Parecer'));
        const citacao = parecer ? parecer.citacao : '';
        return `
        <div class="relator-card">
          <p class="relator-card__name">Dep. ${dep.nome} (${dep.partido})</p>
          <p class="relator-card__role">${dep.relator} — favorável ao projeto</p>
          <p class="relator-card__quote">“${citacao}”</p>
        </div>`;
      })
      .join('');
  }

  // ---------- Gráfico por partido (Seção 3) ----------
  let chartState = { turno: 'turno1', mode: 'absoluto' };

  function renderChart() {
    const container = document.getElementById('partyChart');
    const turno = chartState.turno;
    const partidosOrig = presencaData.agregados.partidos;
    const maxTotal = Math.max(...partidosOrig.map((p) => p[turno].total), 1);

    const partidos = [...partidosOrig].sort((a, b) => {
      const ta = a[turno];
      const tb = b[turno];
      const grupoA = ta.contra > ta.favor ? 1 : 0;
      const grupoB = tb.contra > tb.favor ? 1 : 0;
      if (grupoA !== grupoB) return grupoA - grupoB;
      return tb.total - ta.total || a.partido.localeCompare(b.partido);
    });

    container.innerHTML = partidos
      .map((p) => {
        const t = p[turno];
        const favorW = chartState.mode === 'absoluto'
          ? (t.favor / maxTotal) * 100
          : t.favor_pct;
        const contraW = chartState.mode === 'absoluto'
          ? (t.contra / maxTotal) * 100
          : t.contra_pct;
        const totalLabel = chartState.mode === 'absoluto'
          ? `${t.favor}×${t.contra}`
          : `${t.favor_pct}%`;
        return `
        <div class="party-row">
          <span class="party-row__name">${p.partido}</span>
          <span class="party-row__bar">
            <span class="party-row__seg party-row__seg--favor" style="width:${favorW}%"></span>
            <span class="party-row__seg party-row__seg--contra" style="width:${contraW}%"></span>
          </span>
          <span class="party-row__total">${totalLabel}</span>
        </div>`;
      })
      .join('');
  }

  function setupChartControls() {
    document.querySelectorAll('.chart-tab').forEach((btn) => {
      btn.addEventListener('click', () => {
        document.querySelectorAll('.chart-tab').forEach((b) => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        chartState.turno = btn.dataset.turno;
        renderChart();
      });
    });
    const modeToggle = document.getElementById('chartModeToggle');
    modeToggle.addEventListener('click', () => {
      chartState.mode = chartState.mode === 'absoluto' ? 'percentual' : 'absoluto';
      modeToggle.textContent = chartState.mode === 'absoluto' ? 'Ver em %' : 'Ver absoluto';
      renderChart();
    });
  }

  // ---------- Cards dos deputados (Seção 4) ----------
  function votoPrincipal(dep) {
    return dep.licenciado ? 'licenciado' : dep.voto_turno1_normalizado;
  }

  function ringColorVar(votoKey) {
    if (votoKey === 'favor') return 'var(--color-favor)';
    if (votoKey === 'contra') return 'var(--color-contra)';
    return 'var(--color-neutro)';
  }

  function renderDeputados() {
    const container = document.getElementById('deputadosContainer');
    const porPartido = {};
    presencaData.deputados.forEach((dep) => {
      (porPartido[dep.partido] = porPartido[dep.partido] || []).push(dep);
    });
    const partidosOrdenados = Object.keys(porPartido).sort((a, b) => a.localeCompare(b));

    container.innerHTML = partidosOrdenados
      .map((partido) => {
        const deps = porPartido[partido];
        const cards = deps
          .map((dep) => {
            const voto = votoPrincipal(dep);
            const temManifestacao = (manifestacoesData[dep.slug] || []).length > 0;
            const badges = [];
            if (dep.licenciado) badges.push('<span class="badge badge--neutro">Licenciado</span>');
            else if (voto === 'favor') badges.push('<span class="badge badge--favor">Favorável</span>');
            else if (voto === 'contra') badges.push('<span class="badge badge--contra">Contrário</span>');
            if (dep.relator) badges.push(`<span class="badge badge--relator">${dep.relator}</span>`);
            if (temManifestacao) badges.push('<span class="badge badge--quote">Fala em Plenário</span>');

            let nota = '';
            if (dep.licenciado) nota = dep.licenca_motivo;
            else if (dep.observacao) nota = dep.observacao;

            return `
            <div class="deputado-card" tabindex="0" role="button"
                 data-slug="${dep.slug}"
                 aria-label="Ver detalhes de ${dep.nome}">
              <div class="deputado-card__photo-wrap" style="--ring-color:${ringColorVar(voto)}">
                <img class="deputado-card__photo" src="${dep.foto}" alt="${dep.nome}" loading="lazy" />
              </div>
              <p class="deputado-card__name">${dep.nome}</p>
              <p class="deputado-card__party">${dep.partido}</p>
              <div>${badges.join('')}</div>
              ${nota ? `<p class="deputado-card__note">${nota}</p>` : ''}
            </div>`;
          })
          .join('');

        return `
        <div class="party-group">
          <h3 class="party-group__title">${partido} <span style="font-weight:400">(${deps.length})</span></h3>
          <div class="deputados-grid">${cards}</div>
        </div>`;
      })
      .join('');

    container.querySelectorAll('.deputado-card').forEach((card) => {
      card.addEventListener('click', () => openModal(card.dataset.slug));
      card.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' || e.key === ' ') openModal(card.dataset.slug);
      });
    });
  }

  // ---------- Modal ----------
  function openModal(slug) {
    const dep = presencaData.deputados.find((d) => d.slug === slug);
    if (!dep) return;
    const voto = votoPrincipal(dep);

    document.getElementById('modalPhoto').src = dep.foto;
    document.getElementById('modalPhoto').alt = dep.nome;
    document.getElementById('modalName').textContent = dep.nome;
    document.getElementById('modalParty').textContent = dep.partido;
    document.getElementById('modalBadge').innerHTML = dep.relator
      ? `<span class="badge badge--relator">${dep.relator}</span>`
      : '';

    document.getElementById('modalVotes').innerHTML = `
      <div class="modal__vote-item"><strong>1º Turno</strong>${VOTO_LABEL[dep.voto_turno1_normalizado] || dep.voto_turno1}</div>
      <div class="modal__vote-item"><strong>2º Turno</strong>${VOTO_LABEL[dep.voto_turno2_normalizado] || dep.voto_turno2}</div>
    `;

    const obsEl = document.getElementById('modalObservacao');
    const nota = dep.licenciado ? dep.licenca_motivo : dep.observacao;
    obsEl.textContent = nota || '';
    obsEl.classList.toggle('hidden', !nota);

    const manifs = manifestacoesData[dep.slug] || [];
    document.getElementById('modalCitacoes').innerHTML = manifs.length
      ? manifs
          .map(
            (m) => `
        <div class="modal__citacao">
          <p class="modal__citacao-tema">${m.tema}</p>
          <p class="modal__citacao-texto">“${m.citacao}”</p>
          <p class="modal__citacao-sessao">${m.sessao.replace(/\s*\([^)]*\)\s*$/, '')}</p>
        </div>`
          )
          .join('')
      : '<p style="color:var(--color-ink-soft);font-size:0.85rem;">Sem manifestação registrada em plenário.</p>';

    document.querySelector('.modal').style.setProperty('--modal-ring', ringColorVar(voto));

    const overlay = document.getElementById('modalOverlay');
    overlay.classList.add('is-open');
    document.body.style.overflow = 'hidden';
  }

  function closeModal() {
    document.getElementById('modalOverlay').classList.remove('is-open');
    document.body.style.overflow = '';
  }

  function setupModal() {
    document.getElementById('modalClose').addEventListener('click', closeModal);
    document.getElementById('modalOverlay').addEventListener('click', (e) => {
      if (e.target.id === 'modalOverlay') closeModal();
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') closeModal();
    });
  }

  // ---------- Navegação: scroll-spy, smooth scroll, hambúrguer ----------
  function setupNav() {
    const toggle = document.getElementById('navToggle');
    const nav = document.getElementById('siteNav');
    toggle.addEventListener('click', () => {
      const isOpen = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', String(isOpen));
    });
    nav.querySelectorAll('a').forEach((a) => {
      a.addEventListener('click', () => {
        nav.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
      });
    });

    const links = Array.from(document.querySelectorAll('[data-nav]'));
    const sections = links
      .map((l) => document.querySelector(l.getAttribute('href')))
      .filter(Boolean);

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const id = `#${entry.target.id}`;
            links.forEach((l) => l.classList.toggle('is-active', l.getAttribute('href') === id));
          }
        });
      },
      { rootMargin: '-40% 0px -55% 0px', threshold: 0 }
    );
    sections.forEach((s) => observer.observe(s));
  }

  // ---------- Init ----------
  async function init() {
    setupNav();
    setupModal();
    setupChartControls();
    await loadData();
    renderRelatores();
    renderChart();
    renderDeputados();
  }

  init();
})();
