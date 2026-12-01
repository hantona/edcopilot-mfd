import pricelookup
from baseview.delegatingview import DelegatingView
from baseview.view import View
from data.outfittingcategories import outfitting_categories
from items.listitem import ListItem
from baseview.dataview import DataView
from baseview.nestedsearchview import NestedSearchView
from views.locationview import LocationView

# An index for the 'Add additional items' menu added to the start of the location results
# The location searches only return 75 entries, so this should not conflict with any results
ADDITIONAL_ITEMS_INDEX = 999999

ADDITIONAL_ITEMS_ID = "ADD_ADDITIONAL_ITEM"
NO_INTERSECTION_ID = "NO_INTERSECTION"


def contains_nested_outfitting(view):
    """Search down a vies's child delegation chain to see if there is another nested outfitting view"""
    child_view = view.get_delegate()
    nested_outfitting_view = None
    while child_view is not None and nested_outfitting_view is None:
        if isinstance(child_view, NestedOutfittingLocationView):
            nested_outfitting_view = child_view
        elif isinstance(child_view, DelegatingView):
            child_view = child_view.get_delegate()
        else:
            child_view = None

    if nested_outfitting_view:
        return nested_outfitting_view.nested_search_view is not None
    else:
        return False


# Outfitting -> <LMDetail>89|Prismatic Shield Generator
# Outfitting:Prismatic Shield Generator  -> <LTDetail>1~1 Alpha
# <switchTo:#2:SelectCoordButton:1:endSwitch> ->
#       <LOStructure>NumSelector|SystemAndStation|Spacer2|PlatformSize|Spacer2|
#                    SpaceOrPlanet|Spacer2|StarDistance|Spacer2|Distance
#       <LOResults>1|Gendalla (Clervoy City) (-20% Cargo racks, Hull reinforcements discount)|L|N|91|17.52
# <switchTo:BookmarkButtonSelect:OnClickBookmarkLabel:Gendalla:endSwitch>

class OutfittingView(NestedSearchView):
    """The top level outfitting view"""
    def __init__(self, journal_watcher):
        super().__init__("Outfitting", OutfittingPartsList(), self.outfitting_quality_or_location_factory,
                         search_by_label=True,categories=outfitting_categories)
        self.journal_watcher = journal_watcher

    def outfitting_quality_or_location_factory(self, part_name, search_label):
        return OutfittingQualityOrLocation(self.journal_watcher, part_name, search_label)

    def include_category_in_subtitle(self):
        # Only show the item category for the current search to avoid truncating the subtitle
        return not contains_nested_outfitting(self)


class OutfittingPartsList(DataView):
    def __init__(self):
        super().__init__("Outfitting Parts", "ShipOutfitting", "LM",
                         display_message="Waiting for list of outfitting parts")

    def convert_data_to_item(self, data, index):
        data_parts = data.split("|")
        if len(data_parts) != 2:
            self.log.error(f"Outfitting parts data was in an unexpected format: {data}")
            return None
        item_id = data_parts[0]
        label = data_parts[1]
        return  ListItem(self.view_id, item_id, label, None, None, index)


class OutfittingQualityOrLocation(DelegatingView):
    """Display an item quality selector or a list of locations based on the data received

    An outfitting query for a specific part usually returns a list of grades to choose from.
    If there is only one grade for an item, the locations are returned instead.
    """
    def __init__(self, journal_watcher, part_name, search_label):
        self.journal_watcher = journal_watcher
        self.part_name = part_name
        self.search_label = search_label
        self.quality = OutfittingQualityView(self.journal_watcher, self.part_name, self.search_label)
        self.location = NestedOutfittingLocationView(self.journal_watcher, self.part_name, "", "")
        super().__init__("OutfittingQualityOrLocation", [self.quality, self.location])

        self.quality_data_seen = False
        self.location_data_seen = False


    def get_delegate(self) -> View:
        # The view will initially behave like a quality view.
        # If the item search query returns location information instead of a list of qualities for the item, use the location view to display the data.
        if self.location_data_seen:
            return self.location
        else:
            return self.quality


    def add_data(self, data_type, data):
        if self.quality.can_accept_data(data_type):
            self.quality_data_seen = True
        if not self.quality_data_seen and self.location.can_accept_data(data_type):
            self.location_data_seen = True
        super().add_data(data_type, data)


    def can_accept_data(self, data_type):
        return self.quality.can_accept_data(data_type) or self.location.can_accept_data(data_type)


    def get_view_items(self):
        delegate = self.get_delegate()
        return delegate.get_view_items()


    def get_subtitle_list(self):
        ship_type = self.journal_watcher.get_ship_type()
        subtitle_list = []
        hide_price = contains_nested_outfitting(self)
        if not hide_price:
            # Only show the armor price when viewing the locations for the armor, not when adding another item
            price = pricelookup.find_armor_price(self.part_name, ship_type)
            if price:
                subtitle_list.append(price)

        subtitle_list.extend(self.get_delegate().get_subtitle_list())

        return subtitle_list


class OutfittingQualityView(NestedSearchView):
    """Display available qualities for an item and the locations when a quality is selected"""
    def __init__(self, journal_watcher, part_name, _search_label):
        self.journal_watcher = journal_watcher
        self.part_name = part_name
        super().__init__("Outfitting Quality", OutfittingQualityList(journal_watcher, self.part_name),
                        self.location_factory)

    def location_factory(self, search, search_label):
        return NestedOutfittingLocationView(self.journal_watcher, self.part_name, search, search_label)

    def get_subtitle_list(self):
        if self.active_view:
            return self.active_view.get_subtitle_list()
        else:
            return []


class OutfittingQualityList(DataView):
    """Display a list of qualities that an item is available in"""
    def __init__(self, journal_watcher, part_name):
        super().__init__("Outfitting Quality", "Outfitting", "LT", display_item=(part_name + "~"))
        self.journal_watcher = journal_watcher
        self.display_message = f"Waiting for available {part_name} information"
        self.part_name = part_name

    def convert_data_to_item(self, data, index):
        data_parts = data.split("~")
        if len(data_parts) != 2:
            self.log.error(f"Outfitting quality data in an unexpected format: {data}")
            return None
        item_id = data_parts[0]
        label = data_parts[1]

        ship_type = self.journal_watcher.get_ship_type()
        value = pricelookup.find_price(self.part_name, label, ship_type)

        return  ListItem(self.view_id, item_id, label, None, value, index)


class NestedOutfittingLocationView(DelegatingView):
    """Displays outfitting location search results or a nested outfitting search"""
    def __init__(self, journal_watcher, part_name, quality_list_index, quality_label):
        self.location_view = OutfittingLocationView(part_name, quality_list_index, quality_label)
        super().__init__("Nested Outfitting Location", [self.location_view])
        self.journal_watcher = journal_watcher
        self.nested_search_view = None
        self.switched_view = False

    def get_delegate(self) -> View | None:
        return self.nested_search_view or self.location_view

    def select_item(self, item_id):
        if item_id == ADDITIONAL_ITEMS_ID:
            self.nested_search_view = OutfittingView(journal_watcher=self.journal_watcher)
            self.nested_search_view.parent = self
            self.nested_search_view.activate_view()
            self.switched_view = True
            self.view_items = []
            return True
        elif item_id == NO_INTERSECTION_ID:
            return False
        else:
            return super().select_item(item_id)


    def back(self):
        if self.nested_search_view:
            back_handled = self.nested_search_view.back()
            if not back_handled:
                self.nested_search_view = None
                back_handled = True
                self.switched_view = True
        else:
            back_handled = self.location_view.back()

        return back_handled


    def build_items(self):
        updated = self.switched_view
        if self.nested_search_view is None:
            updated |= self.location_view.build_items()
            unfiltered_items = self.location_view.get_view_items().copy()
            self.view_items = self.intersect_parent(unfiltered_items)
            if self.view_items:
                first_item = self.view_items[0]
                if first_item.item_id != ADDITIONAL_ITEMS_ID:
                    self.view_items.insert(0, ListItem(first_item.view_id, ADDITIONAL_ITEMS_ID, "Add an additional item", None,
                                                       None, ADDITIONAL_ITEMS_INDEX))
            elif unfiltered_items:
                first_item = unfiltered_items[0]
                self.view_items = [ListItem(first_item.view_id, NO_INTERSECTION_ID,
                                            "There were no stations that were included in the search results for all of the selected items",
                                            "Other stations further away may offer all of the items", None, 1)]
        else:
            updated |= self.nested_search_view.build_items()
            self.view_items = self.nested_search_view.get_view_items().copy()
        return updated


    def intersect_parent(self, items):
        parent_locations = self.parent

        while parent_locations is not None and not isinstance(parent_locations, NestedOutfittingLocationView):
            parent_locations = parent_locations.parent

        if parent_locations is None:
            return items
        else:
            parent_items = parent_locations.location_view.get_view_items()
            parent_system_station = [item.system + '-' + item.station for item in parent_items]
            return [item for item in items if (item.system + '-' + item.station) in parent_system_station]


    def get_subtitle_list(self):
        if self.nested_search_view is not None:
            return self.nested_search_view.get_subtitle_list()
        else:
            return self.location_view.get_subtitle_list()


class OutfittingLocationView(LocationView):
    def __init__(self, part_name, quality_list_index, quality_label):
        super().__init__("Outfitting Location","SelectCoordButton", quality_list_index,
                         f"Waiting for locations selling {part_name} {quality_label}")

