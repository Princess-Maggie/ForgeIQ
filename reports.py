
from io import BytesIO
from datetime import datetime

import pandas as pd

from openpyxl.styles import (
    Font,
    PatternFill,
    Alignment,
    Border,
    Side
)

from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule


class EngineeringReport:

    def __init__(self, factory, optimisation=None):

        self.factory = factory
        self.optimisation = optimisation

        self.header_colour = "17365D"
        self.accent_colour = "DCE6F1"
        self.white = "FFFFFF"

    # FORMAT WORKSHEETS

    def format_sheet(self, worksheet):

        worksheet.freeze_panes = "A2"

        worksheet.sheet_view.showGridLines = False

        worksheet.sheet_properties.tabColor = (
            self.header_colour
        )

        worksheet.row_dimensions[1].height = 30

        for cell in worksheet[1]:

            cell.font = Font(
                bold=True,
                color=self.white,
                size=11
            )

            cell.fill = PatternFill(
                fill_type="solid",
                fgColor=self.header_colour
            )

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center",
                wrap_text=True
            )

        thin_border = Border(
            bottom=Side(
                style="thin",
                color="D9E2F3"
            )
        )

        for row in worksheet.iter_rows(min_row=2):

            for cell in row:

                cell.border = thin_border

                cell.alignment = Alignment(
                    vertical="center",
                    wrap_text=True
                )

                if cell.row % 2 == 0:

                    cell.fill = PatternFill(
                        fill_type="solid",
                        fgColor="F2F6FC"
                    )

                if isinstance(cell.value, float):

                    cell.number_format = "0.00"

        for column in worksheet.columns:

            max_length = 0

            column_letter = get_column_letter(
                column[0].column
            )

            for cell in column:

                if cell.value is not None:

                    max_length = max(
                        max_length,
                        len(str(cell.value))
                    )

            worksheet.column_dimensions[
                column_letter
            ].width = min(
                max(max_length + 4, 16),
                55
            )

        if worksheet.max_row > 1:

            worksheet.auto_filter.ref = (
                worksheet.dimensions
            )

    # EXECUTIVE SUMMARY

    def get_executive_summary(self):

        summary = self.factory.get_summary()

        performance = self.factory.get_performance()

        report_data = {
            "Project": "ForgeIQ",
            "Report Type": "Engineering Performance Report",
            "Generated": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        }

        report_data.update(summary)

        if not performance.empty:

            report_data["Mean Machine OEE (%)"] = round(
                performance["OEE (%)"].mean(),
                2
            )

            bottleneck = performance.loc[
                performance["Utilisation (%)"].idxmax()
            ]

            report_data[
                "Highest Utilisation Machine"
            ] = bottleneck["Machine"]

        report_data["Data Source"] = (
            "Simulated manufacturing environment"
        )

        return pd.DataFrame(
            report_data.items(),
            columns=["Performance Indicator", "Value"]
        )

    # PROCESS CAPABILITY

    def get_capability_report(self):

        statistics = (
            self.factory.quality.get_statistics()
        )

        capability = (
            self.factory.quality.calculate_capability()
        )

        combined = {}

        combined.update(statistics)
        combined.update(capability)

        combined["Nominal Diameter (mm)"] = (
            self.factory.quality.nominal
        )

        combined["Lower Specification Limit"] = (
            self.factory.quality.lsl
        )

        combined["Upper Specification Limit"] = (
            self.factory.quality.usl
        )

        combined["Methodology Note"] = (
            "Capability estimates use overall sample "
            "standard deviation and are closer to "
            "Pp and Ppk than formal Cp and Cpk."
        )

        return pd.DataFrame(
            combined.items(),
            columns=["Quality Indicator", "Value"]
        )

    # SAFE DATA EXPORT

    def prepare_data(self, dataframe):

        if dataframe is None or dataframe.empty:

            return pd.DataFrame({
                "Information": [
                    "No records available for this simulation."
                ]
            })

        dataframe = dataframe.copy()

        for column in dataframe.columns:

            dataframe[column] = dataframe[column].map(
                lambda value: str(value)
                if isinstance(value, (list, dict, tuple))
                else value
            )

        return dataframe

    # CONDITIONAL FORMATTING

    def add_performance_formatting(self, worksheet):

        headers = {
            cell.value: cell.column
            for cell in worksheet[1]
        }

        for metric in [
            "OEE (%)",
            "Availability (%)",
            "Performance (%)",
            "Quality (%)"
        ]:

            if metric in headers and worksheet.max_row > 1:

                letter = get_column_letter(
                    headers[metric]
                )

                worksheet.conditional_formatting.add(

                    f"{letter}2:"
                    f"{letter}{worksheet.max_row}",

                    ColorScaleRule(
                        start_type="num",
                        start_value=0,
                        start_color="F8696B",

                        mid_type="num",
                        mid_value=75,
                        mid_color="FFEB84",

                        end_type="num",
                        end_value=100,
                        end_color="63BE7B"
                    )
                )

    # GENERATE COMPLETE WORKBOOK

    def generate_report(self):

        output = BytesIO()

        optimisation_data = pd.DataFrame()

        if self.optimisation is not None:

            optimisation_data = (
                self.optimisation.get_results()
            )

        worksheets = {

            "Executive Summary":
                self.get_executive_summary(),

            "Equipment Performance":
                self.factory.get_performance(),

            "Production History":
                self.factory.get_production_data(),

            "Quality Inspection":
                self.factory.quality.get_data(),

            "Process Capability":
                self.get_capability_report(),

            "Maintenance History":
                self.factory.get_maintenance_data(),

            "Equipment History":
                self.factory.get_machine_history(),

            "Optimisation":
                optimisation_data
        }

        with pd.ExcelWriter(
            output,
            engine="openpyxl"
        ) as writer:

            for sheet_name, dataframe in worksheets.items():

                dataframe = self.prepare_data(
                    dataframe
                )

                dataframe.to_excel(
                    writer,
                    sheet_name=sheet_name,
                    index=False
                )

                worksheet = writer.sheets[sheet_name]

                self.format_sheet(worksheet)

                if sheet_name == "Equipment Performance":

                    self.add_performance_formatting(
                        worksheet
                    )

            writer.book.properties.title = (
                "ForgeIQ Engineering Performance Report"
            )

            writer.book.properties.creator = "ForgeIQ"

            writer.book.properties.subject = (
                "Manufacturing Engineering Analysis"
            )

        output.seek(0)

        return output

    # SAVE REPORT LOCALLY

    def save_report(
        self,
        filename="ForgeIQ_Engineering_Report.xlsx"
    ):

        report = self.generate_report()

        with open(filename, "wb") as file:

            file.write(report.getvalue())

        return filename
