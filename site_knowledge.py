from __future__ import annotations

import hashlib
import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

BASE_URL = "https://mhwtb.shop/"
KB_NAME = "乌托邦新人进服指南（官网）"
GUIDE_INDEX = "tutorial.html"
CHANGELOG_PAGE = "guide-changelog.html"
# Keep manifest keys stable when the website moves a page.
SOURCE_PATHS = {
    "index.html": "utopia.html",
    "rules.html": "rules.html?world=all",
}
SOURCE_PAGES = (
    "index.html",
    "guide-start.html",
    "guide-faq.html",
    "client-mod-list.html",
    "rules.html",
)


def discover_guides(html: str) -> dict[str, str]:
    """Read the published guide links and topic summaries from the guide index."""
    main = BeautifulSoup(html, "html.parser").find("main")
    guides = {}
    if main:
        for link in main.select("a[href]"):
            match = re.fullmatch(
                r"(?:\./|/)?(guide-[a-z0-9-]+\.html)(?:#[^?]*)?", link["href"].strip()
            )
            if match and match[1] not in (*SOURCE_PAGES, CHANGELOG_PAGE):
                title = link.find("strong")
                summary = link.find("span")
                label = " ".join(
                    node.get_text(" ", strip=True) for node in (title, summary) if node
                )
                guides[match[1]] = (
                    label or guides.get(match[1]) or link.get_text(" ", strip=True)
                )
    if not guides:
        raise ValueError("Official guide index contains no featured guides")
    return guides


def build_documents(pages: dict[str, str]) -> dict[str, dict]:
    """Extract official page sections into source-labelled retrieval chunks.

    Args:
        pages: UTF-8 HTML for the official source pages.

    Returns:
        Documents keyed by their stable official page and section names.

    Raises:
        ValueError: A source page lacks its expected article content.
    """
    documents = {}
    for filename, html in pages.items():
        soup = BeautifulSoup(html, "html.parser")
        page_url = urljoin(BASE_URL, SOURCE_PATHS.get(filename, filename))
        main = soup.find("main")
        if not main or not main.find("h1"):
            raise ValueError(f"Official article missing: {filename}")
        page_title = main.find("h1").get_text(" ", strip=True)
        if filename == "index.html":
            # The world page has a cover and a div#connect. Do not index the
            # community landing page, rotating gallery or live player list.
            cover = main.select_one("section#home, .world-cover-caption")
            connect = main.select_one("#connect")
            if not cover or not connect or not cover.find("h1"):
                raise ValueError("Official Utopia cover or connection details missing")
            if connect.name != "section" and not connect.select_one(
                '[data-world-lines="utopia"] code'
            ):
                raise ValueError("Official Utopia routes missing")
            sections = [("home", cover), ("connect", connect)]
        else:
            sections = [(item["id"], item) for item in main.select("section[id]")]
        if not sections:
            raise ValueError(f"Official sections missing: {filename}")
        for section_id, section in sections:
            heading = section.find(["h1", "h2", "h3"])
            title = heading.get_text(" ", strip=True) if heading else page_title
            url = page_url + "#" + section_id
            for item in section.select("script,style,svg,nav"):
                item.decompose()
            for anchor in section.select("a[href]"):
                href = anchor["href"].strip()
                label = anchor.get_text(" ", strip=True)
                target = urljoin(page_url, href)
                path, sep, fragment = target.partition("#")
                if path == BASE_URL + "rules.html" or (
                    path == BASE_URL + "index.html" and fragment in {"home", "connect"}
                ):
                    target = BASE_URL + SOURCE_PATHS[path.removeprefix(BASE_URL)] + sep + fragment
                if href and "{{" not in href and target.startswith("https://"):
                    anchor.replace_with(f"{label}（{target}）")
                else:
                    anchor.replace_with(label)
            for image in section.select("img[alt]"):
                image.replace_with(f"【官网配图：{image['alt']}；详见原文】")
            for code in section.select("code"):
                code.replace_with(code.get_text())
            text = re.sub(r"\s+", " ", section.get_text(" ", strip=True)).strip()
            if not text:
                raise ValueError(f"Empty official section: {url}")
            prefix = f"官网原文：{url}\n主题：{page_title} / {title}\n"
            # Repeat provenance on every chunk, including a split login guide.
            chunks = [
                prefix + text[offset : offset + 900]
                for offset in range(0, len(text), 800)
            ]
            name = f"官网_{filename.removesuffix('.html')}_{section_id}.txt"
            documents[name] = {
                "source_url": url,
                "title": title,
                "questions": [
                    item.get_text(" ", strip=True)
                    for item in section.find_all("h3")
                ],
                "chunks": chunks,
                "sha256": hashlib.sha256("\n".join(chunks).encode("utf-8")).hexdigest(),
            }
    return documents
