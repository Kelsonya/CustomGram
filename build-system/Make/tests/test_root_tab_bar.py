"""Source integration guards for the floating root tab bar (UIKit is iOS-only)."""
from pathlib import Path
import unittest


COMPONENTS = Path(__file__).resolve().parents[3] / "submodules/TelegramUI/Components"
BAR = (COMPONENTS / "TabBarComponent/Sources/TabBarComponent.swift").read_text(encoding="utf-8")
LAYOUT = (COMPONENTS / "TabBarLayout/Sources/TabBarItemsLayout.swift").read_text(encoding="utf-8")


class RootTabBarTests(unittest.TestCase):
    def test_root_glass_samples_chat_list_surface_not_selected_screen(self):
        self.assertRegex(BAR, r"self\.platterBackdrop\.backgroundColor = .*component\.theme\.chatList\.backgroundColor")
        self.assertLess(BAR.index("self.addSubview(self.platterBackdrop)"), BAR.index("self.addSubview(self.backgroundContainer)"))
        self.assertIn("setFrame(view: self.platterBackdrop, frame: tabsFrame)", BAR)
        self.assertIn("self.platterBackdrop.isUserInteractionEnabled = false", BAR)

    def test_narrow_portrait_tabs_share_one_content_sized_hit_width(self):
        self.assertIn("if isSystemLayout && component.wgStyle.fitsItems", BAR)
        self.assertIn("tabBarFittedItemsLayout(titleWidths: titleWidths, availableLength: availableLength)", BAR)
        self.assertIn("max(tabBarSystemItemThickness, (titleWidths.max() ?? 0.0) + 16.0)", LAYOUT)
        self.assertIn("x: tabBarInnerInset + CGFloat(index) * width", LAYOUT)
        self.assertIn("width: width, height: tabBarSystemItemThickness", LAYOUT)

    def test_contacts_is_a_retained_tab_candidate_on_build_and_refresh(self):
        root = (COMPONENTS.parent / "Sources/TelegramRootController.swift").read_text(encoding="utf-8")
        self.assertTrue("ContactsController(context: self.context, isTab: true)" in root)
        self.assertIn("controllers.append(contactsTabController)", root)
        self.assertIn("self.contactsTabController = contactsTabController", root)
        self.assertIn("contacts: self.contactsTabController", root)
        self.assertNotIn("contacts: self.contactsController,", root)
