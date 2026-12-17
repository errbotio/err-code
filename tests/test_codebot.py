import code as stdlib_code
import importlib.metadata
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests
from errbot.utils import entry_point_plugins, find_roots

from err_code.err_code import CODEPAD_URL, DEFAULT_TIMEOUT, scrape_codepad

pytest_plugins = ["errbot.backends.test"]


def _make_response(*, ok: bool = True, html: str = "", text: str = "") -> MagicMock:
    response = MagicMock()
    response.ok = ok
    response.content = html.encode("utf-8")
    response.text = text or html
    return response


def _make_codepad_html(output_text: str) -> str:
    return (
        "<html><body>"
        '<a name="output"></a>'
        "<div><table><tr>"
        "<td>Output:</td>"
        f"<td><div><pre>{output_text}</pre></div></td>"
        "</tr></table></div>"
        "</body></html>"
    )


class TestPackaging:
    def test_entry_point_registered(self):
        eps = importlib.metadata.entry_points(group="errbot.plugins")
        names = [ep.name for ep in eps]
        assert "code" in names

        ep = next(ep for ep in eps if ep.name == "code")
        plugin_cls = ep.load()
        assert plugin_cls.__name__ == "CodeBot"
        assert plugin_cls.__module__ == "err_code.err_code"

    def test_entry_point_discovers_plug_file(self):
        paths = entry_point_plugins("errbot.plugins")
        plug_files = [Path(p) / "code.plug" for p in paths if (Path(p) / "code.plug").exists()]
        assert plug_files, "Expected code.plug to be discoverable via errbot.plugins entry point"

    def test_repo_root_discovers_plug_file(self):
        repo_root = Path(__file__).resolve().parent.parent
        roots = find_roots(str(repo_root))
        expected = str(repo_root / "src" / "err_code")
        assert expected in roots

    def test_does_not_shadow_stdlib_code(self):
        assert hasattr(stdlib_code, "InteractiveConsole")


class TestScrapeCodepad:
    def test_scrape_codepad_success(self):
        mock_response = _make_response(html=_make_codepad_html("\n  [0, 1, 2] \n"))
        with patch("err_code.err_code.requests.post", return_value=mock_response) as mock_post:
            result = scrape_codepad("print(list(range(3)))", lang="Python")

        mock_post.assert_called_once_with(
            CODEPAD_URL,
            data={
                "code": "print(list(range(3)))",
                "lang": "Python",
                "private": "True",
                "run": "True",
                "submit": "Submit",
            },
            timeout=DEFAULT_TIMEOUT,
        )
        assert result == "```\n[0, 1, 2]\n```"

    def test_scrape_codepad_http_error(self):
        mock_response = _make_response(ok=False, text="Service Unavailable")
        with patch("err_code.err_code.requests.post", return_value=mock_response):
            result = scrape_codepad("print(1)")

        assert result == "Failed to contact codepad: Service Unavailable"

    def test_scrape_codepad_request_exception(self):
        with patch("err_code.err_code.requests.post", side_effect=requests.Timeout("timed out")):
            result = scrape_codepad("print(1)")

        assert result == "Failed to contact codepad: timed out"

    def test_scrape_codepad_missing_output_anchor(self):
        mock_response = _make_response(html="<html><body>No output section</body></html>")
        with patch("err_code.err_code.requests.post", return_value=mock_response):
            result = scrape_codepad("print(1)")

        assert result == "Failed to parse the result page."

    def test_scrape_codepad_malformed_output_structure(self):
        mock_response = _make_response(html='<html><body><a name="output"></a><div></div></body></html>')
        with patch("err_code.err_code.requests.post", return_value=mock_response):
            result = scrape_codepad("print(1)")

        assert result == "Failed to parse the result page."


class TestCodeCommands:
    def test_plugin_loads_and_shows_in_status(self, testbot):
        testbot.push_message("!status plugins")
        assert "Code" in testbot.pop_message()

    @pytest.mark.parametrize(
        ("command", "snippet", "expected_lang", "expected_output"),
        [
            ("!python", "print(1 + 1)", "Python", "2"),
            ("!c", 'printf("hi");', "C", "hi"),
            ("!cpp", 'std::cout << "hi";', "C++", "hi"),
            ("!php", 'echo "hi";', "PHP", "hi"),
            ("!perl", 'print "hi";', "Perl", "hi"),
            ("!tcl", 'puts "hi"', "Tcl", "hi"),
            ("!lua", 'print("hi")', "Lua", "hi"),
        ],
    )
    def test_language_commands(self, testbot, command, snippet, expected_lang, expected_output):
        mock_response = _make_response(html=_make_codepad_html(expected_output))
        with patch("requests.post", return_value=mock_response) as mock_post:
            testbot.push_message(f"{command} {snippet}")
            response = testbot.pop_message()

        mock_post.assert_called_once()
        sent_data = mock_post.call_args.kwargs["data"]
        assert sent_data["lang"] == expected_lang
        assert sent_data["code"] == snippet
        assert expected_output in response

    def test_command_handles_codepad_error(self, testbot):
        with patch("requests.post", side_effect=requests.ConnectionError("network down")):
            testbot.push_message("!python print(1)")
            response = testbot.pop_message()

        assert "Failed to contact codepad: network down" in response
