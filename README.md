# tool-t-o-video-11-2026

Công cụ tự động sản xuất video **2D Explainer / Edutainment** từ kịch bản YAML:
`kich_ban.yaml` → Giọng đọc AI (`edge-tts` + `WordBoundary` cache) → Nhạc nền & SFX (`sidechaincompress` + `loudnorm -14 LUFS`) → Đồ họa động & Phụ đề karaoke chạy theo từng từ → Xuất MP4 đa định dạng (`1:1`, `16:9`, `9:16`).

## Cấu trúc thư mục

```text
├── video_engine/          # Engine dùng chung (CLI, TTS cache, audio mix, visuals, parallel render)
│   ├── __main__.py
│   ├── tts.py
│   ├── audio.py
│   ├── visuals.py
│   └── render.py
├── du_an_buffet_199k/     # Dự án mẫu: Giải mã Kinh tế học Buffet 199K (YAML + assets)
├── du_an_dao_no/          # Dự án mẫu: Đảo nợ trong giới tài chính (32 cảnh + 10 bối cảnh 2D)
├── du_an_tap_hoa/         # Tài liệu & assets mẫu: Đế chế Tạp hóa & Đại lý
└── du_an_thu_nghiem/      # Tài liệu quy trình & thiết kế Mascot 20 poses
```

## Cài đặt

Yêu cầu Python 3.11+ và `ffmpeg` / `ffprobe` trong `PATH`.

```powershell
pip install -r requirements.txt
```

## Cách sử dụng

```powershell
# Xem trước nhanh 1 cảnh (540p, 15fps — chỉ 2-3 giây)
python -m video_engine du_an_dao_no --preview --scene 1

# Xem trước trọn bộ cả video (540p, dựng song song nhiều nhân CPU)
python -m video_engine du_an_dao_no --preview --format 1:1

# Xuất bản Full 1080p cho Facebook (1:1), YouTube (16:9), hoặc Reels/Shorts (9:16)
python -m video_engine du_an_dao_no --format 1:1
python -m video_engine du_an_dao_no --format 16:9
python -m video_engine du_an_dao_no --format 9:16

# Xuất cùng lúc cả 3 định dạng
python -m video_engine du_an_dao_no --format all
```

### Tùy chỉnh âm thanh & nhép miệng
- **Nhạc nền thật:** Thả file `.mp3` / `.wav` vào `<project>/assets/bgm/` (tự động hạ nhỏ khi có giọng đọc bằng `sidechaincompress`).
- **SFX thật:** Thả file `pop.wav`, `whoosh.wav`, `ding.wav`, `chaching.wav`, `thud.wav` vào `<project>/assets/sfx/`.
- **Nhép miệng (Lip-sync):** Đặt thêm file `*_open.png` cạnh pose thường trong `<project>/assets/poses/` (ví dụ `pose_01_explain_open.png`), engine tự động đóng/mở miệng theo độ to giọng đọc với bộ lọc hysteresis.
