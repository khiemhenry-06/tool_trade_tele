# Hướng dẫn dùng ToolTrade

Tài liệu này hướng dẫn cách lấy các key cần thiết và cách chạy tool đọc tín hiệu từ Telegram rồi đặt lệnh sang MetaTrader 5.

## 1. Bạn cần chuẩn bị gì

- Một tài khoản Telegram để đọc tín hiệu.
- Một tài khoản MetaTrader 5 đã đăng nhập vào broker.
- Máy Windows đang mở terminal MT5 và cho phép giao dịch tự động.

## 2. Cách lấy Telegram API ID và API HASH

Telethon cần 2 thông tin này để đăng nhập Telegram bằng script:

- `TG_API_ID`
- `TG_API_HASH`

Các bước:

1. Vào https://my.telegram.org
2. Đăng nhập bằng số điện thoại Telegram của bạn.
3. Chọn mục `API development tools`.
4. Tạo một ứng dụng mới nếu chưa có.
5. Sau khi tạo xong, bạn sẽ thấy `api_id` và `api_hash`.

Lưu ý:

- Không chia sẻ `TG_API_HASH` cho người khác.
- Mỗi lần chạy lần đầu, tool có thể hỏi mã xác thực Telegram gửi về app của bạn.
- File session Telegram sẽ tự được tạo, không cần lấy tay.

## 3. Cách lấy thông tin MT5

Bạn cần các biến sau trong file `.env`:

- `MT5_LOGIN`: số tài khoản MT5.
- `MT5_PASSWORD`: mật khẩu tài khoản MT5.
- `MT5_SERVER`: tên server của broker.
- `MT5_PATH`: đường dẫn file terminal MT5 nếu cần, có thể để trống nếu máy đã cài đúng.

### 3.1 Lấy MT5 LOGIN

Mở MT5, xem số tài khoản đang đăng nhập ở khu vực `Navigator` hoặc cửa sổ `Accounts`.

### 3.2 Lấy MT5 PASSWORD

Đây là mật khẩu đăng nhập tài khoản giao dịch do broker cấp.

Nếu quên mật khẩu, bạn cần reset lại từ broker hoặc khu vực quản lý tài khoản.

### 3.3 Lấy MT5 SERVER

Tên server thường có dạng:

- `Exness-MT5Real`
- `ICMarketsSC-MT5-2`
- `XMGlobal-MT5 5`

Bạn có thể xem trong phần đăng nhập MT5 hoặc email broker gửi lúc mở tài khoản.

### 3.4 MT5_PATH có cần không

Thường có thể để trống.

Chỉ điền khi script không tự kết nối được với terminal MT5 đang cài trên máy.

## 4. Cách tạo file `.env`

Sao chép từ file mẫu:

```powershell
copy .env.example .env
```

Sau đó sửa nội dung như sau:

```env
TG_API_ID=123456
TG_API_HASH=your_telegram_api_hash
TG_SESSION=tooltrade.session
TG_CHANNELS=@channel1,@channel2

MT5_LOGIN=12345678
MT5_PASSWORD=your_password
MT5_SERVER=your_broker_server
MT5_PATH=

DEFAULT_LOT=0.10
MAGIC_NUMBER=20260521
DRY_RUN=true
```

## 5. Cách chạy tool

### 5.1 Cài thư viện

```powershell
pip install -r requirements.txt
```

### 5.2 Chạy test an toàn trước

Đặt:

```env
DRY_RUN=true
```

Rồi chạy:

```powershell
python main.py
```

Ở chế độ này tool chỉ đọc tín hiệu và in ra log, chưa gửi lệnh thật sang MT5.

### 5.3 Chạy thật

Khi đã chắc parser nhận đúng tín hiệu và MT5 kết nối ổn, đổi:

```env
DRY_RUN=false
```

Rồi chạy lại:

```powershell
python main.py
```

## 6. Cách ghi kênh Telegram

Biến `TG_CHANNELS` nhận danh sách kênh, ngăn cách bằng dấu phẩy.

Ví dụ:

```env
TG_CHANNELS=@VipVangHangMoon,@Channel2
```

Nếu là group/channel private, bạn cần có quyền truy cập bằng tài khoản Telegram đã đăng nhập.

## 7. Dạng tín hiệu mà tool đang hiểu

Tool hiện hỗ trợ các mẫu gần với ảnh bạn gửi:

```text
GOLD Buy 4516.4~4514.4
TP 4519.4
TP 4536.4
SL 4511
```

Hoặc:

```text
Gold sell now
TP 4514
TP 4497
SL 4522
```

Tool sẽ:

- hiểu `GOLD` là `XAUUSD`.
- lấy `BUY` hoặc `SELL`.
- lấy các dòng `TP` và `SL`.
- nếu không thấy giá entry rõ ràng, sẽ để `entry` trống và dùng market order.

## 8. Kiểm tra nhanh parser

Bạn có thể test nhanh bằng Python:

```powershell
python -c "import pathlib, sys; sys.path.insert(0, str(pathlib.Path('src'))); from tooltrade.parser import parse_signal; print(parse_signal('GOLD Buy 4516.4~4514.4\nTP 4519.4\nTP 4536.4\nSL 4511'))"
```

## 9. Nếu MT5 không đặt lệnh được

Kiểm tra các điểm này:

- Đã mở MT5 chưa.
- Đã đăng nhập đúng tài khoản chưa.
- `MT5_SERVER` có đúng tên server không.
- Symbol trên broker có đúng là `XAUUSD` không.
- MT5 có bật quyền giao dịch tự động không.
- `DRY_RUN` đã chuyển sang `false` chưa.

## 10. Gợi ý an toàn

- Luôn chạy `DRY_RUN=true` trước.
- Chỉ bật chạy thật khi đã test với vài tín hiệu mẫu.
- Không dùng tài khoản live với lot lớn ngay từ đầu.
