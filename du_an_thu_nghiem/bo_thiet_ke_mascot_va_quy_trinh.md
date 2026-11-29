# BỘ THIẾT KẾ MASCOT & QUY TRÌNH DỰNG VIDEO (2D EXPLAINER)

Tài liệu này là bộ khung chuẩn (Production Bible) để bạn sản xuất video phong cách 2D Explainer giống video mẫu một cách **nhanh, đồng bộ và giảm dần chi phí biên** qua từng tập.

---

## 1. Hồ sơ Nhân vật Đại diện (Mascot Profile)

- **Tên gợi ý:** Cáo Kinh Tế (hoặc tự đặt tên kênh của bạn).
- **Tạo hình cốt lõi:**
  - Chú cáo cam nhân hóa, tai nhọn, nét mặt hơi tinh ranh, thông minh và pha chút "cà khịa".
  - **Trang phục cố định:** Áo sơ mi trắng + cà vạt xanh navy (tạo cảm giác "chuyên gia kinh tế nhưng bình dân").
  - **Phong cách vẽ:** 2D Flat Cartoon, nét viền đen dày đều (`thick black outline`), tô màu phẳng (cel-shading nhẹ), tỷ lệ đầu hơi to kiểu bán-chibi để biểu cảm khuôn mặt rõ nét kể cả khi xem trên màn hình điện thoại.
- **Ảnh mẫu đã tạo sẵn:** Xem tại `assets/mascot_cao_kinh_te_sheet.png` và `assets/boi_canh_quan_tra_da.png`.

---

## 2. Danh sách 20 Biểu cảm (Poses) Chuẩn cần có trong Kho Tài Nguyên

Khi thuê họa sĩ vẽ (hoặc tạo bằng AI rồi tách nền PNG), bạn chỉ cần chuẩn bị đúng 1 lần bộ **20 ảnh PNG nền trong suốt** dưới đây là đủ dựng cho 50–100 video:

### Nhóm A: Dẫn chuyện & Giải thích (dùng nhiều nhất — 60% thời lượng)
1. **Đứng nói bình thường** (2 phiên bản: miệng đóng + miệng mở để nhép theo nhịp nói).
2. **Chỉ tay 1 ngón lên trời** ("Aha! Lưu ý điểm này").
3. **Dang 2 tay giải thích** (so sánh A và B).
4. **Cầm micro phỏng vấn / dẫn chương trình** (mở đầu hoặc đặt câu hỏi).
5. **Đeo kính + cầm sách / giáo trình** (khi giải thích định nghĩa hàn lâm).
6. **Gõ laptop** (khi nói về số liệu, công việc văn phòng, dựng video).

### Nhóm B: Cảm xúc & Gây hài (giữ retention — 25% thời lượng)
7. **Cười nhếch mép, cầm cốc cà phê / trà đá** (tỏ vẻ hiểu đời, châm biếm nhẹ).
8. **Sốc / há hốc mồm, đổ mồ hôi** (khi đưa ra số liệu bất ngờ hoặc rủi ro).
9. **Nhún vai, nhắm mắt bất lực** ("Thì thực ra cũng đúng...").
10. **Giơ tay ngăn lại ("Khoan đã!")** (khi chuyển sang phần phản biện).
11. **Khóc lau nước mắt bằng khăn tay** (khi nói về lỗ vốn, khởi nghiệp khó khăn).
12. **Nằm gục xuống bàn / mệt mỏi** (áp lực, burnout).
13. **Cười lớn nhắm tịt mắt** (khi kể chuyện hài).
14. **Mắt lác / nghi ngờ liếc ngang** ("Nghe có vẻ sai sai...").

### Nhóm C: Tương tác & Kêu gọi hành động (15% thời lượng)
15. **Giơ ngón cái Like (👍)** (khẳng định bài học đúng).
16. **Suy nghĩ xoa cằm** (đặt câu hỏi mở).
17. **Cầm kính lúp soi** (phân tích sâu, bóc tách).
18. **Cầm tiền / máy tính bỏ túi** (khi tính toán giá vốn, lợi nhuận).
19. **Chỉ tay xuống dưới** (kêu gọi Comment ở cuối video).
20. **Vẫy tay chào tạm biệt** (Outro).

> **Mẹo dùng AI tự tạo thêm pose đồng nhất:** Dùng chính ảnh `mascot_cao_kinh_te_sheet.png` làm **Reference Image (ảnh tham chiếu)**, sau đó yêu cầu: *"Keep the exact same orange fox character, white shirt, navy blue tie, thick black outlines, flat 2D cartoon style on solid white background. Draw the character doing [mô tả tư thế mới]"*. Sau đó dùng công cụ tách nền (Remove.bg / Photoshop / Canva) để lưu thành PNG.

---

## 3. Bộ Nhận diện Đồ họa (Visual Style Guide)

Để video trông chuyên nghiệp như các kênh lớn, hãy khóa cứng 4 yếu tố sau thành **Template**:

| Thành phần | Quy chuẩn thiết kế |
| :--- | :--- |
| **Background chính** | 1. Nền giấy nhăn màu xám sáng (cho đoạn bình luận).<br>2. Nền bảng kẻ ô vuông tối `#1E1E24` (cho đoạn phân tích công thức, số liệu).<br>3. Cảnh đường phố/quán ăn 2D phẳng (cho đoạn kể chuyện). |
| **Font chữ** | Chọn 1 font tiếng Việt dày, bo tròn nhẹ hoặc đậm nét (VD: **Montserrat ExtraBold**, **UTM Avo Bold**, hoặc **SVN-Gilroy Heavy**). |
| **Style chữ nổi bật** | Chữ màu **Trắng** hoặc **Vàng `#FFD600`** / **Xanh cyan `#00E5FF`**, **Viền đen (Stroke)** dày 6–10px + **Bóng đổ (Drop Shadow)** để đọc rõ trên mọi nền. |
| **Hộp định nghĩa** | Hình chữ nhật bo góc, nền màu đơn sắc đậm (Xanh dương / Tím / Cam) độ mờ 90%, chữ trắng in hoa viết gọn 2–3 dòng. |

---

## 4. Quy trình Sản xuất 1 Video (Workflow thực chiến 4 bước)

### Bước 1: Thu âm & Dựng Audio trước (Audio First — Bắt buộc!)
- Đọc kịch bản `kich_ban_tra_da_via_he.md` bằng micro rời (hoặc điện thoại trong phòng kín ít vang).
- Đưa vào **Audacity** (miễn phí) hoặc **CapCut PC**:
  - Bật **Noise Reduction** (lọc ồn) + **Loudness Normalization** (đều âm lượng).
  - Dùng tính năng **Auto Cut Silence** (hoặc cắt tay) bỏ toàn bộ khoảng nghỉ thở > 0.25 giây. Nhịp audio phải liền mạch, dồn dập.

### Bước 2: Lắp ráp Hình ảnh trên Timeline (CapCut PC hoặc Premiere Pro)
- Tạo project chuẩn **16:9 (`1920×1080`, `30 fps`)**.
- Đặt lớp theo thứ tự từ dưới lên trên:
  - **Track 1 (Dưới cùng):** Background (giấy nhăn / bảng lưới / bối cảnh quán trà đá).
  - **Track 2:** Ảnh minh họa phụ trợ (icon, biểu đồ, ảnh chụp màn hình báo chí).
  - **Track 3:** Nhân vật Cáo Cam (PNG nền trong suốt).
  - **Track 4 (Trên cùng):** Text từ khóa & Hộp định nghĩa.
- **Kỹ thuật làm nhân vật "sống động" trong 3 giây:**
  - Mỗi lần đổi Pose nhân vật, gán hiệu ứng **Animation In: Pop / Zoom In nhẹ (0.15s)**.
  - Dùng 2–3 keyframe xoay nhẹ góc `-2°` đến `+2°` hoặc nhún lên xuống nhẹ mỗi khi nhân vật nhấn giọng.

### Bước 3: Thêm Nhạc nền & Sound Effects (SFX)
- Tải sẵn bộ **10 SFX cốt lõi** dùng cho mọi video: `Pop`, `Whoosh`, `Ding`, `Cha-ching`, `Buzzer`, `Boing`, `Thud`, `Paper rustle`, `Record scratch`, `Keyboard click`.
- Quy tắc vàng: **Mỗi khi có 1 vật thể hoặc dòng chữ mới xuất hiện → thả 1 tiếng `Pop` hoặc `Whoosh`**.
- Nhạc nền để âm lượng khoảng `-20dB` (đủ nghe rộn ràng nhưng không bao giờ át giọng đọc).

### Bước 4: Đóng gói đa nền tảng (1 lần dựng, đăng 3 nơi)
1. **YouTube:** Xuất file gốc `16:9` (1080p).
2. **Facebook Watch (giống video mẫu):** Tạo khung `1:1` (`1080×1080`), đặt video `16:9` vào giữa, copy video xuống lớp dưới phóng to + làm mờ (Gaussian Blur) để lấp đầy phần trên/dưới, rồi chèn 2 dòng tiêu đề màu vàng viền đen cố định ở trên và dưới.
3. **TikTok / Reels / Shorts:** Cắt riêng từng khái niệm (VD: chỉ cắt riêng đoạn *Khái niệm 1: Biên lợi nhuận 80% của trà đá*, dài ~60 giây) đưa vào khung `9:16` để đăng kéo view về kênh chính.
