import ipaddress
import re
import socket
import ssl
import threading

from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse, unquote, parse_qs, urljoin
from datetime import datetime, timezone

import requests

from services.reputation import check_url_reputation


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

REQUEST_TIMEOUT = 10
MAX_REDIRECTS = 5

SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "cutt.ly",
    "rebrand.ly",
    "shorturl.at"
}

KNOWN_BRANDS = {
    "google",
    "amazon",
    "microsoft",
    "apple",
    "paypal",
    "facebook",
    "instagram",
    "netflix",
    "flipkart",
    "whatsapp",
    "youtube",
    "linkedin"
}

REDIRECT_PARAMETERS = {
    "url",
    "redirect",
    "redirect_url",
    "next",
    "return",
    "returnurl",
    "continue",
    "destination",
    "target"
}


# --------------------------------------------------
# BASIC URL FUNCTIONS
# --------------------------------------------------

def get_explicit_scheme(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme.lower() if parsed.scheme else ""
    except Exception:
        return ""


def _get_registered_domain(hostname):
    try:
        import tldextract

        result = tldextract.extract(hostname)

        if result.domain and result.suffix:
            return result.domain + "." + result.suffix

    except Exception:
        pass

    return hostname


def _is_valid_url(url):
    try:
        parsed = urlparse(url)

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.hostname)
        )

    except Exception:
        return False


# --------------------------------------------------
# SSRF / IP SECURITY
# --------------------------------------------------

def _is_public_ip(ip):
    try:
        address = ipaddress.ip_address(ip)

        return (
            address.is_global
            and not address.is_private
            and not address.is_loopback
            and not address.is_link_local
            and not address.is_reserved
            and not address.is_multicast
        )

    except ValueError:
        return False


def _resolve_hostname(hostname):

    try:
        ipaddress.ip_address(hostname)

        if _is_public_ip(hostname):
            return {
                "status": "safe",
                "ips": [hostname],
                "reason": "Public IP address"
            }

        return {
            "status": "blocked",
            "ips": [hostname],
            "reason": "Private or restricted IP address"
        }

    except ValueError:
        pass

    try:
        results = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )

        ips = list(set(
            result[4][0] for result in results
        ))

        if not ips:
            return {
                "status": "unknown",
                "ips": [],
                "reason": "No DNS records found"
            }

        unsafe_ips = [
            ip for ip in ips if not _is_public_ip(ip)
        ]

        if unsafe_ips:
            return {
                "status": "blocked",
                "ips": ips,
                "reason": "Hostname resolves to a private or restricted IP"
            }

        return {
            "status": "safe",
            "ips": ips,
            "reason": "All resolved IP addresses are public"
        }

    except Exception as error:
        return {
            "status": "unknown",
            "ips": [],
            "reason": str(error)
        }


# --------------------------------------------------
# URL STRUCTURAL ANALYSIS
# --------------------------------------------------

def _similar_brand(hostname):

    hostname = hostname.lower()

    for brand in KNOWN_BRANDS:

        if brand in hostname and hostname != brand + ".com":
            return brand

        if (
            brand.replace("o", "0") in hostname
            or brand.replace("i", "1") in hostname
        ):
            return brand

    return None


def _check_url_structure(url, parsed):

    indicators = []
    score = 0

    hostname = parsed.hostname or ""
    hostname = hostname.lower()

    # Punycode detection
    if "xn--" in hostname:

        indicators.append({
           "type": "punycode_domain",
            "severity": "high",
            "description": "URL contains a Punycode hostname"
        })

        score += 30

    # User information symbol
    if "@" in parsed.netloc:

        indicators.append({
            "type": "userinfo",
            "severity": "high",
            "description": "URL contains user information before the hostname"
        })

        score += 25

    # URL shorteners
    if hostname in SHORTENERS:

        indicators.append({
            "type": "shortener",
            "severity": "medium",
            "description": "URL uses a known URL shortening service"
        })

        score += 15

    # Lookalike domains
    brand = _similar_brand(hostname)

    if brand:

        indicators.append({
            "type": "lookalike",
            "severity": "high",
            "description": f"Hostname may imitate the brand {brand}"
        })

        score += 25

    # Suspicious redirect parameters
    query_parameters = parse_qs(parsed.query)

    for parameter in query_parameters:

        if parameter.lower() in REDIRECT_PARAMETERS:

            indicators.append({
                "type": "open_redirect",
                "severity": "medium",
                "description": "URL contains a possible redirect parameter"
            })

            score += 15
            break

    # Excessively long URL
    if len(url) > 200:

        indicators.append({
            "type": "long_url",
            "severity": "low",
            "description": "URL is unusually long"
        })

        score += 5

    # Suspicious number of subdomains
    if len(hostname.split(".")) > 5:

        indicators.append({
            "type": "many_subdomains",
            "severity": "medium",
            "description": "Hostname contains many subdomains"
        })

        score += 10

    return indicators, min(score, 100)


# --------------------------------------------------
# TLS CERTIFICATE CHECK
# --------------------------------------------------

def check_tls(hostname):

    try:
        context = ssl.create_default_context()

        with socket.create_connection(
            (hostname, 443),
            timeout=REQUEST_TIMEOUT
        ) as connection:

            with context.wrap_socket(
                connection,
                server_hostname=hostname
            ) as secure_connection:

                certificate = secure_connection.getpeercert()

                return {
                    "status": "valid",
                    "reason": "TLS certificate verified",
                    "issuer": str(certificate.get("issuer")),
                    "expires": certificate.get("notAfter")
                }

    except ssl.SSLCertVerificationError as error:

        return {
            "status": "invalid",
            "reason": str(error)
        }

    except Exception as error:

        return {
            "status": "unknown",
            "reason": str(error)
        }


# --------------------------------------------------
# RDAP DOMAIN CHECK
# --------------------------------------------------

def check_rdap(hostname):

    domain = _get_registered_domain(hostname)

    try:
        response = requests.get(
            f"https://rdap.org/domain/{domain}",
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "ScamXRay/1.0"}
        )

        if response.status_code == 200:

            data = response.json()

            return {
                "status": "found",
                "domain": domain,
                "reason": "Domain registration information found",
                "events": data.get("events", [])
            }

        if response.status_code == 404:

            return {
                "status": "not_found",
                "domain": domain,
                "reason": "Domain registration not found"
            }

        return {
            "status": "unknown",
            "reason": f"RDAP returned HTTP {response.status_code}"
        }

    except Exception as error:

        return {
            "status": "unknown",
            "reason": str(error)
        }


# --------------------------------------------------
# HTTP REDIRECT CHECK
# --------------------------------------------------

def check_http_redirects(url, max_redirects=MAX_REDIRECTS):

    current_url = url
    redirect_chain = []

    for _ in range(max_redirects):

        parsed = urlparse(current_url)

        if parsed.scheme not in ("http", "https"):
            return {
                "status": "blocked",
                "reason": "Unsupported redirect scheme",
                "redirect_chain": redirect_chain
            }

        hostname = parsed.hostname

        if not hostname:
            return {
                "status": "blocked",
                "reason": "Missing hostname",
                "redirect_chain": redirect_chain
            }

        dns_result = _resolve_hostname(hostname)

        if dns_result["status"] == "blocked":
            return {
                "status": "blocked",
                "reason": "Redirect resolves to a private or restricted IP",
                "redirect_chain": redirect_chain
            }

        if dns_result["status"] == "unknown":
            return {
                "status": "unknown",
                "reason": "Could not verify redirect hostname",
                "redirect_chain": redirect_chain
            }

        try:
            response = requests.get(
                current_url,
                allow_redirects=False,
                stream=True,
                timeout=REQUEST_TIMEOUT,
                headers={"User-Agent": "ScamXRay/1.0"}
            )

            status_code = response.status_code
            location = response.headers.get("Location")

            response.close()

            if status_code not in (301, 302, 303, 307, 308):

                return {
                    "status": "completed",
                    "final_url": current_url,
                    "redirect_chain": redirect_chain,
                    "reason": "No further redirect found"
                }

            if not location:

                return {
                    "status": "completed",
                    "final_url": current_url,
                    "redirect_chain": redirect_chain,
                    "reason": "Redirect response has no Location header"
                }

            next_url = urljoin(current_url, location)

            redirect_chain.append({
                "from": current_url,
                "to": next_url,
                "status_code": status_code
            })

            current_url = next_url

        except Exception as error:

            return {
                "status": "unknown",
                "reason": str(error),
                "redirect_chain": redirect_chain
            }

    return {
        "status": "limit_reached",
        "reason": "Maximum redirect limit reached",
        "redirect_chain": redirect_chain,
        "final_url": current_url
    }


# --------------------------------------------------
# VERDICT GENERATION
# --------------------------------------------------

def _get_verdict(score, reputation_status, dns_status):

    if reputation_status == "malicious":
        return "Malicious"

    if dns_status == "blocked":
        return "Malicious"

    if score >= 60:
        return "Malicious"

    if score >= 25:
        return "Suspicious"

    if reputation_status == "unknown":
        return "Unknown"

    if dns_status == "unknown":
        return "Unknown"

    return "No threat found"


# --------------------------------------------------
# MAIN URL ANALYZER
# --------------------------------------------------

def analyze_url_comprehensive(url, execute_network=True):

    url = (url or "").strip()

    if not url:

        return {
            "url": url,
            "verdict": "Unknown",
            "verdict_reason": "Empty URL",
            "threat_score": 0,
            "indicators": [],
            "verification_checks": {},
            "url_flags": [],
            "confidence": 0,
            "verification": {},
            "evidence": [],
            "limitations": [],
            "recommended_actions": ["Enter a valid URL"]
        }

    # Add scheme if missing
    if not get_explicit_scheme(url):
        url = "https://" + url

    parsed = urlparse(url)

    if not _is_valid_url(url):

        return {
            "url": url,
            "verdict": "Unknown",
            "verdict_reason": "Invalid URL",
            "threat_score": 0,
            "indicators": [],
            "verification_checks": {},
            "url_flags": [],
            "confidence": 0,
            "verification": {},
            "evidence": [],
            "limitations": [],
            "recommended_actions": ["Check the URL format"]
        }

    hostname = parsed.hostname.lower()

    # Structural checks
    indicators, threat_score = _check_url_structure(
        url,
        parsed
    )

    # Default network results
    reputation = {
        "status": "unknown",
        "reason": "Network checks were not performed"
    }

    dns_result = {"status": "unknown"}
    tls_result = {"status": "unknown"}
    rdap_result = {"status": "unknown"}
    redirect_result = {"status": "unknown"}

    # Run network checks concurrently
    if execute_network:

        with ThreadPoolExecutor(max_workers=5) as executor:

            tasks = {
                "reputation": executor.submit(
                    check_url_reputation, url
                ),
                "dns": executor.submit(
                    _resolve_hostname, hostname
                ),
                "tls": executor.submit(
                    check_tls, hostname
                ),
                "rdap": executor.submit(
                    check_rdap, hostname
                ),
                "redirects": executor.submit(
                    check_http_redirects, url
                )
            }

            results = {}

            for name, task in tasks.items():

                try:
                    results[name] = task.result(
                        timeout=REQUEST_TIMEOUT + 5
                    )

                except Exception as error:

                    results[name] = {
                        "status": "unknown",
                        "reason": str(error)
                    }

            reputation = results["reputation"]
            dns_result = results["dns"]
            tls_result = results["tls"]
            rdap_result = results["rdap"]
            redirect_result = results["redirects"]

    # OpenPhish result
    if reputation.get("status") == "malicious":

        indicators.append({
            "type": "openphish",
            "severity": "critical",
            "description": "URL found in the OpenPhish threat feed"
        })

        threat_score = max(threat_score, 100)

    # DNS result
    if dns_result.get("status") == "blocked":

        indicators.append({
            "type": "ssrf",
            "severity": "critical",
            "description": "Hostname resolves to a private or restricted IP"
        })

        threat_score = max(threat_score, 100)

    # TLS result
    if tls_result.get("status") == "invalid":

        indicators.append({
            "type": "invalid_tls",
            "severity": "medium",
            "description": "TLS certificate verification failed"
        })

        threat_score += 15

    # Redirect result
    if redirect_result.get("status") == "blocked":

        indicators.append({
            "type": "unsafe_redirect",
            "severity": "critical",
            "description": "Redirect chain contains an unsafe destination"
        })

        threat_score = max(threat_score, 100)

    threat_score = min(threat_score, 100)

    # Verification results
    verification_checks = {
        "openphish": reputation,
        "dns": dns_result,
        "tls": tls_result,
        "rdap": rdap_result,
        "http_redirects": redirect_result
    }

    reputation_status = reputation.get("status", "unknown")
    dns_status = dns_result.get("status", "unknown")

    verdict = _get_verdict(
        threat_score,
        reputation_status,
        dns_status
    )

    # Verdict explanation
    if verdict == "Malicious":
        verdict_reason = "Critical threat indicators detected"

    elif verdict == "Suspicious":
        verdict_reason = "One or more suspicious URL patterns detected"

    elif verdict == "Unknown":
        verdict_reason = "Insufficient verification information"

    else:
        verdict_reason = "No known threat indicators detected"

    # Confidence
    if execute_network:
        confidence = 90 if (
            reputation_status != "unknown"
            and dns_status != "unknown"
        ) else 60
    else:
        confidence = 40

    # Recommended actions
    if verdict == "Malicious":
        recommended_actions = [
            "Do not open this URL",
            "Do not enter passwords or personal information",
            "Block or report this URL"
        ]

    elif verdict == "Suspicious":
        recommended_actions = [
            "Avoid entering sensitive information",
            "Verify the website through its official domain"
        ]

    elif verdict == "Unknown":
        recommended_actions = [
            "Treat the URL with caution",
            "Retry verification later"
        ]

    else:
        recommended_actions = [
            "No known threat detected",
            "Continue following normal browsing precautions"
        ]

    limitations = []

    if not execute_network:
        limitations.append("Network checks were disabled")

    if reputation_status == "unknown":
        limitations.append("OpenPhish verification unavailable")

    if dns_status == "unknown":
        limitations.append("DNS verification unavailable")

    if tls_result.get("status") == "unknown":
        limitations.append("TLS verification unavailable")

    if rdap_result.get("status") == "unknown":
        limitations.append("RDAP verification unavailable")

    if redirect_result.get("status") == "unknown":
        limitations.append("HTTP redirect verification unavailable")

    # Final response
    return {
        "url": url,
        "hostname": hostname,
        "registered_domain": _get_registered_domain(hostname),
        "threat_score": threat_score,
        "indicators": indicators,
        "verification_checks": verification_checks,
        "verdict": verdict,
        "verdict_reason": verdict_reason,
        "url_flags": [
            item["type"] for item in indicators
        ],
        "confidence": confidence,
        "verification": verification_checks,
        "evidence": indicators,
        "limitations": limitations,
        "recommended_actions": recommended_actions,
        "is_reserved_example": hostname.endswith(".example")
    }