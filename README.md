err-code
========

*This is a plugin for [errbot](https://errbot.io/)
to execute code snippets remotely via codepad.*


Installation
------------

### Using Errbot's `!repos install`

Execute `!repos install errbotio/err-code`.

Dependencies can be installed using `pip install -r requirements.txt` on the command line
or automatically by the bot by setting `AUTOINSTALL_DEPS = True` in your `config.py`.

### Using `pip` (entry point package)

```bash
pip install git+https://github.com/errbotio/err-code.git
```

Errbot will automatically discover the plugin via the `errbot.plugins` entry point.


Usage
-----

Execute `!help Code` to get an overview of available commands.

Supported languages: Python (`!python`), C (`!c`), C++ (`!cpp`), PHP (`!php`), Perl (`!perl`), Tcl (`!tcl`), and Lua (`!lua`).
Snippets are executed remotely via codepad, so nothing is executed on the bot host itself.

### Examples

```text
!python print(list(range(10)))
!c #include <stdio.h> int main(void) { printf("hello\n"); return 0; }
!cpp #include <iostream> int main() { std::cout << "hello\n"; }
!php echo "hello\n";
!perl print "hello\n";
!tcl puts "hello"
!lua print("hello")
```


Testing & Development
---------------------

Requires Python 3.12 or newer.

1. Create a virtual environment and install the plugin with development dependencies:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install ".[dev]"
   ```

2. Run the test suite:

   ```bash
   pytest -v
   ```

3. Run linting, import sorting, and formatting checks (or install the git pre-commit hook):

   ```bash
   ruff check .
   ruff format --check .
   ```

   To run checks automatically before every commit:

   ```bash
   pre-commit install
   pre-commit run --all-files
   ```
