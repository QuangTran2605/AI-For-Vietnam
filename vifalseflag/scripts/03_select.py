import re, pandas as pd
df = pd.read_parquet("passages.parquet")
HOST = re.compile(r"(tailieu\.vn|luanvan|tai-lieu|123doc|doc\.edu|zbook|thuvien|scribd|tapchi|\.edu\.vn$|\.ac\.vn|vjol|vicas|vaa\.net|vass|ngheandost|nghiencuu|khoahoc|\.gov\.vn$|vnu|hnue|hcmus|ussh|neu\.edu|tailieuxanh|text\.123doc|dlib|repository)")
ACAD = ["nghiên cứu","kết quả","phương pháp","phân tích","đánh giá","cho thấy","đề tài","khảo sát","số liệu","tác giả","luận văn","giả thuyết","mô hình","thực nghiệm","lý thuyết","cơ sở","yếu tố","ảnh hưởng","mục tiêu","đối tượng"]
COMM = re.compile(r"(viết thuê|dịch vụ|báo giá|giá rẻ|khuyến mãi|mua ngay|liên hệ|đặt hàng|sđt|điện thoại)", re.I)
df["acad"] = df.text.apply(lambda t: sum(1 for k in ACAD if k in t.lower()))
keep = df[df.host.str.contains(HOST) & (df.acad >= 6) & ~df.text.str.contains(COMM)]
keep = keep.sort_values("acad", ascending=False)
print(len(keep))
pd.set_option("display.width",250)
for i,r in enumerate(keep.itertuples()):
    print(i, r.host[:22].ljust(22), r.dump[8:], r.n_words, r.acad, "|", r.text[:110].replace("\n"," "))
keep.to_parquet("keep.parquet")
