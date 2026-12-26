import py_compile
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "openapi_to_mcp_lite.py"
SAMPLE = ROOT / "sample-petstore-openapi.json"


class TestLiteConverter(unittest.TestCase):
    def test_generates_read_only_get_tools(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "server.py"
            res = subprocess.run(
                [sys.executable, str(CLI), "--input", str(SAMPLE), "--output", str(out)],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("2 tool(s)", res.stdout)
            py_compile.compile(str(out), doraise=True)
            src = out.read_text(encoding="utf-8")
            self.assertIn("def listpets(", src)
            self.assertIn("def getpetbyid(", src)
            self.assertNotIn("def createpet(", src)
            self.assertNotIn("def deletepet(", src)


if __name__ == "__main__":
    unittest.main()
