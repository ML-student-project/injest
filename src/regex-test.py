import re

text = "Order 42 and 99 shipped"
text="ControlLogix 5580 and GuardLogix 5580 Controllers"
text="ControlLogix 5580 and 5580 Controllers"

match = re.search(r'(\d+)\s+and\s+(\d+)', text)
if match:
    print(match.group(1))  # 42
    print(match.group(2))  # 99   