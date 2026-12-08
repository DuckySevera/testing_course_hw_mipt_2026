import allure
from playwright.sync_api import Page

from components.base_component import BaseComponent


class DynamicTableComponent(BaseComponent):
    """WAI-ARIA table component resilient to shuffled column and row order."""

    def __init__(self, page: Page) -> None:
        super().__init__(page, page.locator("div[role='table'][aria-label='Tasks']"))
        self._headers = self._root.locator("span[role='columnheader']")
        self._data_rows = self._root.locator("div[role='row']:has(span[role='cell'])")

    @allure.step("Read table column headers")
    def get_headers(self) -> list[str]:
        self._headers.first.wait_for(state="visible")
        return [text.strip() for text in self._headers.all_inner_texts()]

    @allure.step("Read all table rows as header-to-value mappings")
    def get_rows(self) -> list[dict[str, str]]:
        headers = self.get_headers()
        rows: list[dict[str, str]] = []
        row_count = self._data_rows.count()
        for index in range(row_count):
            cells = [
                text.strip()
                for text in self._data_rows.nth(index).locator("span[role='cell']").all_inner_texts()
            ]
            if len(cells) != len(headers):
                raise AssertionError(
                    f"Row {index} cell count ({len(cells)}) does not match headers ({len(headers)})"
                )
            rows.append(dict(zip(headers, cells, strict=True)))
        return rows

    @allure.step("Get value for process '{process_name}' in column '{column_name}'")
    def get_cell_value(self, process_name: str, column_name: str) -> str:
        for row in self.get_rows():
            if row.get("Name") == process_name:
                if column_name not in row:
                    raise KeyError(f"Column '{column_name}' not found in headers: {list(row)}")
                return row[column_name]
        raise LookupError(f"Process '{process_name}' not found in dynamic table")
