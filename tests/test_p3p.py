import struct
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import p3p  # noqa: E402


def words(*ws):
    return b"".join(struct.pack("<I", w) for w in ws)


class CompareTests(unittest.TestCase):
    def test_identical(self):
        a = words(0x03E00008, 0x00000000)
        ok, lines = p3p.compare(a, a, [])
        self.assertTrue(ok)
        self.assertEqual(lines, [])

    def test_real_difference(self):
        ok, lines = p3p.compare(words(0x24020001), words(0x24020002), [])
        self.assertFalse(ok)
        self.assertEqual(len(lines), 1)

    def test_jal_target_is_masked(self):
        # jal con destinos distintos, relocación R_MIPS_26 -> debe coincidir
        orig = words(0x0C000100)
        mine = words(0x0C000000)
        ok, _ = p3p.compare(orig, mine, [(0, 4)])
        self.assertTrue(ok)

    def test_jal_opcode_still_compared(self):
        # j (0x08...) vs jal (0x0C...): el opcode NO se enmascara
        ok, _ = p3p.compare(words(0x0C000100), words(0x08000100), [(0, 4)])
        self.assertFalse(ok)

    def test_hi_lo_masked(self):
        orig = words(0x3C040880, 0x24841234)  # lui / addiu con valores finales
        mine = words(0x3C040000, 0x24840000)  # sin relocar
        ok, _ = p3p.compare(orig, mine, [(0, 5), (4, 6)])
        self.assertTrue(ok)

    def test_size_mismatch(self):
        ok, lines = p3p.compare(words(1, 2), words(1), [])
        self.assertFalse(ok)
        self.assertIn("tamaño", lines[0])

    def test_unknown_reloc_warns(self):
        ok, lines = p3p.compare(words(0x11111111), words(0x22222222), [(0, 99)])
        self.assertTrue(ok)
        self.assertTrue(any("desconocida" in l for l in lines))


class EbootTests(unittest.TestCase):
    def _fake_elf(self):
        # ELF32 LE mínimo con un PT_LOAD: vaddr 0x100, offset 0x80, 8 bytes
        hdr = bytearray(0x80)
        hdr[0:4] = b"\x7fELF"
        struct.pack_into("<I", hdr, 0x1C, 0x34)           # e_phoff
        struct.pack_into("<HH", hdr, 0x2A, 32, 1)         # e_phentsize, e_phnum
        struct.pack_into("<8I", hdr, 0x34, 1, 0x80, 0x100, 0x100, 8, 8, 5, 4)
        return bytes(hdr) + bytes(range(8))

    def test_read_original(self):
        data = self._fake_elf()
        segs = p3p.read_segments(data)
        self.assertEqual(len(segs), 1)
        self.assertEqual(p3p.read_original(data, segs, 0x104, 4), bytes([4, 5, 6, 7]))

    def test_out_of_range(self):
        data = self._fake_elf()
        segs = p3p.read_segments(data)
        with self.assertRaises(SystemExit):
            p3p.read_original(data, segs, 0x200, 4)

    def test_parse_symbols(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("# comentario\nfoo 0x100 0x10 src/a.c\nbar 0x200 8\n")
        syms = p3p.parse_symbols(f.name)
        self.assertEqual(syms[0], {"name": "foo", "addr": 0x100, "size": 0x10, "src": "src/a.c"})
        self.assertIsNone(syms[1]["src"])


if __name__ == "__main__":
    unittest.main()
