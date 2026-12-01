import logging
import unittest

from testing.validation import select_item_index_and_id, assert_labels, validate_back, PlacesPanel, assert_list_item
from views.outfittingview import ADDITIONAL_ITEMS_ID, NO_INTERSECTION_ID, ADDITIONAL_ITEMS_INDEX

BURST_LASER_QUALITIES = ['1 Foxtrot Fixed',
              '1 Golf Turreted',
              '1 Golf Gimballed',
              '2 Foxtrot Turreted',
              '2 Echo Fixed',
              '2 Foxtrot Gimballed',
              '3 Echo Turreted',
              '3 Delta Fixed',
              '3 Echo Gimballed',
              '4 Echo Fixed',
              '4 Echo Gimballed']


class OutfittingTestCase(unittest.TestCase):
    def setUp(self):
        self.places_panel = None
        logging.basicConfig(level=logging.DEBUG, format='%(asctime)s %(levelname)s %(name)s %(message)s')


    def tearDown(self) -> None:
        self.places_panel.stop()


    def test_outfitting(self):
        self.places_panel = PlacesPanel(self, "outfitting")
        panel = self.places_panel.panel
        view_items = self.places_panel.view_items

        selection_history = []

        title = "Outfitting"
        category_items = select_item_index_and_id(self, self.places_panel, "Places", "Places", 5,
                                                  title, title,
                                                  None, None, view_items, selection_history, title, "", footer_hint="Waiting for list of outfitting parts")
        assert_labels(self, category_items,
                      ["Hardpoint", "Utility Mount", "Optional Internal", "Core Internal", "Armour",
                       "Personal Equipment"])

        parts_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts Categories",
                                               1, "Utility Mount", "Utility Mount",
                                               None, None, category_items, selection_history, title, "Utility Mount")
        assert_list_item(self, parts_items[0], "Outfitting Parts", "13", "Caustic Sink Launcher", None, None)

        quality_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts",
                                                 3, "33", "Frame Shift Wake Scanner", None,
                                                 None, parts_items, selection_history,
                                                 title, "Utility Mount / Frame Shift Wake Scanner",
                                                 footer_hint="Waiting for available Frame Shift Wake Scanner information",
                                                 original_index=33)

        assert_labels(self, quality_items, ['0 Alpha', '0 Bravo', '0 Charlie', '0 Delta', '0 Echo'])
        self.assertEqual("1,097,100 Cr", quality_items[0].value)

        location_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Quality", 3,
                                                  "4", '0 Delta', None, "40,630 Cr",
                                                  quality_items, selection_history, title, "Utility Mount / Frame Shift Wake Scanner",
                                                  footer_hint="Waiting for locations selling Frame Shift Wake Scanner 0 Delta")
        location = location_items[0]
        assert_list_item(self, location, "Outfitting Location", ADDITIONAL_ITEMS_ID,
                         "Add an additional item", None,
                         None)

        location = location_items[1]
        assert_list_item(self, location, "Outfitting Location", "1",
                         "Chonti - Hadid Vision", "Pad=L, Surface=N",
                         "19 ly + 24 ls")

        # Verify that the default selected items after going back are what was set before selecting the child view
        validate_back(self, panel, selection_history)

        self.places_panel.client.validate()


    # Verify the price and that the navigation that skips the quality screen works
    def test_outfitting_armor(self):
        self.places_panel = PlacesPanel(self, "outfitting_armor")
        panel = self.places_panel.panel
        view_items = self.places_panel.view_items
        title = "Outfitting"

        selection_history = []

        category_items = select_item_index_and_id(self, self.places_panel, "Places", "Places", 5,
                                                       "Outfitting", "Outfitting",
                                                       None, None, view_items, selection_history,
                                                        title, "",
                                                  footer_hint="Waiting for list of outfitting parts")
        assert_labels(self, category_items,
                      ["Hardpoint", "Utility Mount", "Optional Internal", "Core Internal", "Armour",
                       "Personal Equipment"])

        parts_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts Categories",
                                               4, "Armour", "Armour",
                                               None, None, category_items, selection_history,
                                               title, "Armour")

        location_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts",
                                                  1, "56", "Military Grade Composite",
                                                  None, None, parts_items, selection_history, title,
                                                  "Armour / Military Grade Composite / 80,320 Cr", original_index=56,
                                                  footer_hint="Waiting for available Military Grade Composite information")
        location = location_items[1]
        assert_list_item(self, location, "Outfitting Location", "1", "Chonti - Hadid Vision", "Pad=L, Surface=N", "19 ly + 24 ls")

        # Verify that the default selected items after going back are what was set before selecting the child view
        validate_back(self, panel, selection_history)

        self.places_panel.client.validate()


    def test_outfitting_nested(self):
        self.places_panel = PlacesPanel(self, "outfitting_nested")
        panel = self.places_panel.panel
        view_items = self.places_panel.view_items

        selection_history = []

        title = "Outfitting"
        category_items = select_item_index_and_id(self, self.places_panel, "Places", "Places", 5,
                                                  title, title,
                                                  None, None, view_items, selection_history, title, "", footer_hint="Waiting for list of outfitting parts")
        assert_labels(self, category_items,
                      ["Hardpoint", "Utility Mount", "Optional Internal", "Core Internal", "Armour",
                       "Personal Equipment"])

        parts_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts Categories",
                                               1, "Utility Mount", "Utility Mount",
                                               None, None, category_items, selection_history, title, "Utility Mount")
        assert_list_item(self, parts_items[0], "Outfitting Parts", "13", "Caustic Sink Launcher", None, None)

        quality_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts",
                                                 3, "33", "Frame Shift Wake Scanner", None,
                                                 None, parts_items, selection_history,
                                                 title, "Utility Mount / Frame Shift Wake Scanner",
                                                 footer_hint="Waiting for available Frame Shift Wake Scanner information",
                                                 original_index=33)

        assert_labels(self, quality_items, ['0 Alpha', '0 Bravo', '0 Charlie', '0 Delta', '0 Echo'])
        self.assertEqual("1,097,100 Cr", quality_items[0].value)

        location_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Quality", 3,
                                                  "4", '0 Delta', None, "40,630 Cr",
                                                  quality_items, selection_history, title, "Utility Mount / Frame Shift Wake Scanner",
                                                  footer_hint="Waiting for locations selling Frame Shift Wake Scanner 0 Delta")
        location = location_items[0]
        assert_list_item(self, location, "Outfitting Location", ADDITIONAL_ITEMS_ID,
                         "Add an additional item", None,
                         None)

        location = location_items[1]
        assert_list_item(self, location, "Outfitting Location", "1",
                         "Chonti - Hadid Vision", "Pad=L, Surface=N",
                         "19 ly + 24 ls")

        nested_category_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Location", 0,
                                                         ADDITIONAL_ITEMS_ID, 'Add an additional item', None, None,
                                                         location_items, selection_history, title,
                                                  "Frame Shift Wake Scanner",
                                                         footer_hint="Waiting for list of outfitting parts",
                                                         original_index=ADDITIONAL_ITEMS_INDEX)

        assert_labels(self, nested_category_items,
                      ["Hardpoint", "Utility Mount", "Optional Internal", "Core Internal", "Armour",
                       "Personal Equipment"])

        nested_parts_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts Categories",
                                               0, "Hardpoint", "Hardpoint",
                                               None, None, nested_category_items, selection_history, title, "Frame Shift Wake Scanner / Hardpoint")
        assert_list_item(self, nested_parts_items[0], "Outfitting Parts", "1", "AX Missile Rack", None, None)

        nested_quality_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts",
                                                 5, "9", "Burst Laser", None,
                                                 None, nested_parts_items, selection_history,
                                                 title, "Frame Shift Wake Scanner / Hardpoint / Burst Laser",
                                                 footer_hint="Waiting for available Burst Laser information",
                                                 original_index=9)

        assert_labels(self, nested_quality_items, BURST_LASER_QUALITIES)
        self.assertEqual("4,400 Cr", nested_quality_items[0].value)

        nested_location_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Quality", 9,
                                                  "10", '4 Echo Fixed', None, "281,600 Cr",
                                                  nested_quality_items, selection_history, title,
                                                  "Frame Shift Wake Scanner / Hardpoint / Burst Laser",
                                                  footer_hint="Waiting for locations selling Burst Laser 4 Echo Fixed")

        # Bennett Dock has a suffix for a weapon discount in the second search result, but not in the first
        expected_location_labels = ['Add an additional item', 'HIP 73408 - Bennett Dock (-20% weapon discount)', 'Col 285 Sector IT-Z a43-6 - Farpoint Station',
                  'Nungk - Shawl Depot']
        assert_labels(self, nested_location_items, expected_location_labels)

        # Verify that the default selected items after going back are what was set before selecting the child view
        validate_back(self, panel, selection_history)

        self.places_panel.client.validate()

    def test_outfitting_nested_no_intersection(self):
        self.places_panel = PlacesPanel(self, "outfitting_nested_no_intersection")
        panel = self.places_panel.panel
        view_items = self.places_panel.view_items

        selection_history = []

        title = "Outfitting"
        category_items = select_item_index_and_id(self, self.places_panel, "Places", "Places", 5,
                                                  title, title,
                                                  None, None, view_items, selection_history, title, "",
                                                  footer_hint="Waiting for list of outfitting parts")
        assert_labels(self, category_items,
                      ["Hardpoint", "Utility Mount", "Optional Internal", "Core Internal", "Armour",
                       "Personal Equipment"])

        parts_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts Categories",
                                               1, "Utility Mount", "Utility Mount",
                                               None, None, category_items, selection_history, title,
                                               "Utility Mount")
        assert_list_item(self, parts_items[0], "Outfitting Parts", "13", "Caustic Sink Launcher", None, None)

        quality_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts",
                                                 3, "33", "Frame Shift Wake Scanner", None,
                                                 None, parts_items, selection_history,
                                                 title, "Utility Mount / Frame Shift Wake Scanner",
                                                 footer_hint="Waiting for available Frame Shift Wake Scanner information",
                                                 original_index=33)

        assert_labels(self, quality_items, ['0 Alpha', '0 Bravo', '0 Charlie', '0 Delta', '0 Echo'])
        self.assertEqual("1,097,100 Cr", quality_items[0].value)

        location_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Quality", 3,
                                                  "4", '0 Delta', None, "40,630 Cr",
                                                  quality_items, selection_history, title,
                                                  "Utility Mount / Frame Shift Wake Scanner",
                                                  footer_hint="Waiting for locations selling Frame Shift Wake Scanner 0 Delta")
        location = location_items[0]
        assert_list_item(self, location, "Outfitting Location", ADDITIONAL_ITEMS_ID,
                         "Add an additional item", None,
                         None)

        location = location_items[1]
        assert_list_item(self, location, "Outfitting Location", "1",
                         "Chonti - Hadid Vision", "Pad=L, Surface=N",
                         "19 ly + 24 ls")

        nested_category_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Location",
                                                         0,
                                                         ADDITIONAL_ITEMS_ID, 'Add an additional item', None, None,
                                                         location_items, selection_history, title,
                                                         "Frame Shift Wake Scanner",
                                                         footer_hint="Waiting for list of outfitting parts",
                                                         original_index=ADDITIONAL_ITEMS_INDEX)

        assert_labels(self, nested_category_items,
                      ["Hardpoint", "Utility Mount", "Optional Internal", "Core Internal", "Armour",
                       "Personal Equipment"])

        nested_parts_items = select_item_index_and_id(self, self.places_panel, "Places",
                                                      "Outfitting Parts Categories",
                                                      0, "Hardpoint", "Hardpoint",
                                                      None, None, nested_category_items, selection_history, title,
                                                      "Frame Shift Wake Scanner / Hardpoint")
        assert_list_item(self, nested_parts_items[0], "Outfitting Parts", "1", "AX Missile Rack", None, None)

        nested_quality_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts",
                                                        5, "9", "Burst Laser", None,
                                                        None, nested_parts_items, selection_history,
                                                        title, "Frame Shift Wake Scanner / Hardpoint / Burst Laser",
                                                        footer_hint="Waiting for available Burst Laser information",
                                                        original_index=9)

        assert_labels(self, nested_quality_items, BURST_LASER_QUALITIES)
        self.assertEqual("4,400 Cr", nested_quality_items[0].value)

        nested_location_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Quality", 9,
                                                         "10", '4 Echo Fixed', None, "281,600 Cr",
                                                         nested_quality_items, selection_history, title,
                                                         "Frame Shift Wake Scanner / Hardpoint / Burst Laser",
                                                         footer_hint="Waiting for locations selling Burst Laser 4 Echo Fixed")

        self.assertEqual(1, len(nested_location_items))
        location = nested_location_items[0]
        assert_list_item(self, location, "Outfitting Location", NO_INTERSECTION_ID,
                         "There were no stations that were included in the search results for all of the selected items",
                         "Other stations further away may offer all of the items",
                         None)

        # Verify that the default selected items after going back are what was set before selecting the child view
        validate_back(self, panel, selection_history)

        self.places_panel.client.validate()

    def test_outfitting_armor_nested(self):
        self.places_panel = PlacesPanel(self, "outfitting_armor_nested")
        panel = self.places_panel.panel
        view_items = self.places_panel.view_items

        selection_history = []

        title = "Outfitting"
        category_items = select_item_index_and_id(self, self.places_panel, "Places", "Places", 5,
                                                  title, title,
                                                  None, None, view_items, selection_history, title, "", footer_hint="Waiting for list of outfitting parts")
        assert_labels(self, category_items,
                      ["Hardpoint", "Utility Mount", "Optional Internal", "Core Internal", "Armour",
                       "Personal Equipment"])

        parts_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts Categories",
                                               4, "Armour", "Armour",
                                               None, None, category_items, selection_history,
                                               title, "Armour")

        location_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts",
                                                  1, "56", "Military Grade Composite",
                                                  None, None, parts_items, selection_history, title,
                                                  "Armour / Military Grade Composite / 80,320 Cr", original_index=56,
                                                  footer_hint="Waiting for available Military Grade Composite information")

        location = location_items[0]
        assert_list_item(self, location, "Outfitting Location", ADDITIONAL_ITEMS_ID,
                         "Add an additional item", None,
                         None)

        location = location_items[1]
        assert_list_item(self, location, "Outfitting Location", "1",
                         "Chonti - Hadid Vision", "Pad=L, Surface=N",
                         "19 ly + 24 ls")

        nested_category_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Location", 0,
                                                         ADDITIONAL_ITEMS_ID, 'Add an additional item', None, None,
                                                         location_items, selection_history, title,
                                                  "Military Grade Composite",
                                                         footer_hint="Waiting for list of outfitting parts",
                                                         original_index=ADDITIONAL_ITEMS_INDEX)

        assert_labels(self, nested_category_items,
                      ["Hardpoint", "Utility Mount", "Optional Internal", "Core Internal", "Armour",
                       "Personal Equipment"])

        nested_parts_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts Categories",
                                               0, "Hardpoint", "Hardpoint",
                                               None, None, nested_category_items, selection_history, title, "Military Grade Composite / Hardpoint")
        assert_list_item(self, nested_parts_items[0], "Outfitting Parts", "1", "AX Missile Rack", None, None)

        nested_quality_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Parts",
                                                 5, "9", "Burst Laser", None,
                                                 None, nested_parts_items, selection_history,
                                                 title, "Military Grade Composite / Hardpoint / Burst Laser",
                                                 footer_hint="Waiting for available Burst Laser information",
                                                 original_index=9)

        assert_labels(self, nested_quality_items, BURST_LASER_QUALITIES)
        self.assertEqual("4,400 Cr", nested_quality_items[0].value)

        nested_location_items = select_item_index_and_id(self, self.places_panel, "Places", "Outfitting Quality", 9,
                                                  "10", '4 Echo Fixed', None, "281,600 Cr",
                                                  nested_quality_items, selection_history, title,
                                                  "Military Grade Composite / Hardpoint / Burst Laser",
                                                  footer_hint="Waiting for locations selling Burst Laser 4 Echo Fixed")

        # Bennett Dock has a suffix for a weapon discount in the second search result, but not in the first
        expected_location_labels = ['Add an additional item', 'HIP 73408 - Bennett Dock (-20% weapon discount)', 'Col 285 Sector IT-Z a43-6 - Farpoint Station',
                  'Nungk - Shawl Depot']
        assert_labels(self, nested_location_items, expected_location_labels)

        # Verify that the default selected items after going back are what was set before selecting the child view
        validate_back(self, panel, selection_history)

        self.places_panel.client.validate()

if __name__ == '__main__':
    unittest.main()
