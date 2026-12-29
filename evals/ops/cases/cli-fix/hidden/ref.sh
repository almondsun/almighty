sed -i 's/key=lambda p: p.stem.split("-", 1)\[1\]/key=lambda p: p.stem.split("-")[-3:][::-1]/' rotate.py
