import sys, re, pyarrow.parquet as pq, pyarrow as pa, pandas as pd
from huggingface_hub import HfFileSystem
from concurrent.futures import ThreadPoolExecutor
fs = HfFileSystem()
name = sys.argv[1]
p = f"datasets/HuggingFaceFW/fineweb-2/data/vie_Latn/train/{name}.parquet"
def rg(i):
    f = pq.ParquetFile(fs.open(p, block_size=4*1024*1024))
    t = f.read_row_group(i, columns=["id","url","dump"]).to_pandas()
    t["rg"]=i; return t
n = pq.ParquetFile(fs.open(p)).metadata.num_row_groups
with ThreadPoolExecutor(16) as ex:
    df = pd.concat(ex.map(rg, range(n)))
df.to_parquet(f"urls_{name}.parquet")
print(name, len(df)); print(df.dump.value_counts().sort_index().to_string())
