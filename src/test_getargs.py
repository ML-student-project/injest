import argparse

parser = argparse.ArgumentParser(description="Process a file.")
#parser.add_argument("filename", help="Input file to process - Required")       # required positional
parser.add_argument("--load_from_json", action='store_true', help="Load document from JSON")  # string option with default
# parser.add_argument("-v", "--verbose", action="store_true")         # boolean flag
#parser.add_argument("--count", type=int, default=1)                 # typed option with default

args = parser.parse_args()
#print(f"File: {args.filename}, Load from JSON: {args.load_from_json}, Count: {args.count}")   \
#print(f"File: {args.filename}, Load from JSON: {args.load_from_json}")   
print(f" Load from JSON: {args.load_from_json}")   