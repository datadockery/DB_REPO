import os
import sys
import time

catalog, schema, volume = sys.argv[1], sys.argv[2], sys.argv[3]
folder = f"/Volumes/{catalog}/{schema}/{volume}/orders"
os.makedirs(folder, exist_ok=True)

# Each run adds a new file, so the streaming table picks up only new data.
# The last two rows are deliberately bad: blank order_id, negative amount.
rows = """order_id,product,amount
1,widget,10.50
2,gadget,25.00
3,widget,10.50
4,gizmo,99.99
,widget,5.00
5,gadget,-3.00
"""
path = f"{folder}/orders_{int(time.time())}.csv"
with open(path, "w") as f:
    f.write(rows)
print(f"Wrote {path}")
