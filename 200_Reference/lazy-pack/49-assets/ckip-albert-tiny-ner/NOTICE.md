# CKIP albert-tiny 中文 NER 模型（ONNX）

- 用途：`deid` 去識別化工具的「人名補抓」。
- 上游：CKIP Lab，`ckiplab/albert-tiny-chinese-ner`（https://huggingface.co/ckiplab/albert-tiny-chinese-ner）。
- 授權：GPL-3.0，全文見同資料夾 `COPYING`。
- 本資料夾內容：上游權重轉成 ONNX 的 `model.onnx`，以及上游的 `config.json`、`tokenizer.json`。原始權重與原始碼請取自上游。
- 安裝方式：見 LazyPack Item 49；`install_deid.sh` 會自動從這裡複製模型。
