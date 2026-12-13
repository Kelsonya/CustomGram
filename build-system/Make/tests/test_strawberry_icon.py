import json
from pathlib import Path
import unittest


class StrawberryIconTests(unittest.TestCase):
    def test_primary_artwork_is_the_strawberry_console(self):
        root = Path(__file__).resolve().parents[3] / 'Telegram/Telegram-iOS/CustomGram.icon'
        icon = json.loads((root / 'icon.json').read_text(encoding='utf-8'))
        layers = [layer['image-name'] for group in icon['groups'] for layer in group['layers']]
        self.assertEqual(layers, ['StrawberryMilk.png'])
        self.assertTrue((root / 'Assets' / layers[0]).is_file())
