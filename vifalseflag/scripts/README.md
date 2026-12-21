How the 57 human passages were found (December 2026):

1. `01_scan_urls.py FILE` reads the url/dump columns of one FineWeb-2 `vie_Latn` parquet file (we used 000_00000, 000_00001, 001_00000, 001_00001, 002_00000, 002_00001, 003_00000, 003_00001).
2. `02_scan_text.py FILE` keeps pages from Common Crawl dumps before 2022 that contain a reference list ("Tài liệu tham khảo"), at least three mentions of "nghiên cứu" and an abstract/thesis marker.
3. `vifalseflag.corpus.passage` cuts the longest clean prose run (280–650 words) before the reference list; `03_select.py` keeps academic and document-sharing hosts with at least 6 academic terms and no commercial wording.
4. 21 of 78 candidates were removed by hand as non-prose (document listings, quiz pages, writing-service blurbs, text with look-alike characters), leaving 57. Their ids are in `data/manifest.csv`.
