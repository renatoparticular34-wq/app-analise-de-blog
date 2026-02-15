"""
Módulo de Análise de Performance & Core Web Vitals
Integra com a API pública do Google PageSpeed Insights.
"""

import time
import requests


PAGESPEED_API_URL = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"

# Configuração de retry para erro 429
MAX_RETRIES = 3
RETRY_DELAYS = [5, 15, 30]  # segundos entre tentativas


def analyze_speed(url: str, device: str = "Desktop", api_key: str = "") -> dict:
    """
    Consulta a API do Google PageSpeed Insights e retorna
    métricas de performance e Core Web Vitals.

    Args:
        url: URL a ser analisada
        device: "Mobile" ou "Desktop"
        api_key: Chave da API do Google (opcional, mas recomendada)

    Returns:
        Dicionário com score, métricas vitais, e diagnósticos.
    """
    strategy = "MOBILE" if device == "Mobile" else "DESKTOP"

    params = {
        "url": url,
        "strategy": strategy,
        "category": "PERFORMANCE",
    }

    # Adiciona API key se fornecida (aumenta limite de requisições)
    if api_key and api_key.strip():
        params["key"] = api_key.strip()

    data = None
    last_error = None

    for attempt in range(MAX_RETRIES + 1):
        try:
            response = requests.get(PAGESPEED_API_URL, params=params, timeout=120)

            # Tratamento específico para 429 (Too Many Requests)
            if response.status_code == 429:
                if attempt < MAX_RETRIES:
                    delay = RETRY_DELAYS[attempt]
                    time.sleep(delay)
                    continue
                else:
                    return {
                        "success": False,
                        "error": (
                            "⚠️ Limite de requisições da API atingido (429 Too Many Requests). "
                            "Tentamos 3 vezes sem sucesso.\n\n"
                            "**Soluções:**\n"
                            "1. Aguarde 1-2 minutos e tente novamente\n"
                            "2. Adicione uma **API Key gratuita** do Google na sidebar "
                            "(isso aumenta o limite de ~1 para ~400 requisições/dia)\n"
                            "3. Acesse: https://developers.google.com/speed/docs/insights/v5/get-started"
                        ),
                    }

            response.raise_for_status()
            data = response.json()
            break  # Sucesso, sai do loop

        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "A API do PageSpeed excedeu o tempo limite (120s). Tente novamente.",
            }
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "Não foi possível conectar à API do Google PageSpeed.",
            }
        except requests.exceptions.HTTPError as e:
            last_error = str(e)
            if attempt < MAX_RETRIES and "429" in str(e):
                delay = RETRY_DELAYS[attempt]
                time.sleep(delay)
                continue
            return {
                "success": False,
                "error": f"Erro na API do PageSpeed: {e}",
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Erro inesperado ao consultar PageSpeed: {e}",
            }

    if data is None:
        return {
            "success": False,
            "error": f"Falha após {MAX_RETRIES + 1} tentativas. Último erro: {last_error}",
        }

    try:
        lighthouse = data.get("lighthouseResult", {})
        categories = lighthouse.get("categories", {})
        audits = lighthouse.get("audits", {})

        # Performance Score (0-100)
        perf_category = categories.get("performance", {})
        perf_score = perf_category.get("score", 0)
        perf_score_100 = round(perf_score * 100) if perf_score is not None else 0

        # Core Web Vitals
        lcp_audit = audits.get("largest-contentful-paint", {})
        cls_audit = audits.get("cumulative-layout-shift", {})
        tbt_audit = audits.get("total-blocking-time", {})

        # Métricas adicionais
        fcp_audit = audits.get("first-contentful-paint", {})
        si_audit = audits.get("speed-index", {})
        tti_audit = audits.get("interactive", {})

        # Server Response Time
        server_response = audits.get("server-response-time", {})
        server_time_details = server_response.get("details", {})
        server_items = server_time_details.get("items", [])
        server_response_time = None
        if server_items:
            server_response_time = server_items[0].get("responseTime", None)

        def _extract_metric(audit: dict) -> dict:
            return {
                "display_value": audit.get("displayValue", "N/A"),
                "score": audit.get("score", None),
                "numeric_value": audit.get("numericValue", None),
                "numeric_unit": audit.get("numericUnit", ""),
            }

        # Oportunidades de melhoria
        opportunities = []
        for key, audit in audits.items():
            if audit.get("details", {}).get("type") == "opportunity":
                savings = audit.get("details", {}).get("overallSavingsMs", 0)
                if savings and savings > 0:
                    opportunities.append({
                        "id": key,
                        "title": audit.get("title", key),
                        "description": audit.get("description", ""),
                        "savings_ms": round(savings),
                        "display_value": audit.get("displayValue", ""),
                        "score": audit.get("score", 1),
                    })

        opportunities.sort(key=lambda x: x["savings_ms"], reverse=True)

        # Diagnósticos
        diagnostics = []
        for key, audit in audits.items():
            details_type = audit.get("details", {}).get("type", "")
            score_val = audit.get("score", None)
            if details_type == "table" and score_val is not None and score_val < 0.9:
                diagnostics.append({
                    "id": key,
                    "title": audit.get("title", key),
                    "description": audit.get("description", ""),
                    "display_value": audit.get("displayValue", ""),
                    "score": score_val,
                })

        return {
            "success": True,
            "performance_score": perf_score_100,
            "strategy": strategy,
            "metrics": {
                "lcp": _extract_metric(lcp_audit),
                "cls": _extract_metric(cls_audit),
                "tbt": _extract_metric(tbt_audit),
                "fcp": _extract_metric(fcp_audit),
                "speed_index": _extract_metric(si_audit),
                "tti": _extract_metric(tti_audit),
            },
            "server_response_time": server_response_time,
            "opportunities": opportunities[:8],
            "diagnostics": diagnostics[:6],
            "error": None,
        }

    except Exception as e:
        return {
            "success": False,
            "error": f"Erro ao processar dados do PageSpeed: {e}",
        }
