# Chạy code xử lý & vẽ địa hình đáy kênh NCKH

Bộ code này giúp đọc file quét laser, tự khử nghiêng số liệu rồi xuất luôn bảng CSV sạch, hình mặt cắt 2D với mô hình 3D. Nhìn nhiều file vậy thôi chứ dùng quen thì nhanh gọn lắm, cứ làm theo mấy mục dưới đây là chạy mượt!

## Trong thư mục này có gì?

```text
NCKH-xoi-bo-ha-luu-cong-main/
├── .venv/                    # Môi trường Python riêng của project (đừng xóa nhé)
├── data/                     # Chỗ bỏ file quét laser gốc (.txt)
│   └── Data_Scanning_test.txt
├── outputs/                  # Chạy xong kết quả tự chui vào đây
│   ├── <ten_file>_detrended.csv       # Số liệu sau khi khử nghiêng
│   ├── <ten_file>_profiles_2d_cm.png  # Biểu đồ 2D (300 DPI)
│   └── <ten_file>_bed_3d.png          # Mô hình 3D (300 DPI)
├── src/                      # Code chia sẵn 3 bước
│   ├── 01_check_data.py      # Đọc và kiểm tra file thô thôi (không sửa gì cả)
│   ├── 02_plot_2d_profiles.py# Khử nghiêng, lưu CSV rồi vẽ 2D
│   └── 03_plot_3d_model.py   # Lấy CSV ở bước 2 để dựng hình 3D
├── .gitignore                # Danh sách file rác/nặng dặn Git đừng đẩy lên GitHub
├── analysis.ipynb            # Chỗ bấm chạy từng ô & xem hình trực tiếp
├── main.py                   # File chạy một lèo cả 3 bước
└── requirements.txt          # Danh sách thư viện cần cài
```

Nói ngắn gọn thì `01` chỉ *soi lỗi dữ liệu*, `02` mới *xử lý + vẽ 2D*, còn `03` *vẽ 3D*. Lười chạy từng bước thì cứ gọi `main.py` là nó tự làm hết từ A đến Z.

---

## Lần đầu mở máy (làm đúng 1 lần thôi)

1. Mở thư mục `NCKH-xoi-bo-ha-luu-cong-main` bằng **VS Code**.
2. Chưa có extension **Jupyter** (của Microsoft) thì vào mục Extensions cài thêm nhé.
3. Mở `analysis.ipynb`, nhìn góc trên bên phải bấm **Select Kernel** → **Python Environments...** → chọn dòng **`.venv (...\.venv\Scripts\python.exe)`** có hình ngôi sao *Recommended*.
4. Tạo một ô code mới ở trên cùng `analysis.ipynb`, dán dòng này rồi bấm nút **Play** để cài đủ thư viện vào `.venv`:

```python
%pip install -r requirements.txt
```

*(Nếu trên máy chưa chọn được kernel `.venv`, bạn bấm `Ctrl + ~` mở Terminal rồi gõ 1 lần này:)*

```powershell
.\.venv\Scripts\python.exe -m pip install jupyter ipykernel -r requirements.txt
```

---

## Cách chạy hằng ngày

### Cách 1: Chạy bằng Jupyter Notebook (nhìn hình ngay dưới ô luôn cho sướng)

Mở `analysis.ipynb` rồi chạy một phát hết luôn:

```python
%run main.py
```

Thích soi từng bước một thì tách làm 3 ô:

```python
# Ô 1: Kiểm tra dữ liệu thô
%run src/01_check_data.py

# Ô 2: Khử nghiêng, lưu CSV & vẽ 2D
%run src/02_plot_2d_profiles.py

# Ô 3: Vẽ 3D từ CSV vừa lưu
%run src/03_plot_3d_model.py
```

### Cách 2: Chạy thẳng trong Terminal (khỏi lằng nhằng PowerShell)

Bấm `Ctrl + ~` (hoặc menu `...` → **Terminal** → **New Terminal**) rồi dán đúng dòng này:

```powershell
.\.venv\Scripts\python.exe main.py
```

---

## Khi có số liệu đo mới thì thêm vào đâu?

Nhớ một điều: **đừng xóa hay ghi đè** lên file gốc `Data_Scanning_test.txt` kẻo mất số liệu đối chiếu nhé! Có lần đo mới (ví dụ sau 30 phút hay đổi lưu lượng), bạn làm 3 bước đơn giản này:

1. **Chép thêm file `.txt` mới vào thư mục `data/`** (để nằm cạnh file cũ), đặt tên viết liền không dấu cho dễ phân biệt từng đợt (như `Q302_before.txt`, `Q302_after30m.txt`, `lan2_luuluong_cao.txt`).
   - Bên trong cứ giữ giống file mẫu: các cột cách nhau bằng **Tab**, mã hóa `utf-8`, và đừng đổi tên mấy cột `Location_1_mm` đến `Location_4_mm` (có thêm `Date`, `Time` càng tốt).
2. **Mở `main.py`**, tìm chỗ **`DATA_PATH`** rồi đổi `Data_Scanning_test.txt` thành tên file mới của bạn, nhớ bấm **`Ctrl + S`** lưu lại.
3. **Chạy lại `%run main.py`** (hoặc lệnh Terminal ở trên). Kết quả mới (1 file `.csv` + 2 ảnh `.png`) sẽ tự nằm riêng trong `outputs/` theo đúng tên file mới, đồ cũ vẫn còn nguyên.

*Hai lưu ý nhỏ:*
- Nếu bạn chạy lẻ từng file `02_plot_2d_profiles.py` hoặc `03_plot_3d_model.py` thì ngó xuống cuối file ở đoạn `if __name__ == "__main__":` nhé — chỗ đó đang ghi cứng tên `Data_Scanning_test.*`, muốn chạy riêng cho file mới thì sửa luôn tên ở đó. Còn chạy qua `main.py` thì nó tự hiểu theo `DATA_PATH` rồi.
- Nếu muốn làm một dạng **thí nghiệm hoàn toàn khác** (khác số cột, khác format, không phải quét laser 4 đầu đo nữa) thì nên tạo hẳn một folder/repo mới cho đỡ rối code cũ.

---

## File `.gitignore` để làm gì?

Hiểu nôm na thì `.gitignore` giống **"danh sách đen" dành riêng cho Git**. Mỗi lần bạn chạy `git add .`, Git sẽ liếc qua file này trước rồi **tự bỏ qua** hết mấy thứ nằm trong danh sách — không đóng gói, không đẩy lên GitHub.

Cụ thể 4 dòng đang có trong `.gitignore`:

| Dòng trong `.gitignore` | Vì sao cần chặn lại |
| :--- | :--- |
| `.venv/` | Chứa toàn bộ thư viện Python cài trên máy (nặng hàng trăm MB) và mang sang máy khác cũng không chạy được vì khác đường dẫn. Trên GitHub chỉ cần có `requirements.txt` là cài lại được đúng bộ đó. |
| `__pycache__/` và `*.pyc` | File tạm Python tự đẻ ra lúc chạy code để lần sau mở nhanh hơn — đẩy lên chỉ rác repo. |
| `.ipynb_checkpoints/` | Thư mục sao lưu tạm của Jupyter Notebook mỗi khi bạn sửa/chạy `analysis.ipynb`. |

**Yên tâm tuyệt đối:** `.gitignore` **không xóa bất kỳ file nào trên máy bạn** cả — `.venv/` hay file tạm vẫn nằm nguyên đó để code chạy bình thường, nó chỉ chặn không cho chúng chui lên GitHub thôi. Sau này nếu có file số liệu thô quá nặng hoặc chưa muốn công khai, cứ thêm đường dẫn file đó xuống cuối `.gitignore` (ví dụ `data/raw_nang.txt`) là Git tự lờ đi ngay.

---

## Sửa code hoặc thêm data xong thì đẩy lên GitHub kiểu gì?

Nhớ là bấm `Ctrl + S` rồi tắt VS Code thì file chỉ mới lưu trên máy tính thôi, **không tự bay lên GitHub** đâu nhé. Mỗi lần có thay đổi muốn đồng bộ lên GitHub, bạn mở Terminal (`Ctrl + ~`) rồi gõ đúng 3 dòng này:

```powershell
git add .
git commit -m "Ghi chu ngan noi dung vua sua hoac them"
git push
```

*(Lười gõ lệnh thì bấm icon **Source Control** hình nhánh rẽ ở cột trái VS Code hoặc nhấn `Ctrl + Shift + G` → gõ ghi chú ngắn → bấm **Commit** → **Sync Changes** là xong).*

---

## Mấy chỗ thỉnh thoảng cần chỉnh

| Biến cần chỉnh | Nằm ở file nào | Chỉnh để làm gì |
| :--- | :--- | :--- |
| `DATA_PATH` | `main.py` | Đổi sang file `.txt` khác trong `data/` |
| `CHRONOLOGICAL` | `main.py` / `01_check_data.py` | Để `True` nếu cần đảo ngược dòng cho đúng thứ tự thời gian |
| `K_EDGE` / `k_edge` | `main.py` / `02_plot_2d_profiles.py` | Số điểm lấy trung vị ở mỗi bờ để khử nghiêng (mặc định là `6`) |
| `SHOW_PLOTS` | `main.py` | `True` thì hiện hình lên xem luôn, `False` thì chỉ âm thầm lưu file |
| `channel_width_cm` | `02_plot_2d_profiles.py` | Bề rộng kênh thực tế theo cm (đang để `70.0`; để `None` nếu muốn dùng tỷ lệ `Y/B`) |
| `sensor_spacing_cm` | `02_plot_2d_profiles.py`, `03_plot_3d_model.py` | Khoảng cách giữa 2 đầu đo cạnh nhau dọc kênh (đang để `35.0` cm) |
| `elev`, `azim` | `03_plot_3d_model.py` | Góc xoay hình 3D (đang để `elev=44`, `azim=-118`; muốn quay mặt khác thì thử `-62` hoặc `62`) |

---

## Dính lỗi trên Windows thì sửa nhanh kiểu này

- **`Activate.ps1 cannot be loaded because running scripts is disabled`**
  Bỏ qua luôn bước gõ `.venv\Scripts\activate`, chạy thẳng bằng `.\.venv\Scripts\python.exe main.py` là qua. *(Hoặc thích mở khóa thì gõ 1 lần `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` rồi bấm `Y`).*
- **`Python was not found; run without arguments to install from the Microsoft Store`**
  Do Windows đang gọi nhầm Python ngoài máy thay vì trong `.venv`. Cứ dùng `.\.venv\Scripts\python.exe` hoặc chọn đúng kernel `.venv` bên Jupyter là hết.
- **`ModuleNotFoundError: No module named 'numpy'` (hoặc `pandas`, `matplotlib`)**
  Thư viện chưa cài vào đúng nhân `.venv` đâu. Bỏ `%pip install -r requirements.txt` vào ô đầu tiên của `analysis.ipynb` rồi chạy lại là xong.
- **`NameError: name 'Path' is not defined`**
  Mỗi file `.py` tự lo chuyện import riêng (import trong notebook nó không nhận sang đâu). Mở đúng file `.py` đang báo lỗi, thêm `from pathlib import Path` lên dòng đầu rồi bấm `Ctrl + S`.
- **`SyntaxError` sau khi copy-paste code mới**
  Rất dễ bị sót dòng cũ hoặc đứt đoạn code. Trước khi dán code mới đè vào file `.py`, nhớ **`Ctrl + A` → `Delete`** xóa sạch rồi mới dán nhé!