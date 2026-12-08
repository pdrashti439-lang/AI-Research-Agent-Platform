
import ipaddress
import socket
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


def validate_public_url(url: str):
    """Allow only public HTTP/HTTPS website addresses."""

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    if not parsed.hostname:
        raise ValueError("Invalid website URL.")

    hostname = parsed.hostname.lower()

    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("Local addresses are not allowed.")

    try:
        addresses = socket.getaddrinfo(
            hostname,
            parsed.port or (443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM
        )

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                raise ValueError(
                    "Private or local addresses are not allowed."
                )

    except socket.gaierror as error:
        raise ValueError(
            "Could not resolve website address."
        ) from error

    return url


def read_page(url: str):
    """Download a public webpage and extract readable text."""

    try:
        validate_public_url(url)

        with requests.get(
            url,
            headers={"User-Agent": "AIResearchAgent/1.0"},
            timeout=10,
            allow_redirects=False,
            stream=True
        ) as response:

            if response.status_code in (301, 302, 303, 307, 308):
                return {
                    "success": False,
                    "url": url,
                    "error": "Redirects are not supported."
                }

            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")

            if "text/html" not in content_type.lower():
                return {
                    "success": False,
                    "url": url,
                    "error": "The URL does not return an HTML webpage."
                }

            content = bytearray()

            for chunk in response.iter_content(chunk_size=8192):
                content.extend(chunk)

                if len(content) > 2_000_000:
                    return {
                        "success": False,
                        "url": url,
                        "error": "Webpage is too large to process."
                    }

        soup = BeautifulSoup(bytes(content), "html.parser")

        for element in soup([
            "script", "style", "nav", "footer",
            "header", "aside", "noscript"
        ]):
            element.decompose()

        title = soup.title.get_text(strip=True) if soup.title else ""

        page_text = soup.get_text(separator=" ", strip=True)

        return {
            "success": True,
            "url": url,
            "title": title,
            "content": page_text[:12000]
        }

    except (ValueError, requests.RequestException, OSError) as error:
        return {
            "success": False,
            "url": url,
            "error": str(error)
        }
