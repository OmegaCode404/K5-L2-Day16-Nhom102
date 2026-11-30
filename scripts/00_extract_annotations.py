import zipfile, pathlib

src = pathlib.Path(r"d:\AI in action\K5-L2-Day16-Nhom102\data\annotations_trainval2017.zip")
dst = pathlib.Path(r"d:\AI in action\K5-L2-Day16-Nhom102\data")

# Chỉ giải nén instances_val2017.json (file cần thiết, ~122 MB)
with zipfile.ZipFile(src) as z:
    target = "annotations/instances_val2017.json"
    out_path = dst / target
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not out_path.exists():
        print(f"Giải nén {target} ...")
        z.extract(target, dst)
        print(f"OK -> {out_path}  ({out_path.stat().st_size/1e6:.1f} MB)")
    else:
        print(f"Đã tồn tại: {out_path}")
