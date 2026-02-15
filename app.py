"""
SEO & Speed Analyzer
Aplicativo Streamlit para auditoria de SEO On-Page e Performance de sites e blogs.
"""

import streamlit as st
from analyzers.seo_analyzer import fetch_page, analyze_seo
from analyzers.speed_analyzer import analyze_speed


# ══════════════════════════════════════════════════════════════════════
# Configuração da Página
# ══════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="SEO & Speed Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ══════════════════════════════════════════════════════════════════════
# CSS Customizado
# ══════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
    /* ── Root Variables ─────────────────────────────── */
    :root {
        --gradient-start: #667eea;
        --gradient-end: #764ba2;
        --success: #00c853;
        --warning: #ff9100;
        --danger: #ff1744;
        --info: #2979ff;
        --bg-card: rgba(255, 255, 255, 0.05);
        --border-subtle: rgba(255, 255, 255, 0.08);
    }

    /* ── Global ─────────────────────────────────────── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* ── Hero Header ────────────────────────────────── */
    .hero-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 1.5rem;
        text-align: center;
        box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
    }
    .hero-header h1 {
        color: white;
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin: 0;
    }
    .hero-header p {
        color: rgba(255, 255, 255, 0.85);
        font-size: 1.05rem;
        margin-top: 0.5rem;
    }

    /* ── Score Circle ───────────────────────────────── */
    .score-container {
        text-align: center;
        padding: 2rem 1rem;
    }
    .score-circle {
        width: 160px;
        height: 160px;
        border-radius: 50%;
        display: inline-flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 3rem;
        color: white;
        box-shadow: 0 8px 32px rgba(0,0,0,0.3);
        position: relative;
    }
    .score-circle .label {
        font-size: 0.75rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-top: 0.2rem;
    }
    .score-good { background: linear-gradient(135deg, #00c853, #00e676); }
    .score-avg  { background: linear-gradient(135deg, #ff9100, #ffab40); }
    .score-bad  { background: linear-gradient(135deg, #ff1744, #ff5252); }

    /* ── Metric Card ────────────────────────────────── */
    .metric-card {
        background: linear-gradient(145deg, rgba(255,255,255,0.06), rgba(255,255,255,0.02));
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 1.4rem 1.2rem;
        text-align: center;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 30px rgba(0,0,0,0.25);
    }
    .metric-card .metric-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: rgba(255,255,255,0.55);
        margin-bottom: 0.5rem;
    }
    .metric-card .metric-value {
        font-size: 1.7rem;
        font-weight: 700;
        color: white;
    }
    .metric-card .metric-status {
        font-size: 0.72rem;
        font-weight: 500;
        padding: 3px 10px;
        border-radius: 20px;
        display: inline-block;
        margin-top: 0.6rem;
    }
    .status-good { background: rgba(0,200,83,0.2); color: #69f0ae; }
    .status-avg  { background: rgba(255,145,0,0.2); color: #ffab40; }
    .status-bad  { background: rgba(255,23,68,0.2); color: #ff5252; }

    /* ── Issue Card ─────────────────────────────────── */
    .issue-card {
        background: rgba(255,255,255,0.04);
        border-left: 4px solid;
        border-radius: 0 10px 10px 0;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
    }
    .issue-critical { border-left-color: #ff1744; }
    .issue-warning  { border-left-color: #ff9100; }
    .issue-info     { border-left-color: #2979ff; }

    .issue-card .issue-title {
        font-weight: 600;
        font-size: 0.95rem;
        margin-bottom: 0.4rem;
    }
    .issue-card .issue-detail {
        font-size: 0.85rem;
        color: rgba(255,255,255,0.6);
        margin-bottom: 0.3rem;
    }
    .issue-card .issue-tip {
        font-size: 0.82rem;
        color: rgba(102, 126, 234, 0.9);
        font-style: italic;
    }

    /* ── Insight Card ───────────────────────────────── */
    .insight-card {
        background: linear-gradient(135deg, rgba(102,126,234,0.15), rgba(118,75,162,0.1));
        border: 1px solid rgba(102,126,234,0.2);
        border-radius: 12px;
        padding: 1.2rem;
        margin-bottom: 0.8rem;
    }
    .insight-card .insight-icon {
        font-size: 1.5rem;
        margin-bottom: 0.4rem;
    }
    .insight-card .insight-text {
        font-size: 0.88rem;
        color: rgba(255,255,255,0.75);
        line-height: 1.5;
    }

    /* ── Opportunity Row ────────────────────────────── */
    .opp-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: rgba(255,255,255,0.03);
        border-radius: 8px;
        padding: 0.8rem 1rem;
        margin-bottom: 0.5rem;
        border: 1px solid rgba(255,255,255,0.05);
    }
    .opp-title {
        font-size: 0.88rem;
        font-weight: 500;
    }
    .opp-savings {
        font-size: 0.82rem;
        font-weight: 600;
        color: #ff9100;
        white-space: nowrap;
    }

    /* ── Progress Bar Override ──────────────────────── */
    .stProgress > div > div > div {
        border-radius: 10px;
    }

    /* ── Sidebar Styling ───────────────────────────── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 100%);
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }

    /* ── Badge ──────────────────────────────────────── */
    .badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-critical { background: rgba(255,23,68,0.2); color: #ff5252; }
    .badge-warning  { background: rgba(255,145,0,0.2); color: #ffab40; }
    .badge-info     { background: rgba(41,121,255,0.2); color: #82b1ff; }

    /* ── Divider ────────────────────────────────────── */
    .custom-divider {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
        margin: 1.5rem 0;
    }

    /* ── Headings hierarchy ─────────────────────────── */
    .heading-tree {
        font-family: 'Courier New', monospace;
        font-size: 0.82rem;
        line-height: 1.7;
        color: rgba(255,255,255,0.65);
        padding: 0.5rem 1rem;
        background: rgba(0,0,0,0.2);
        border-radius: 8px;
        max-height: 300px;
        overflow-y: auto;
    }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════
# Helpers
# ══════════════════════════════════════════════════════════════════════
def score_color_class(score: int) -> str:
    if score >= 90:
        return "score-good"
    elif score >= 50:
        return "score-avg"
    return "score-bad"


def score_color_hex(score: int) -> str:
    if score >= 90:
        return "#00c853"
    elif score >= 50:
        return "#ff9100"
    return "#ff1744"


def metric_status_class(score) -> str:
    if score is None:
        return "status-avg"
    if score >= 0.9:
        return "status-good"
    elif score >= 0.5:
        return "status-avg"
    return "status-bad"


def metric_status_label(score) -> str:
    if score is None:
        return "N/A"
    if score >= 0.9:
        return "Bom"
    elif score >= 0.5:
        return "Precisa melhorar"
    return "Ruim"


def severity_emoji(sev: str) -> str:
    return {"critical": "🔴", "warning": "🟡", "info": "🔵"}.get(sev, "⚪")


def severity_badge_class(sev: str) -> str:
    return {"critical": "badge-critical", "warning": "badge-warning", "info": "badge-info"}.get(sev, "badge-info")


# ══════════════════════════════════════════════════════════════════════
# Sidebar
# ══════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## ⚙️ Configurações")
    st.markdown("---")

    device = st.radio(
        "📱 Dispositivo",
        options=["Desktop", "Mobile"],
        index=0,
        help="Escolha o tipo de dispositivo para simular na análise.",
    )

    st.markdown("---")
    st.markdown("### 🔑 API Key (Opcional)")
    api_key = st.text_input(
        "Google API Key",
        type="password",
        placeholder="AIzaSy...",
        help=(
            "Opcional, mas **recomendada**. Sem API Key, o limite é de ~1 "
            "requisição por minuto. Com a key, ~400/dia.\n\n"
            "Crie sua key gratuita em: "
            "https://developers.google.com/speed/docs/insights/v5/get-started"
        ),
    )
    if not api_key:
        st.caption("⚠️ Sem API Key — limite restrito de requisições")

    st.markdown("---")
    st.markdown("### 📖 Sobre o App")
    st.markdown(
        """
        **SEO & Speed Analyzer** é uma ferramenta completa 
        para auditar sites e blogs com foco em:

        - 🔍 **SEO On-Page** — Title, Meta Description, 
          Headings, Imagens e Conteúdo
        - ⚡ **Performance** — Integração com Google 
          PageSpeed Insights e Core Web Vitals
        - ✅ **Checklist Inteligente** — Lista apenas o 
          que precisa ser corrigido
        - 💡 **Insights Estratégicos** — Dicas práticas 
          de melhoria

        ---
        Desenvolvido com ❤️ usando **Python** + **Streamlit**
        """
    )
    st.markdown("---")
    st.caption("v1.0.0 · Fev 2026")


# ══════════════════════════════════════════════════════════════════════
# Header
# ══════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero-header">
    <h1>🔍 SEO & Speed Analyzer</h1>
    <p>Auditoria completa de SEO On-Page e Performance para blogs e sites</p>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════
# Input Area
# ══════════════════════════════════════════════════════════════════════
col_input, col_btn = st.columns([5, 1])
with col_input:
    url = st.text_input(
        "🌐 Insira a URL do site ou blog",
        placeholder="https://exemplo.com.br/meu-artigo",
        label_visibility="collapsed",
    )
with col_btn:
    analyze_btn = st.button("🚀 Analisar", use_container_width=True, type="primary")


# ══════════════════════════════════════════════════════════════════════
# Validação e Execução
# ══════════════════════════════════════════════════════════════════════
if analyze_btn:
    if not url or not url.strip():
        st.warning("⚠️ Por favor, insira uma URL válida para analisar.")
        st.stop()

    # Normaliza URL
    target_url = url.strip()
    if not target_url.startswith(("http://", "https://")):
        target_url = "https://" + target_url

    st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

    # ── Tabs ───────────────────────────────────────────────────────
    tab_seo, tab_speed = st.tabs(["📝 Conteúdo & SEO On-Page", "⚡ Performance & Core Web Vitals"])

    # ══════════════════════════════════════════════════════════════
    # TAB 1 — SEO On-Page
    # ══════════════════════════════════════════════════════════════
    with tab_seo:
        with st.spinner("🔍 Analisando SEO On-Page..."):
            page_data = fetch_page(target_url, device)

        if not page_data["success"]:
            st.error(f"❌ {page_data['error']}")
        else:
            seo_results = analyze_seo(page_data["html"])
            score = seo_results["score"]
            issues = seo_results["issues"]

            # ── Score ──────────────────────────────────
            col_score, col_summary = st.columns([1, 2])

            with col_score:
                cls = score_color_class(score)
                st.markdown(f"""
                <div class="score-container">
                    <div class="score-circle {cls}">
                        {score}
                        <span class="label">SEO Score</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col_summary:
                st.markdown("#### 📊 Resumo da Análise")

                m1, m2, m3 = st.columns(3)
                with m1:
                    st.metric("📰 Palavras", seo_results["word_count"],
                              delta="Thin Content" if seo_results["thin_content"] else "OK",
                              delta_color="inverse" if seo_results["thin_content"] else "normal")
                with m2:
                    st.metric("🖼️ Imagens", seo_results["images"]["total"],
                              delta=f"{seo_results['images']['without_alt']} sem ALT" if seo_results["images"]["without_alt"] > 0 else "Todas com ALT",
                              delta_color="inverse" if seo_results["images"]["without_alt"] > 0 else "normal")
                with m3:
                    st.metric("⚠️ Problemas", len(issues),
                              delta="Nenhum!" if len(issues) == 0 else f"{len([i for i in issues if i['severity'] == 'critical'])} críticos",
                              delta_color="normal" if len(issues) == 0 else "inverse")

                # Response time
                st.metric("⏱️ Tempo de Resposta", f"{page_data['response_time']:.2f}s")

            st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

            # ── Detalhes Técnicos ──────────────────────
            with st.expander("🔎 Detalhes Técnicos", expanded=True):
                d1, d2 = st.columns(2)

                with d1:
                    st.markdown("**Title Tag**")
                    if seo_results["title"]["exists"]:
                        st.code(seo_results["title"]["text"], language=None)
                        st.caption(f"📏 {seo_results['title']['length']} caracteres (ideal: 50-60)")
                    else:
                        st.error("Não encontrada")

                    st.markdown("**Meta Description**")
                    if seo_results["meta_description"]["exists"]:
                        st.code(seo_results["meta_description"]["text"], language=None)
                        st.caption(f"📏 {seo_results['meta_description']['length']} caracteres (ideal: 150-160)")
                    else:
                        st.error("Não encontrada")

                with d2:
                    st.markdown("**Tag H1**")
                    h1_data = seo_results["h1"]
                    if h1_data["count"] == 0:
                        st.error("Nenhum H1 encontrado")
                    elif h1_data["count"] == 1:
                        st.success(f"✅ {h1_data['texts'][0]}")
                    else:
                        st.warning(f"⚠️ {h1_data['count']} H1 encontrados (deveria ser 1)")
                        for t in h1_data["texts"]:
                            st.code(t, language=None)

                    st.markdown("**Hierarquia de Headings**")
                    h_data = seo_results["headings"]
                    tree_lines = []
                    for h2_text in h_data["h2_texts"]:
                        tree_lines.append(f"├─ H2: {h2_text}")
                    for h3_text in h_data["h3_texts"]:
                        tree_lines.append(f"│  └─ H3: {h3_text}")

                    if tree_lines:
                        tree_html = "<br>".join(tree_lines)
                        st.markdown(f'<div class="heading-tree">{tree_html}</div>', unsafe_allow_html=True)
                    else:
                        st.info("Nenhum H2/H3 encontrado")

                    st.caption(f"H2: {h_data['h2_count']} | H3: {h_data['h3_count']}")

            # ── Extras ─────────────────────────────────
            with st.expander("🔗 Meta Tags Adicionais"):
                extras = seo_results["extras"]
                ex1, ex2, ex3 = st.columns(3)
                with ex1:
                    st.markdown(f"**Canonical:** {'✅' if extras['has_canonical'] else '❌'}")
                    if extras["canonical_href"]:
                        st.caption(extras["canonical_href"])
                with ex2:
                    st.markdown(f"**Viewport:** {'✅' if seo_results['viewport'] else '❌'}")
                with ex3:
                    og_ok = extras["has_og_title"] and extras["has_og_description"] and extras["has_og_image"]
                    st.markdown(f"**Open Graph:** {'✅ Completo' if og_ok else '⚠️ Incompleto'}")

            # ── Imagens sem ALT ────────────────────────
            if seo_results["images"]["without_alt"] > 0:
                with st.expander(f"🖼️ Imagens sem ALT ({seo_results['images']['without_alt']})"):
                    for src in seo_results["images"]["missing_alt_srcs"]:
                        st.code(src, language=None)
                    if seo_results["images"]["without_alt"] > 10:
                        st.caption(f"Mostrando 10 de {seo_results['images']['without_alt']} imagens")

            st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

            # ── Checklist Dinâmico ─────────────────────
            if issues:
                st.markdown("### ✅ Checklist de Correções")
                st.caption("Apenas os itens que precisam de atenção:")

                for issue in issues:
                    emoji = severity_emoji(issue["severity"])
                    badge_cls = severity_badge_class(issue["severity"])
                    st.markdown(f"""
                    <div class="issue-card issue-{issue['severity']}">
                        <div class="issue-title">
                            {emoji} {issue['label']}
                            <span class="badge {badge_cls}">{issue['severity']}</span>
                        </div>
                        <div class="issue-detail">{issue['detail']}</div>
                        <div class="issue-tip">💡 {issue['tip']}</div>
                    </div>
                    """, unsafe_allow_html=True)

                    st.checkbox(
                        f"{issue['label']}",
                        key=f"check_{issue['id']}",
                        value=False,
                    )
            else:
                st.balloons()
                st.success("🎉 Parabéns! Nenhum problema de SEO encontrado!")

            st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

            # ── Insights Estratégicos ──────────────────
            st.markdown("### 💡 Insights Estratégicos")

            insights = []

            if seo_results["word_count"] < 600:
                insights.append({
                    "icon": "📝",
                    "text": (
                        f"**Expandir Conteúdo:** Com apenas {seo_results['word_count']} palavras, "
                        f"considere adicionar seções como FAQ, exemplos práticos ou dados estatísticos. "
                        f"Artigos com 1.000-2.000 palavras tendem a ranquear melhor no Google."
                    ),
                })

            if seo_results["headings"]["h2_count"] < 3:
                insights.append({
                    "icon": "📋",
                    "text": (
                        "**Estrutura de Headings:** Use mais subtítulos H2 para organizar o conteúdo. "
                        "Isso melhora a experiência do usuário e permite que o Google entenda "
                        "melhor a hierarquia do seu conteúdo."
                    ),
                })

            if seo_results["images"]["total"] < 3:
                insights.append({
                    "icon": "🖼️",
                    "text": (
                        "**Adicionar Imagens:** Páginas com imagens relevantes têm melhor engajamento. "
                        "Use infográficos, screenshots ou fotos originais com ALT descriptivo."
                    ),
                })

            if not seo_results["extras"]["has_og_image"]:
                insights.append({
                    "icon": "📱",
                    "text": (
                        "**Open Graph Image:** Adicione uma imagem OG para que links compartilhados "
                        "em redes sociais tenham uma prévia visual atrativa. Tamanho ideal: 1200x630px."
                    ),
                })

            if seo_results["title"]["exists"] and seo_results["meta_description"]["exists"]:
                insights.append({
                    "icon": "🎯",
                    "text": (
                        "**CTR nos Resultados:** Otimize o Title e Meta Description para "
                        "aumentar a taxa de cliques. Use números, perguntas ou power words "
                        "como 'Guia Completo', 'Definitivo', '2024'."
                    ),
                })

            if seo_results["images"]["without_alt"] > 3:
                insights.append({
                    "icon": "♿",
                    "text": (
                        "**Acessibilidade:** Muitas imagens sem ALT prejudicam a acessibilidade "
                        "e o SEO de imagens. Use descrições concisas e inclua a palavra-chave "
                        "quando natural."
                    ),
                })

            # Sempre mostrar pelo menos um insight
            if not insights:
                insights.append({
                    "icon": "🏆",
                    "text": (
                        "**Excelente trabalho!** O SEO On-Page desta página está bem otimizado. "
                        "Foque agora em link building, velocidade de carregamento e experiência "
                        "do usuário para subir ainda mais no ranking."
                    ),
                })

            for insight in insights:
                st.markdown(f"""
                <div class="insight-card">
                    <div class="insight-icon">{insight['icon']}</div>
                    <div class="insight-text">{insight['text']}</div>
                </div>
                """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════
    # TAB 2 — Performance & Core Web Vitals
    # ══════════════════════════════════════════════════════════════
    with tab_speed:
        spinner_msg = f"⚡ Consultando Google PageSpeed Insights ({device})..."
        if not api_key:
            spinner_msg += " (sem API Key — pode haver limite de requisições)"
        else:
            spinner_msg += " Isso pode levar até 60 segundos."
        with st.spinner(spinner_msg):
            speed_results = analyze_speed(target_url, device, api_key=api_key)

        if not speed_results["success"]:
            st.error(f"❌ {speed_results['error']}")
        else:
            perf_score = speed_results["performance_score"]

            # ── Performance Score ──────────────────────
            col_perf_score, col_perf_details = st.columns([1, 2])

            with col_perf_score:
                cls = score_color_class(perf_score)
                st.markdown(f"""
                <div class="score-container">
                    <div class="score-circle {cls}">
                        {perf_score}
                        <span class="label">Performance</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col_perf_details:
                st.markdown(f"#### ⚡ Performance Score — {speed_results['strategy']}")

                # Progress bar com cor
                color = score_color_hex(perf_score)
                st.progress(perf_score / 100)

                if perf_score >= 90:
                    st.success("🟢 Excelente! A página carrega rapidamente.")
                elif perf_score >= 50:
                    st.warning("🟡 Precisa de atenção. Há espaço para melhorias.")
                else:
                    st.error("🔴 Performance crítica. Ações urgentes necessárias.")

                # Server Response Time
                srt = speed_results.get("server_response_time")
                if srt is not None:
                    srt_formatted = f"{srt:.0f} ms"
                    srt_delta = "Bom" if srt < 200 else ("Lento" if srt < 600 else "Muito Lento")
                    srt_color = "normal" if srt < 200 else ("inverse" if srt < 600 else "inverse")
                    st.metric("🖥️ Tempo de Resposta do Servidor", srt_formatted, delta=srt_delta, delta_color=srt_color)

            st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

            # ── Core Web Vitals ────────────────────────
            st.markdown("### 📊 Core Web Vitals")

            metrics_data = speed_results["metrics"]

            cwv1, cwv2, cwv3 = st.columns(3)

            # LCP
            with cwv1:
                lcp = metrics_data["lcp"]
                lcp_status_cls = metric_status_class(lcp["score"])
                lcp_status_lbl = metric_status_label(lcp["score"])
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">LCP</div>
                    <div class="metric-value">{lcp['display_value']}</div>
                    <div class="metric-status {lcp_status_cls}">{lcp_status_lbl}</div>
                    <br><small style="color:rgba(255,255,255,0.4)">Largest Contentful Paint</small>
                </div>
                """, unsafe_allow_html=True)

            # CLS
            with cwv2:
                cls_metric = metrics_data["cls"]
                cls_status_cls = metric_status_class(cls_metric["score"])
                cls_status_lbl = metric_status_label(cls_metric["score"])
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">CLS</div>
                    <div class="metric-value">{cls_metric['display_value']}</div>
                    <div class="metric-status {cls_status_cls}">{cls_status_lbl}</div>
                    <br><small style="color:rgba(255,255,255,0.4)">Cumulative Layout Shift</small>
                </div>
                """, unsafe_allow_html=True)

            # TBT
            with cwv3:
                tbt = metrics_data["tbt"]
                tbt_status_cls = metric_status_class(tbt["score"])
                tbt_status_lbl = metric_status_label(tbt["score"])
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">TBT</div>
                    <div class="metric-value">{tbt['display_value']}</div>
                    <div class="metric-status {tbt_status_cls}">{tbt_status_lbl}</div>
                    <br><small style="color:rgba(255,255,255,0.4)">Total Blocking Time</small>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # ── Métricas Adicionais ────────────────────
            st.markdown("### 📈 Métricas Adicionais")

            am1, am2, am3 = st.columns(3)

            with am1:
                fcp = metrics_data["fcp"]
                fcp_status_cls = metric_status_class(fcp["score"])
                fcp_status_lbl = metric_status_label(fcp["score"])
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">FCP</div>
                    <div class="metric-value">{fcp['display_value']}</div>
                    <div class="metric-status {fcp_status_cls}">{fcp_status_lbl}</div>
                    <br><small style="color:rgba(255,255,255,0.4)">First Contentful Paint</small>
                </div>
                """, unsafe_allow_html=True)

            with am2:
                si = metrics_data["speed_index"]
                si_status_cls = metric_status_class(si["score"])
                si_status_lbl = metric_status_label(si["score"])
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Speed Index</div>
                    <div class="metric-value">{si['display_value']}</div>
                    <div class="metric-status {si_status_cls}">{si_status_lbl}</div>
                    <br><small style="color:rgba(255,255,255,0.4)">Speed Index</small>
                </div>
                """, unsafe_allow_html=True)

            with am3:
                tti = metrics_data["tti"]
                tti_status_cls = metric_status_class(tti["score"])
                tti_status_lbl = metric_status_label(tti["score"])
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">TTI</div>
                    <div class="metric-value">{tti['display_value']}</div>
                    <div class="metric-status {tti_status_cls}">{tti_status_lbl}</div>
                    <br><small style="color:rgba(255,255,255,0.4)">Time to Interactive</small>
                </div>
                """, unsafe_allow_html=True)

            st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)

            # ── Oportunidades de Melhoria ──────────────
            opportunities = speed_results.get("opportunities", [])
            if opportunities:
                st.markdown("### 🚀 Oportunidades de Melhoria")
                st.caption("Ordenadas por impacto potencial:")

                for opp in opportunities:
                    st.markdown(f"""
                    <div class="opp-row">
                        <span class="opp-title">{opp['title']}</span>
                        <span class="opp-savings">⏱️ -{opp['savings_ms']}ms</span>
                    </div>
                    """, unsafe_allow_html=True)

                    with st.expander(f"ℹ️ Detalhes: {opp['title']}", expanded=False):
                        st.markdown(opp["description"])

            # ── Diagnósticos ───────────────────────────
            diagnostics = speed_results.get("diagnostics", [])
            if diagnostics:
                st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)
                st.markdown("### 🔬 Diagnósticos")

                for diag in diagnostics:
                    with st.expander(f"{'🔴' if diag['score'] < 0.5 else '🟡'} {diag['title']}"):
                        st.markdown(diag["description"])
                        if diag["display_value"]:
                            st.code(diag["display_value"], language=None)


# ══════════════════════════════════════════════════════════════════════
# Footer
# ══════════════════════════════════════════════════════════════════════
st.markdown('<hr class="custom-divider">', unsafe_allow_html=True)
st.markdown(
    """
    <div style="text-align:center; padding: 1rem; color: rgba(255,255,255,0.3); font-size: 0.78rem;">
        SEO & Speed Analyzer v1.0 · Powered by Google PageSpeed Insights API · 
        Feito com Streamlit 🎈
    </div>
    """,
    unsafe_allow_html=True,
)
