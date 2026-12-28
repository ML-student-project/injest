from docling.document_converter import DocumentConverter, PdfFormatOption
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



def print_section_headers(pdf_file):
    print(f"pdf file: {pdf_file.name}")
    result = converter.convert(pdf_file, page_range=(1, 1))
   # print(result.document.export_to_markdown())
    family =[]
    
    #--------------------------------------------
    for item in result.document.texts:
        if isinstance(item, SectionHeaderItem):
            prov = getattr(item, "prov", [])
            if prov and prov[0].page_no == 1:
                print(f"Doc title: {item.text}")

                prefix = "" 

                if "controller" in item.text.lower():  
                    suffix = "Controller"
                    x =item.text.split(' Controller')[0]     # Extract text before 'Controller'

                    match = re.search(r'(\d+)\s+and\s+(\d+)', x)  # match "9999 and 9999"
                    if match:
                        x =x.split(' and ')                       # Extract text before 'and'
                        prefix=x[0].split(' ')[0]
                    else:
                        # Handle "and" without numbers before and after
                        x =x.split(' and ') 




                    for i, controller_name in enumerate(x):
                        controller_name = controller_name.strip()
                        if i == 0:
                            my_string = f"{controller_name} {suffix}"
                            print(my_string)
                            family.append(my_string)
                        else:
                            if prefix == "":
                                my_string = f"{controller_name} {suffix}"
                                print(my_string)
                                family.append(my_string)
                            else:
                                my_string = f"{prefix} {controller_name} {suffix}"
                                print(my_string)
                                family.append(my_string)
                else:
                    name = item.text.strip()
                    my_string = f"{name}"
                    print(my_string)
                    family.append(my_string)

    return family

for pdf_file in Path("./data").glob("*.pdf"):
    family = print_section_headers(pdf_file)

    print(f"Family for {pdf_file.name}:")

    for controller_name in family:
        print(f"\t family: {controller_name}")