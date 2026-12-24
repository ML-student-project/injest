from docling.document_converter import DocumentConverter

converter = DocumentConverter()

result = converter.convert("large_document.pdf")

markdown = result.document.export_to_markdown()

#with open("output.md", "w", encoding="utf-8") as f:
#    f.write(markdown)

with open("xxx_page17.md", "w", encoding="utf-8") as f:
    f.write(pages[16])