import httpx
from selectolax.parser import HTMLParser


def main() -> None:
    url = "https://example.com"
    response = httpx.get(url, timeout=10)
    response.raise_for_status()

    tree = HTMLParser(response.text)
    title_node = tree.css_first("title")
    title = title_node.text() if title_node else ""

    print(title)


if __name__ == "__main__":
    main()
