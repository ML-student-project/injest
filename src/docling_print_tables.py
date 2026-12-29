from docling.document_converter import DocumentConverter
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types import doc
from docling_core.types.doc import SectionHeaderItem
from pathlib import Path
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.datamodel.base_models import InputFormat
from soupsieve import match
from sympy import re
import re


opts = PdfPipelineOptions()
opts.do_ocr = False  # skip OCR entirely
opts.generate_page_images = False
opts.generate_picture_images = False

converter = DocumentConverter(    
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=opts)
            }
        )


result = converter.convert("./data/000-table-only.pdf")

for i, table in enumerate(result.document.tables):
    if i > 1 and i <= 3 :
        df = table.export_to_dataframe(doc=result.document)
        print(f"--- Table {i} ---")
        print(df.to_markdown())  # requires tabulate package

for i, table in enumerate(result.document.tables):
    if i > 1 and i <= 3 :
        print(f"--- Table {i} ({table.data.num_rows}x{table.data.num_cols}) ---")
        for cell in table.data.table_cells:
            print(
                f"  row {cell.start_row_offset_idx}, col {cell.start_col_offset_idx}: "
                f"{repr(cell.text)}"
            )     