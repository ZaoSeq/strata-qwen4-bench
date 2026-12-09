# Strata + Qwen4-35B-A3B on RTX 3090, RTX 4090 and L40S

Benchmark scripts and raw data for running Qwen4-35B-A3B with [Strata](https://github.com/Niko1221/Strata) 0.2.29 on a single RTX 3090 24GB, RTX 4090 24GB and L40S 48GB: single-request decode speed in Traditional Chinese, English and Python, concurrency 1 to 4, and VRAM/RAM use. Balanced pack on all three machines, Ultra pack additionally on the L40S.

中文：Strata 在 RTX 3090、RTX 4090、L40S 上跑 Qwen4-35B-A3B 的實測腳本與原始數據。

完整說明：<https://compute.zaoseq.com/articles/strata-qwen4-35b-a3b/>

## 結果摘要

![單人解碼速度](figures/fig1-single.png)

單人解碼速度（token/s），中位數（三次的最小–最大），Balanced 打包版本：

| | 繁體中文 | 英文 | 程式碼 |
|---|---|---|---|
| RTX 3090 24GB | 79.8（78.0–82.0） | 92.3（92.2–92.5） | 71.0（64.0–80.1） |
| RTX 4090 24GB | 121.4（117.3–122.9） | 139.5（139.1–146.9） | 145.5（93.2–207.2） |
| L40S 48GB | 97.5（94.7–98.0） | 165.2（162.4–165.4） | 232.3（232.2–236.6） |
| L40S 48GB（Ultra） | 99.3（95.1–99.5） | 149.3（148.0–155.2） | 222.8（220.3–227.9） |

- 並發 4 時總輸出 151 到 234 token/s，每個請求 38 到 63 token/s；每個點只跑一輪。
- Ultra 在同一張 L40S 上沒有比 Balanced 快，並發 2、4 的總輸出較低，顯存多用 5,810 MiB。
- 12 篇繁中輸出全部混入 1 到 8 個簡體字，7 篇夾雜一般英文單字（`check_text.py`）。沒有在其他引擎上做同樣的檢查。

## 測試條件

| 項目 | 內容 |
|---|---|
| 軟體 | Strata 0.2.29（terminal build 0.1.78）、strata-q4-lite 0.1.77（CUDA 13） |
| 啟動 | `strata launch --model <balanced\|ultra> --family qwen4-35b-a3b --context 32k --vision off --tune skip --access local --port 8080 --no-api-key --yes --no-tui` |
| 取樣 | 每請求最多輸出 512 token、temperature 0.7、關閉思考模式 |
| 次數 | 單人每種提示 3 次取中位數；並發每點 1 次 |
| 機器 | 租自 ZaoSeq Compute；細節見 `data/env.json`；2026/12/09 實測 |

解碼速度 = 輸出 token 數 ÷（結束時間 − 第一個字出現的時間），不含 prefill 與排隊。

## 限制

- 每個設定只在一台機器、一天內測過，只測到並發 4。
- 沒有評估輸出品質與正確率，沒有測思考模式、長上下文、Compact 版與 12GB 顯卡。
- 三台機器的 CPU、RAM、磁碟與網路不同。

## 重現

```bash
curl -fsSL --connect-timeout 15 --max-time 120 https://github.com/Niko1221/Strata/releases/latest/download/install.sh -o install.sh && sh install.sh
export PATH="$HOME/.local/bin:$PATH"

strata launch --model balanced --family qwen4-35b-a3b --context 32k --vision off --tune skip \
  --access local --port 8080 --no-api-key --yes --no-tui

STRATA_MODEL=qwen4-35b-a3b-balanced REPEAT=3 LEVELS=1,2,4 python3 bench.py 4090-balanced
strata launch --stop

pip install opencc-python-reimplemented
python3 check_text.py data/4090-balanced.json
```

`bench.py` 寫出 `results/<名稱>.json`；`data/` 是本次實測的結果。原始數據包含每次請求的首字延遲、輸出 token 數與完整輸出文字；輸出文字中模型提到的雲端業者名稱已改成 `[VENDOR]`，其餘未更動。

## License

MIT
