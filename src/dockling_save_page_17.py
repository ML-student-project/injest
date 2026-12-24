from docling.document_converter import DocumentConverter

converter = DocumentConverter()

result = converter.convert("1756-um543_-en-p.pdf")

markdown = result.document.export_to_markdown(
    page_break_placeholder="\n<!-- PAGE BREAK -->\n"
)

pages = markdown.split("<!-- PAGE BREAK -->")

print(pages[16])  # Page 17