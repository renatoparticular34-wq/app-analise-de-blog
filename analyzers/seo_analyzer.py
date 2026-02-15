"""
Módulo de Análise SEO On-Page
Analisa o conteúdo HTML de uma URL e retorna métricas de SEO.
"""

import re
import requests
from bs4 import BeautifulSoup


def fetch_page(url: str, device: str = "Desktop") -> dict:
    """
    Faz o download do HTML de uma URL.
    Retorna um dicionário com status, html e tempo de resposta.
    """
    headers = {
        "Desktop": {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        },
        "Mobile": {
            "User-Agent": (
                "Mozilla/5.0 (Linux; Android 13; Pixel 7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Mobile Safari/537.36"
            )
        },
    }

    try:
        response = requests.get(
            url,
            headers=headers.get(device, headers["Desktop"]),
            timeout=15,
            allow_redirects=True,
        )
        response.raise_for_status()
        return {
            "success": True,
            "html": response.text,
            "status_code": response.status_code,
            "response_time": response.elapsed.total_seconds(),
            "url_final": response.url,
            "error": None,
        }
    except requests.exceptions.MissingSchema:
        return {"success": False, "error": "URL inválida. Inclua http:// ou https://"}
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Não foi possível conectar à URL informada."}
    except requests.exceptions.Timeout:
        return {"success": False, "error": "A requisição excedeu o tempo limite (15s)."}
    except requests.exceptions.HTTPError as e:
        return {"success": False, "error": f"Erro HTTP: {e}"}
    except Exception as e:
        return {"success": False, "error": f"Erro inesperado: {e}"}


def _get_text_content(soup: BeautifulSoup) -> str:
    """Extrai o texto visível do body da página."""
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
        tag.decompose()
    body = soup.find("body")
    if body:
        return body.get_text(separator=" ", strip=True)
    return soup.get_text(separator=" ", strip=True)


def _count_words(text: str) -> int:
    """Conta palavras no texto."""
    words = re.findall(r"\b\w+\b", text)
    return len(words)


def analyze_seo(html: str) -> dict:
    """
    Analisa o HTML e retorna um dicionário completo com todas as métricas
    de SEO On-Page, score e lista de problemas encontrados.
    """
    soup = BeautifulSoup(html, "lxml")
    results = {}
    issues = []
    score = 100
    penalty_map = {}

    # ── Title Tag ──────────────────────────────────────────────────
    title_tag = soup.find("title")
    title_text = title_tag.get_text(strip=True) if title_tag else ""
    title_len = len(title_text)
    results["title"] = {
        "exists": bool(title_tag),
        "text": title_text,
        "length": title_len,
    }
    if not title_tag or not title_text:
        issues.append({
            "id": "title_missing",
            "label": "Adicionar Title Tag",
            "severity": "critical",
            "detail": "A página não possui uma tag <title>. É essencial para SEO.",
            "tip": "Crie um título único de 50-60 caracteres que inclua sua palavra-chave principal.",
        })
        penalty_map["title_missing"] = 15
    elif title_len < 30:
        issues.append({
            "id": "title_short",
            "label": "Title Tag muito curta",
            "severity": "warning",
            "detail": f"O título possui apenas {title_len} caracteres. O ideal é entre 50-60.",
            "tip": "Expanda o título para incluir mais contexto e palavras-chave relevantes.",
        })
        penalty_map["title_short"] = 5
    elif title_len > 60:
        issues.append({
            "id": "title_long",
            "label": "Title Tag muito longa",
            "severity": "warning",
            "detail": f"O título possui {title_len} caracteres. Pode ser truncado nos resultados do Google (máx ~60).",
            "tip": "Reduza o título para no máximo 60 caracteres mantendo a palavra-chave no início.",
        })
        penalty_map["title_long"] = 3

    # ── Meta Description ───────────────────────────────────────────
    meta_desc = soup.find("meta", attrs={"name": "description"})
    desc_text = meta_desc.get("content", "").strip() if meta_desc else ""
    desc_len = len(desc_text)
    results["meta_description"] = {
        "exists": bool(meta_desc and desc_text),
        "text": desc_text,
        "length": desc_len,
    }
    if not meta_desc or not desc_text:
        issues.append({
            "id": "meta_desc_missing",
            "label": "Adicionar Meta Description",
            "severity": "critical",
            "detail": "A página não possui meta description.",
            "tip": "Escreva uma descrição persuasiva de 150-160 caracteres com call-to-action.",
        })
        penalty_map["meta_desc_missing"] = 10
    elif desc_len < 120:
        issues.append({
            "id": "meta_desc_short",
            "label": "Meta Description curta",
            "severity": "warning",
            "detail": f"A meta description possui {desc_len} caracteres. Ideal: 150-160.",
            "tip": "Expanda a descrição para aproveitar melhor o espaço nos resultados de busca.",
        })
        penalty_map["meta_desc_short"] = 3
    elif desc_len > 160:
        issues.append({
            "id": "meta_desc_long",
            "label": "Meta Description longa",
            "severity": "info",
            "detail": f"A meta description possui {desc_len} caracteres. Pode ser truncada (máx ~160).",
            "tip": "Reduza para 160 caracteres, posicionando o conteúdo mais importante no início.",
        })
        penalty_map["meta_desc_long"] = 2

    # ── H1 Tag ─────────────────────────────────────────────────────
    h1_tags = soup.find_all("h1")
    h1_count = len(h1_tags)
    h1_texts = [h.get_text(strip=True) for h in h1_tags]
    results["h1"] = {"count": h1_count, "texts": h1_texts}

    if h1_count == 0:
        issues.append({
            "id": "h1_missing",
            "label": "Adicionar tag H1",
            "severity": "critical",
            "detail": "A página não possui nenhuma tag H1.",
            "tip": "Adicione exatamente um H1 que descreva o tema principal da página.",
        })
        penalty_map["h1_missing"] = 15
    elif h1_count > 1:
        issues.append({
            "id": "h1_multiple",
            "label": "Reduzir para apenas 1 tag H1",
            "severity": "warning",
            "detail": f"A página possui {h1_count} tags H1. O ideal é ter apenas uma.",
            "tip": "Mantenha apenas um H1 principal e converta os demais em H2.",
        })
        penalty_map["h1_multiple"] = 8

    # ── Hierarquia H2 / H3 ────────────────────────────────────────
    h2_tags = soup.find_all("h2")
    h3_tags = soup.find_all("h3")
    results["headings"] = {
        "h2_count": len(h2_tags),
        "h2_texts": [h.get_text(strip=True) for h in h2_tags],
        "h3_count": len(h3_tags),
        "h3_texts": [h.get_text(strip=True) for h in h3_tags],
    }

    if len(h2_tags) == 0:
        issues.append({
            "id": "h2_missing",
            "label": "Adicionar subtítulos H2",
            "severity": "warning",
            "detail": "A página não possui tags H2 para estruturar o conteúdo.",
            "tip": "Use H2 para dividir o conteúdo em seções claras – melhora a legibilidade e o SEO.",
        })
        penalty_map["h2_missing"] = 8

    # ── Contagem de Palavras ───────────────────────────────────────
    visible_text = _get_text_content(BeautifulSoup(html, "lxml"))
    word_count = _count_words(visible_text)
    results["word_count"] = word_count
    results["thin_content"] = word_count < 300

    if word_count < 300:
        issues.append({
            "id": "thin_content",
            "label": "Conteúdo insuficiente (Thin Content)",
            "severity": "critical",
            "detail": f"A página possui apenas {word_count} palavras. O mínimo recomendado é 300.",
            "tip": "Expanda o conteúdo com informações relevantes, perguntas frequentes ou análises aprofundadas.",
        })
        penalty_map["thin_content"] = 15
    elif word_count < 600:
        issues.append({
            "id": "low_content",
            "label": "Conteúdo abaixo do ideal",
            "severity": "info",
            "detail": f"A página possui {word_count} palavras. O ideal para ranquear bem é 600+.",
            "tip": "Considere expandir o conteúdo para cobrir o tema de forma mais completa.",
        })
        penalty_map["low_content"] = 3

    # ── Imagens sem ALT ────────────────────────────────────────────
    all_images = soup.find_all("img")
    images_without_alt = []
    for img in all_images:
        alt = img.get("alt", None)
        src = img.get("src", img.get("data-src", "sem-src"))
        if alt is None or alt.strip() == "":
            images_without_alt.append(src)

    results["images"] = {
        "total": len(all_images),
        "without_alt": len(images_without_alt),
        "missing_alt_srcs": images_without_alt[:10],  # limita a 10
    }

    if images_without_alt:
        pct = round(len(images_without_alt) / max(len(all_images), 1) * 100)
        issues.append({
            "id": "img_alt_missing",
            "label": f"Adicionar ALT em {len(images_without_alt)} imagem(ns)",
            "severity": "warning" if len(images_without_alt) < 5 else "critical",
            "detail": (
                f"{len(images_without_alt)} de {len(all_images)} imagens ({pct}%) "
                f"não possuem atributo ALT."
            ),
            "tip": "Descreva cada imagem de forma concisa incluindo palavras-chave relevantes.",
        })
        penalty_map["img_alt_missing"] = min(len(images_without_alt) * 2, 10)

    # ── Meta Robots / Canonical / Open Graph ───────────────────────
    meta_robots = soup.find("meta", attrs={"name": "robots"})
    canonical = soup.find("link", attrs={"rel": "canonical"})
    og_title = soup.find("meta", attrs={"property": "og:title"})
    og_desc = soup.find("meta", attrs={"property": "og:description"})
    og_image = soup.find("meta", attrs={"property": "og:image"})

    results["extras"] = {
        "has_canonical": canonical is not None,
        "canonical_href": canonical.get("href", "") if canonical else "",
        "has_robots": meta_robots is not None,
        "robots_content": meta_robots.get("content", "") if meta_robots else "",
        "has_og_title": og_title is not None,
        "has_og_description": og_desc is not None,
        "has_og_image": og_image is not None,
    }

    if not canonical:
        issues.append({
            "id": "canonical_missing",
            "label": "Adicionar tag Canonical",
            "severity": "info",
            "detail": "Não há tag canonical. Pode causar conteúdo duplicado.",
            "tip": "Adicione <link rel='canonical' href='...'/> para indicar a URL preferida.",
        })
        penalty_map["canonical_missing"] = 3

    if not og_title or not og_desc or not og_image:
        missing_og = []
        if not og_title:
            missing_og.append("og:title")
        if not og_desc:
            missing_og.append("og:description")
        if not og_image:
            missing_og.append("og:image")
        issues.append({
            "id": "og_incomplete",
            "label": "Completar Open Graph tags",
            "severity": "info",
            "detail": f"Tags ausentes: {', '.join(missing_og)}.",
            "tip": "Open Graph melhora a aparência dos links em redes sociais. Adicione as tags faltantes.",
        })
        penalty_map["og_incomplete"] = 2

    # ── Meta Viewport (Mobile) ─────────────────────────────────────
    viewport = soup.find("meta", attrs={"name": "viewport"})
    results["viewport"] = viewport is not None
    if not viewport:
        issues.append({
            "id": "viewport_missing",
            "label": "Adicionar meta viewport",
            "severity": "critical",
            "detail": "Sem meta viewport, a página não é responsiva em dispositivos móveis.",
            "tip": 'Adicione <meta name="viewport" content="width=device-width, initial-scale=1.0">.',
        })
        penalty_map["viewport_missing"] = 10

    # ── Cálculo do Score ───────────────────────────────────────────
    total_penalty = sum(penalty_map.values())
    score = max(0, 100 - total_penalty)
    results["score"] = score
    results["issues"] = issues
    results["penalty_breakdown"] = penalty_map

    return results
