"""Dependency-free checks for the static paper project page."""
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.assets = []
        self.figures = 0
        self.h1_count = 0
        self.tables = 0
        self.details = 0
        self.open_details = 0
        self.copy_buttons = 0

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        if tag == "link":
            self.assets.append(attrs["href"])
        if tag == "img":
            self.assets.append(attrs["src"])
            assert attrs.get("alt"), "Missing image alt text"
        self.figures += tag == "figure"
        self.h1_count += tag == "h1"
        self.tables += tag == "table"
        self.details += tag == "details"
        self.open_details += tag == "details" and "open" in attrs
        self.copy_buttons += tag == "button" and "copy-prompt" in attrs.get("class", "").split()


page = PageParser()
html = (ROOT / "index.html").read_text()
page.feed(html)
assert len(page.ids) == len(set(page.ids)), "Duplicate HTML IDs"
assert page.h1_count == 1, "Expected one page heading"
assert page.figures == 3, "Expected two pipeline figures and one results-table figure"
assert page.tables == 1, "Expected one main results table"
required = {"abstract", "dialogue-pipeline", "persona-pipeline", "experimental-results", "key-findings", "prompts"}
assert required <= set(page.ids)
assert page.ids.index("abstract") < page.ids.index("dialogue-pipeline") < page.ids.index("persona-pipeline") < page.ids.index("experimental-results") < page.ids.index("key-findings") < page.ids.index("prompts")
assert page.details >= 10, "Expected the ten production prompts to use collapsible details"
assert page.open_details == 0, "Production prompts must be collapsed by default"
assert page.copy_buttons == 10, "Expected one explicit copy button for each production prompt"
assert '<h2 id="prompts-title">Prompt Templates</h2>' in html
assert "IMPLEMENTATION DETAILS" not in html
assert "Production Prompts" not in html
assert "The prompts used throughout the VoxRole construction and evaluation pipeline" not in html
assert "Model / role:" not in html
assert "Prompt version:" not in html
assert "Source: persona_pipeline/" not in html
assert "{{INPUT_AUDIO_WAV}}" not in html
assert "[SYSTEM MESSAGE]" not in html
assert "[USER CONTENT]" not in html
assert 'class="prompt-index"' not in html
assert "<small>Personality Traits (PT) Extraction</small>" not in html
assert "The pipeline screens stable relationships" not in html
for link in page.links:
    if link.startswith("#"):
        assert link[1:] in page.ids, f"Broken anchor: {link}"
for asset in page.assets:
    assert not asset.startswith(("/", "http:", "https:")), f"Non-relative asset: {asset}"
    assert (ROOT / asset).is_file(), f"Missing asset: {asset}"
assert (ROOT / ".nojekyll").exists()
assert (ROOT / "script.js").is_file(), "Missing prompt copy interaction script"
print("PASS: page order, anchors, local assets, collapsed prompts, and copy controls.")
