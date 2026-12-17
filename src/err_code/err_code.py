import requests
from bs4 import BeautifulSoup
from errbot import BotPlugin, botcmd

CODEPAD_URL = "http://codepad.org/"
DEFAULT_TIMEOUT = 30


def scrape_codepad(code: str, lang: str = "Python", private: bool = True, run: bool = True) -> str:
    data = {
        "code": code,
        "lang": lang,
        "private": str(private),
        "run": str(run),
        "submit": "Submit",
    }
    try:
        response = requests.post(CODEPAD_URL, data=data, timeout=DEFAULT_TIMEOUT)
    except requests.RequestException as exc:
        return f"Failed to contact codepad: {exc}"

    if not response.ok:
        return f"Failed to contact codepad: {response.text}"

    soup = BeautifulSoup(response.content, "html.parser")
    output = soup.find("a", attrs={"name": "output"})
    if not output:
        return "Failed to parse the result page."

    try:
        result_div = output.find_next("div")
        result = result_div.table.tr.td.find_next("td").div.pre.text
    except AttributeError:
        return "Failed to parse the result page."

    return f"```\n{result.strip('\n ')}\n```"


class CodeBot(BotPlugin):
    """Execute code snippets remotely via codepad."""

    @botcmd
    def python(self, _, args):
        """Execute a Python expression. Example: !python print(list(range(10)))"""
        return scrape_codepad(args)

    @botcmd
    def c(self, _, args):
        """Execute a C expression."""
        return scrape_codepad(args, lang="C")

    @botcmd
    def cpp(self, _, args):
        """Execute a C++ expression."""
        return scrape_codepad(args, lang="C++")

    @botcmd
    def php(self, _, args):
        """Execute a PHP expression."""
        return scrape_codepad(args, lang="PHP")

    @botcmd
    def perl(self, _, args):
        """Execute a Perl expression."""
        return scrape_codepad(args, lang="Perl")

    @botcmd
    def tcl(self, _, args):
        """Execute a Tcl expression."""
        return scrape_codepad(args, lang="Tcl")

    @botcmd
    def lua(self, _, args):
        """Execute a Lua expression."""
        return scrape_codepad(args, lang="Lua")
