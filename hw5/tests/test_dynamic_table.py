import re

import allure
import pytest

from data import EXPECTED_TABLE_COLUMNS, EXPECTED_TABLE_PROCESSES
from pages import PageFactory

CPU_PERCENT_PATTERN = re.compile(r"^\d+(\.\d+)?%$")


@allure.epic("UI Testing Playground")
@allure.feature("Dynamic Table")
class TestDynamicTable:
    @pytest.mark.positive
    @pytest.mark.dynamic_table
    @allure.story("Chrome CPU verification")
    @allure.title("Chrome CPU cell value in dynamic table matches the yellow warning label")
    def test_chrome_cpu_matches_warning_label(self, pages: PageFactory) -> None:
        dynamic_table_page = pages.home().open().open_dynamic_table()

        assert dynamic_table_page.heading_text == "Dynamic Table"
        table_cpu = dynamic_table_page.get_chrome_cpu_from_table()
        expected_cpu = dynamic_table_page.get_expected_chrome_cpu()

        assert CPU_PERCENT_PATTERN.match(table_cpu), f"Unexpected CPU format: {table_cpu!r}"
        assert table_cpu == expected_cpu
        dynamic_table_page.attach_screenshot("Dynamic Table Chrome CPU match")

    @pytest.mark.positive
    @pytest.mark.dynamic_table
    @allure.story("Resilience to shuffled columns and rows")
    @allure.title("Chrome CPU stays consistent across multiple page reloads with shuffled DOM")
    def test_chrome_cpu_consistent_across_reloads(self, pages: PageFactory) -> None:
        dynamic_table_page = pages.dynamic_table().open()

        for iteration in range(1, 4):
            with allure.step(f"Verify table consistency on load #{iteration}"):
                headers = dynamic_table_page.table.get_headers()
                assert set(headers) == EXPECTED_TABLE_COLUMNS

                table_cpu = dynamic_table_page.get_chrome_cpu_from_table()
                expected_cpu = dynamic_table_page.get_expected_chrome_cpu()
                assert CPU_PERCENT_PATTERN.match(table_cpu)
                assert table_cpu == expected_cpu

            if iteration < 3:
                dynamic_table_page.reload()

    @pytest.mark.positive
    @pytest.mark.dynamic_table
    @allure.story("Table structure integrity")
    @allure.title("Dynamic table displays all expected processes, columns, and valid CPU percentages")
    def test_table_contains_all_expected_columns_and_processes(self, pages: PageFactory) -> None:
        dynamic_table_page = pages.dynamic_table().open()

        headers = dynamic_table_page.table.get_headers()
        rows = dynamic_table_page.table.get_rows()

        assert set(headers) == EXPECTED_TABLE_COLUMNS
        assert {row["Name"] for row in rows} == EXPECTED_TABLE_PROCESSES
        for row in rows:
            assert CPU_PERCENT_PATTERN.match(row["CPU"]), (
                f"Invalid CPU value for {row['Name']}: {row['CPU']!r}"
            )
            assert all(value for value in row.values()), f"Empty cell found in row: {row}"
