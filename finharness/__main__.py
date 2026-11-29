import os
import subprocess
import sys

# Windows: run in UTF-8 mode (and pass it to the plugin's engine subprocesses), otherwise
# files are read and written as cp1252 and NZ$ / macron text in the packs breaks.
if os.name == "nt" and not sys.flags.utf8_mode:
    os.environ["PYTHONUTF8"] = "1"
    sys.exit(subprocess.call([sys.executable, "-X", "utf8", "-m", "finharness", *sys.argv[1:]]))

from .cli import main  # noqa: E402

sys.exit(main())
