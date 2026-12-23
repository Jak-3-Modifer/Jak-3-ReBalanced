"""Developer checks for the real WWD streaming constraints (not game dependencies)."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]


class ChessModelPackageTests(unittest.TestCase):
    def setUp(self):
        self.names = re.findall(r'"([^"\n]+)"',
                               (ROOT / 'goal_src/jak3/dgos/wwd.gd').read_text())[1:]

    def size(self, name):
        return (ROOT / 'out/jak3/obj' / name).stat().st_size

    def test_texture_pages_fit_the_native_level_record(self):
        header = (ROOT / 'goal_src/jak3/engine/level/level-h.gc').read_text()
        capacity = int(re.search(r'\(loaded-texture-page\s+texture-page\s+(\d+)\)', header)[1])
        self.assertLessEqual(sum(n.startswith('tpage-') for n in self.names), capacity)

    def test_no_duplicate_objects(self):
        self.assertEqual(len(self.names), len(set(self.names)))

    def test_assets_follow_the_shrinking_buffer_contract(self):
        first = next(i for i, n in enumerate(self.names) if n.startswith('tpage-'))
        body = self.names[first:-1]
        last_page = max(i for i, n in enumerate(body) if n.startswith('tpage-'))
        self.assertTrue(all(n.startswith('tpage-') for n in body[:last_page + 1]))
        geometry = body[last_page + 1:]
        sizes = [self.size(n) for n in geometry]
        self.assertEqual(sizes, sorted(sizes, reverse=True))
        self.assertEqual(self.names[-1], 'waswide-vis.go')

    def test_objects_fit_wascity_load_buffers(self):
        # city-tiny-edge allocates two buffers, each #xc8000 bytes. Once the
        # first geometry object links, the next buffer shrinks to that size.
        for name in self.names:
            self.assertLessEqual(self.size(name) + 64, 0xC8000, name)


if __name__ == '__main__':
    unittest.main()
