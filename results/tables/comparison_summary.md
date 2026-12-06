# Bảng đối chiếu Kết quả Bài báo Gốc vs Tái lập

- **Mô hình tham chiếu (Bài báo gốc):** PaLM 540B
- **Mô hình tái lập (Nhóm):** TBD-Group-Primary-Model

| Nhóm bài toán | Benchmark | Phụ trách | N (nhóm) | Gốc Std (%) | Gốc CoT (%) | Δ_CoT Gốc | Nhóm Std (%) | Nhóm CoT (%) | Δ_CoT Nhóm | Chênh lệch CoT (Nhóm − Gốc) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Arithmetic | GSM8K | TV1 | 200 | 17.9 | 56.9 | +39.0 | TBD | TBD | TBD | TBD |
| Arithmetic | SVAMP | TV1 | 200 | 69.4 | 79.0 | +9.6 | TBD | TBD | TBD | TBD |
| Arithmetic | ASDiv | - | TBD | 72.1 | 73.9 | +1.8 | TBD | TBD | TBD | TBD |
| Arithmetic | AQuA | - | TBD | 25.2 | 35.8 | +10.6 | TBD | TBD | TBD | TBD |
| Arithmetic | MAWPS_MultiArith | TV1 | 200 | 42.2 | 94.7 | +52.5 | TBD | TBD | TBD | TBD |
| Commonsense | CSQA | TV2 | 200 | 78.1 | 79.9 | +1.8 | TBD | TBD | TBD | TBD |
| Commonsense | StrategyQA | TV2 | 200 | 68.6 | 77.8 | +9.2 | TBD | TBD | TBD | TBD |
| Commonsense | Date_Understanding | - | TBD | 49.0 | 65.3 | +16.3 | TBD | TBD | TBD | TBD |
| Commonsense | Sports_Understanding | TV2 | 200 | 80.5 | 95.4 | +14.9 | TBD | TBD | TBD | TBD |
| Symbolic (In-domain) | Last_Letter_2_ID | TV3 | 200 | 7.6 | 99.4 | +91.8 | TBD | TBD | TBD | TBD |
| Symbolic (OOD) | Last_Letter_4_OOD | TV3 | 200 | 0.0 | 63.0 | +63.0 | TBD | TBD | TBD | TBD |
| Symbolic (In-domain) | Coin_Flip_2_ID | TV3 | 200 | 98.1 | 100.0 | +1.9 | TBD | TBD | TBD | TBD |
| Symbolic (OOD) | Coin_Flip_4_OOD | TV3 | 200 | 54.8 | 90.2 | +35.4 | TBD | TBD | TBD | TBD |
