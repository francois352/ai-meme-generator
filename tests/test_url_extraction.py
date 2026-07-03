"""Tests for meme URL extraction logic."""

from src.generator import extract_meme_image_url


class TestExtractMemeImageUrl:
    """Test suite for the extract_meme_image_url function."""

    def test_extracts_page_url_and_converts_to_image(self):
        text = "Here is your meme: https://imgflip.com/i/abc123"
        assert extract_meme_image_url(text) == "https://i.imgflip.com/abc123.jpg"

    def test_extracts_direct_image_url(self):
        text = "Image URL: https://i.imgflip.com/xyz789.jpg"
        assert extract_meme_image_url(text) == "https://i.imgflip.com/xyz789.jpg"

    def test_extracts_direct_image_url_png(self):
        text = "Image: https://i.imgflip.com/abc123.png"
        assert extract_meme_image_url(text) == "https://i.imgflip.com/abc123.png"

    def test_prefers_direct_image_url_over_page_url(self):
        text = (
            "Page: https://imgflip.com/i/abc123 Image: https://i.imgflip.com/abc123.jpg"
        )
        result = extract_meme_image_url(text)
        assert result == "https://i.imgflip.com/abc123.jpg"

    def test_returns_none_for_no_match(self):
        assert extract_meme_image_url("no url here at all") is None

    def test_returns_none_for_empty_string(self):
        assert extract_meme_image_url("") is None

    def test_returns_none_for_none(self):
        assert extract_meme_image_url(None) is None

    def test_extracts_from_mixed_text(self):
        text = (
            "I successfully generated the meme. "
            "You can view it at https://imgflip.com/i/9m2k4x. "
            "The meme shows a funny take on debugging."
        )
        assert extract_meme_image_url(text) == "https://i.imgflip.com/9m2k4x.jpg"

    def test_extracts_www_page_url_and_converts_to_image(self):
        text = "Generated meme: https://www.imgflip.com/i/abc123"
        assert extract_meme_image_url(text) == "https://i.imgflip.com/abc123.jpg"

    def test_extracts_page_url_with_query_string(self):
        text = "Generated meme: https://imgflip.com/i/abc123?utm_source=share"
        assert extract_meme_image_url(text) == "https://i.imgflip.com/abc123.jpg"

    def test_ignores_unrelated_urls(self):
        text = "Check out https://example.com/meme and https://google.com"
        assert extract_meme_image_url(text) is None
