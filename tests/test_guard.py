import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import p3p  # noqa: E402


def write(tmp, name, text):
    p = Path(tmp) / name
    p.write_text(text, encoding="utf-8")
    return p


class SourceViolationTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_clean_c_is_accepted(self):
        p = write(self.tmp, "ok.c", "int f(int a) { return a + 1; }\n")
        self.assertEqual(p3p.source_violations(p), [])

    def test_s_file_rejected(self):
        p = write(self.tmp, "leaf.s", ".globl f\nf:\n  jr $ra\n  nop\n")
        self.assertTrue(p3p.source_violations(p))

    def test_capital_S_rejected(self):
        p = write(self.tmp, "leaf.S", "nop\n")
        self.assertTrue(p3p.source_violations(p))

    def test_inline_asm_rejected(self):
        for kw in ("__asm__", "__asm", "asm"):
            p = write(self.tmp, "a.c", f'int f(void) {{ {kw} volatile("nop"); return 0; }}\n')
            self.assertTrue(p3p.source_violations(p), kw)

    def test_toplevel_asm_with_word_rejected(self):
        p = write(self.tmp, "a.c", '__asm__(".word 0x03e00008\\n.word 0\\n");\n')
        self.assertTrue(p3p.source_violations(p))

    def test_register_asm_rejected(self):
        p = write(self.tmp, "a.c", 'int f(void) { register int x asm("v1"); return x; }\n')
        self.assertTrue(p3p.source_violations(p))

    def test_asm_in_comment_or_string_ok(self):
        p = write(self.tmp, "a.c",
                  '// no usar asm aquí\n/* __asm__ tampoco */\n'
                  'const char *s = "asm volatile";\nint f(void) { return 0; }\n')
        self.assertEqual(p3p.source_violations(p), [])

    def test_include_of_asm_file_rejected(self):
        p = write(self.tmp, "a.c", '#include "leaf.s"\nint f(void) { return 0; }\n')
        self.assertTrue(p3p.source_violations(p))

    def test_normal_include_ok(self):
        p = write(self.tmp, "a.c", '#include <stdint.h>\n#include "types.h"\nint f(void) { return 0; }\n')
        self.assertEqual(p3p.source_violations(p), [])

    def test_reports_line_number(self):
        p = write(self.tmp, "a.c", "int a;\nint b;\nvoid f(void) { asm(\"nop\"); }\n")
        self.assertIn(":3:", p3p.source_violations(p)[0])

    def test_check_symbol_rejects_before_compiling(self):
        write(self.tmp, "leaf.s", "nop\n")
        old_root = p3p.ROOT
        p3p.ROOT = Path(self.tmp)
        try:
            sym = {"name": "f", "addr": 0, "size": 4, "src": "leaf.s"}
            ok, lines = p3p.check_symbol({"toolchain": {}}, b"", [], sym)
        finally:
            p3p.ROOT = old_root
        self.assertEqual(ok, p3p.REJECTED)
        self.assertTrue(any(".c" in ln for ln in lines))


if __name__ == "__main__":
    unittest.main()
