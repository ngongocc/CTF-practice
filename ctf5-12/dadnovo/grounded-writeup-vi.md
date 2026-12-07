# TUCTF 2026 — "Grounded" (chuỗi bài Car, phần 2)

**Flag:** `TUCTF{GR0UND3D_F0R_L1F3_1RAQ}`

**Thể loại:** Car / Reverse Engineering / Pwn
**Server:** `chal.tuctf.com:7402`

---

## Tóm tắt nhanh

`Grounded` là phần tiếp theo của bài `Dadnuvo`: server đua xe đá bạn ra khỏi trận trước khi kịp hoàn thành một vòng đua, thông qua một cơ chế giới hạn thời gian ("đồng hồ của Dad"). Client định kỳ gửi lại cho server một "ticket" 16 byte có checksum, như một cách chứng minh "vẫn còn trong hạn". Thuật toán checksum này được lần ra từ file binary (đã bị strip hết symbol), từ đó có thể **tự tạo ra ticket giả hợp lệ**. Bằng cách chạy song song một proxy UDP cùng lúc với client thật — chỉnh sửa trường thời gian trong ticket ngay trước khi nó tới server thật — đồng hồ đếm ngược của Dad không bao giờ đuổi kịp mình nữa, nhờ đó chạy hết được toàn bộ đường đua và flag tự in ra ngay trong game.

---

## 1. Khảo sát ban đầu

`car-game-connect` là file "cockpit" (buồng lái) điều khiển một cuộc đua chạy hoàn toàn phía server:

```bash
chmod +x car-game-connect
./car-game-connect chal.tuctf.com:7402 --name <tên_của_bạn>
```

Điều khiển: `w`/`a`/`s`/`d` để lái, `p` bật autopilot, Enter để sẵn sàng vào lobby, `q` để thoát. Trên dashboard có hiển thị **đồng hồ của Dad** đếm ngược. Chạy được một lúc thì bị ngắt kết nối:

```
Error: the server dropped us: Dadnuvo: that ticket is from the future
```
(ở bài trước đó — Dadnuvo — thông báo lỗi lại là `lost contact with Dad` / `that's enough racing for tonight`)

Chỉ riêng dòng lỗi này đã tiết lộ 2 điều: (1) có một đối tượng "ticket" liên quan tới cơ chế giới hạn giờ chơi, và (2) nó mang theo một dạng mốc thời gian mà server có kiểm tra.

File binary không còn symbol (đã strip), nhưng chạy `strings` vẫn thấy đúng nguyên văn các câu lỗi đó:

```
$ strings -n 5 car-game-connect | grep -iE "checksum|ticket"
...its checksum is wrongnot a Grounded tickettext: not UTF-8text: too long
```

Vậy là: có một "ticket", nó có checksum, và checksum có thể sai. Đây chính là đầu mối để bắt đầu lần theo.

## 2. Quan sát luồng mạng

`car-game-connect` hóa ra **không dùng TLS và không nén dữ liệu** gì cả (tìm `strings` của rustls/noise/aes/zlib/zstd đều không thấy) — đây là một giao thức tự chế đơn giản chạy trên UDP thuần. Bắt gói tin bằng `tcpdump` xác nhận điều này: tên người chơi, tên phòng, và danh sách bảng xếp hạng đều xuất hiện dạng chữ ASCII thuần trong bản capture.

Mọi gói tin đều có chung một phần header:

```
offset  size  ý nghĩa
0       3     magic "cG\x02"
3       1     "kind" (loại message)
4       8     id phiên/kết nối (không đổi trong suốt phiên)
12      4     bộ đếm thứ tự, little-endian
16      ...   phần dữ liệu riêng theo từng loại
```

Một loại, `0x0e`, dài tổng cộng 32 byte, phần payload (offset 16–31) có cấu trúc:

```
offset  size  ý nghĩa
0       2     magic "DN"
2       1     version (phiên bản)
3       1     byte "key"
4       4     u32 LE  -- một mốc thời gian (timestamp)
8       2     u16 LE  -- trường chưa rõ ý nghĩa
10      2     u16 LE  -- padding (luôn = 0)
12      4     u32 LE  -- checksum
```

Gói đầu tiên dạng này được **server gửi cho client** ngay sau khi kết nối (server cấp ticket cho mình); từ đó về sau, client cứ gửi lại y nguyên các byte đó cho **server** (hướng ngược lại), khoảng mỗi giây một lần, như một cách chứng minh vẫn còn trong ngân sách thời gian cho phép.

## 3. Bẻ thuật toán checksum

Lấy file offset của chuỗi `"its checksum is wrong"` / `"not a Grounded ticket"` rồi grep trong bản disassembly (`objdump -d`) tìm instruction dạng `lea ...(%rip) # <địa chỉ đó>`, sẽ dẫn thẳng tới hàm kiểm tra ticket. Hàm này cài đặt một vòng lặp kiểu CRC có khóa (keyed, reflected-CRC):

```python
def compute_state(key, payload8, table, const, xorkey):
    state = const ^ table[(key ^ xorkey) & 0xFF]
    for b in payload8:
        idx = (state & 0xFF) ^ b
        state = (state >> 8) ^ table[idx]
    return state & 0xFFFFFFFF

# ticket hợp lệ khi: compute_state(...) ^ checksum_lưu_trong_ticket == 0xFFFFFFFF
```

Hàm này thực ra hỗ trợ **2 phiên bản** ticket (client vẫn chấp nhận định dạng cũ của Dadnuvo để tương thích ngược):

| version | bảng (table)                                        | hằng số (const) | xor key |
|---------|------------------------------------------------------|------------------|---------|
| 1 (cũ)  | bảng CRC-32 chuẩn (IEEE 802.3, reflected)             | `0x6ed051`       | `0xEC`  |
| 2 (mới) | một bảng 256 phần tử **không chuẩn**, tự chế riêng (trích thẳng từ `.rodata` trong binary) | `0x2cd75c`       | `0x3F`  |

Server của Grounded yêu cầu dùng version 2. Bảng này không phải là một biến thể CRC đã biết nào cả, nên phải trích xuất trực tiếp từng byte từ binary chứ không suy ra được từ một đa thức (polynomial) có sẵn.

**Kiểm chứng:** tự tạo ticket giả bằng thuật toán này rồi đối chiếu với logic kiểm tra của client (và sau khi có proxy, đối chiếu với phản hồi của server thật) xác nhận checksum đã đúng hoàn toàn — server không còn phàn nàn về checksum nữa ngay khi dùng đúng bảng/hằng số/xor-key cho version 2. Điều duy nhất còn bị từ chối là một lớp kiểm tra khác, nói ở phần sau.

## 4. Lớp kiểm tra thời gian — vì sao giả mạo "ngây thơ" vẫn thất bại

Lần thử đầu tiên — chỉ đơn giản nhét một giá trị cực lớn vào trường timestamp 4-byte rồi ký lại checksum — bị từ chối với lỗi:

```
Error: the server dropped us: Dadnuvo: that ticket is from the future
```

Đây rõ ràng là một biện pháp đối phó có chủ đích: mô tả của bài Grounded nói thẳng *"Dad found the forum posts about getting around Dadnuvo and pushed a patch"* (Dad phát hiện các bài đăng trên diễn đàn bàn về cách lách Dadnuvo và đã vá lại) — nghĩa là chiêu "chỉ cần thổi phồng trường thời gian lên" ở bài trước giờ đã bị chặn cụ thể, nếu giá trị đó vượt quá xa so với đồng hồ thực của server.

Đào sâu thêm vào disassembly xác nhận **cơ chế gốc vẫn không đổi**: một ticket hợp lệ vẫn được cộng dồn vào bộ đếm ngân sách thời gian phía client, dùng đúng kiểu phép cộng Duration có kiểm tra tràn số (`checked_add`) như trước (chuỗi lỗi panic `"overflow when adding durations"` vẫn còn trong binary). Chỉ có phần **kiểm tra giới hạn** là chặt hơn: giờ server sẽ từ chối bất kỳ ticket giả nào có timestamp vượt quá xa so với đồng hồ thực của chính nó, thay vì chấp nhận (và cộng dồn) một bước nhảy lớn tùy ý.

Vậy nên hướng khắc phục không phải là "bỏ cuộc việc giả mạo", mà là "giả mạo sao cho *hợp lý, đáng tin*" — tăng từng khoảng nhỏ, thực tế, thay vì nhảy vọt một lần thật lớn.

## 5. Cách khai thác thực sự: chạy song song một proxy giả mạo ticket

Cách làm có hiệu quả:

1. Chạy một **proxy UDP** nhỏ, đứng giữa client thật và server thật:

   ```
   car-game-connect  <-->  proxy tại 127.0.0.1:<port>  <-->  chal.tuctf.com:7402
   ```

2. Proxy chuyển tiếp mọi gói tin y nguyên, **ngoại trừ** các gói ticket (`kind == 0x0e`, dài 32 byte) đi theo chiều từ client sang server. Với các gói đó, nó sẽ:
   - Đọc byte "key" và các trường chưa rõ nghĩa trong ticket gốc.
   - Thay trường timestamp bằng một giá trị mới, nhỏ và hợp lý (lấy mốc từ **chính timestamp mà server đã cấp** lúc đầu phiên, cộng thêm một khoảng nhỏ — không dùng đồng hồ hệ thống của máy local, để loại trừ khả năng lệch giờ máy) — giữ bước nhảy nằm trong ngưỡng mà lớp kiểm tra mới của server còn chấp nhận.
   - Ký lại checksum bằng đúng thuật toán version 2 đã bẻ được ở mục 3, để ticket vẫn hợp lệ.
   - Gửi gói đã bị sửa tiếp tới server thật.

3. `car-game-connect` được trỏ vào địa chỉ **của proxy** thay vì server thật:

   ```bash
   python3 grounded_proxy.py --listen <port> --server chal.tuctf.com:7402
   # ở terminal khác:
   ./car-game-connect 127.0.0.1:<port> --name <tên_của_bạn>
   ```

4. Nhờ proxy âm thầm "bơm thêm" trường thời gian mỗi khi client echo ticket lại (thay vì để đồng hồ đếm ngược của server đuổi kịp phiên chơi), "Dad" không bao giờ cắt kết nối nữa. Điều này giúp có đủ thời gian để lái (dùng autopilot, phím `p`) — đi hết toàn bộ đường đua từ đầu tới cuối, thay vì bị ngắt giữa chừng.

5. Khi hoàn thành trọn vẹn một vòng đua, flag được in thẳng ra ngay trong game:

   ```
   TUCTF{GR0UND3D_F0R_L1F3_1RAQ}
   ```

   (Ở bài gốc Dadnuvo, cùng cơ chế đồng hồ đó buộc phải ngắt kết nối sớm trước khi đọc hết được thông điệp trên các biển báo ven đường — chỉ đọc được phần đầu `TUCTF{` bằng cách đó. Cách giả mạo ticket ở Grounded né hoàn toàn vấn đề này: một khi đồng hồ không còn là yếu tố giới hạn nữa, bản thân trò chơi sẽ tiết lộ flag như một phần bình thường của việc hoàn thành cuộc đua, thay vì phải ghép từng chữ từ các biển báo lướt qua màn hình.)

## 6. Tóm tắt lỗ hổng

- Trạng thái quan trọng của game (còn bao nhiêu thời gian được chơi) một phần được **tự báo cáo bởi chính client** thông qua một ticket có ký (checksum), thay vì được server theo dõi độc quyền và đầy đủ.
- Cơ chế "ký" này chỉ là một phép checksum tĩnh, có thể đảo ngược, nằm ngay trong file binary được phát cho người chơi — không có khóa bí mật nào mà client không sở hữu, nên bất kỳ ai trích xuất được thuật toán đều có thể tự ký ticket tùy ý.
- Bản vá của bài sequel (từ chối timestamp phi lý) chỉ là một kiểm tra **hợp lý hóa (plausibility check)**, không phải một sửa đổi cấu trúc — nó thu hẹp kiểu tấn công từ "đòi thời gian vô hạn trong một lần" xuống thành "đòi thêm từng chút thời gian nhỏ, lặp đi lặp lại", nhưng không loại bỏ được khả năng client tự báo cáo ngay từ đầu.

## 7. Công cụ đã dùng

- `objdump -d` / `strings` / `readelf -l` — phân tích tĩnh file binary Rust đã bị strip; tìm cross-reference của chuỗi bằng cách khớp file offset trong `.rodata` với các instruction dạng `lea reg, [rip+disp] # <địa chỉ>`.
- `tcpdump` + `scapy` — bắt và phân tích giao thức UDP dạng plaintext.
- Một proxy UDP viết bằng Python tự chế (`grounded_proxy.py`) cài đặt lại thuật toán checksum đã bẻ được (cả thuật toán v1 cũ lẫn v2 mới) để giả mạo và ký lại ticket ngay trong lúc chạy.
