import sys, re, pyarrow.parquet as pq, pandas as pd
from huggingface_hub import HfFileSystem
from concurrent.futures import ThreadPoolExecutor
fs = HfFileSystem()
name = sys.argv[1]
p = f"datasets/HuggingFaceFW/fineweb-2/data/vie_Latn/train/{name}.parquet"
u = pd.read_parquet(f"urls_{name}.parquet")
rgs = sorted(u[u.dump < "CC-MAIN-2022"].rg.unique())
REF = re.compile(r"(?:TÀI LIỆU THAM KHẢO|Tài liệu tham khảo|Tài Liệu Tham Khảo)")
KW = re.compile(r"(nghiên cứu|Nghiên cứu)")
ABS = re.compile(r"(?:Tóm tắt|TÓM TẮT|Từ khóa|Từ khoá|TỪ KHÓA|luận văn|Luận văn|LUẬN VĂN|khóa luận|luận án)")
def rg(i):
    f = pq.ParquetFile(fs.open(p, block_size=4*1024*1024))
    t = f.read_row_group(i, columns=["id","url","dump","date","text"]).to_pandas()
    t = t[t.dump < "CC-MAIN-2022"]
    m = t.text.str.contains(REF) & (t.text.str.count("nghiên cứu") >= 3) & t.text.str.contains(ABS)
    return t[m]
with ThreadPoolExecutor(12) as ex:
    df = pd.concat(ex.map(rg, rgs))
df.to_parquet(f"cand_{name}.parquet")
print(name, len(rgs), len(df))
