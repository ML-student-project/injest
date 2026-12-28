from docling.document_converter import DocumentConverter
from docling_core.types.doc import SectionHeaderItem

converter = DocumentConverter()
result = converter.convert("./data/1756-td001_-en-p.pdf", page_range=(1, 1))
print(result.document.export_to_markdown())

#--------------------------------------------
for item in result.document.texts:
    if isinstance(item, SectionHeaderItem):
        prov = getattr(item, "prov", [])
        if prov and prov[0].page_no == 1:
            print(f"L{item.level} {item.text}")