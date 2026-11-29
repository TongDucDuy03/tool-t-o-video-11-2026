import math
import os
import subprocess
import time
import wave
from gtts import gTTS
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = r"c:\Users\IEC\Documents\Video\du_an_buffet_199k"
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SCENES_DIR = os.path.join(ASSETS_DIR, "scenes")
POSES_DIR = os.path.join(ASSETS_DIR, "poses")
BUILD_DIR = os.path.join(BASE_DIR, "build")
os.makedirs(BUILD_DIR, exist_ok=True)

OUT_VIDEO = os.path.join(BASE_DIR, "giai_ma_buffet_199k_full.mp4")

W, H = 720, 720
MAIN_W, MAIN_H = 720, 405
MAIN_Y = (H - MAIN_H) // 2  # 157
FPS = 30
SR = 44100

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

# 34 phân cảnh chuyên sâu bám sát kich_ban_full_buffet_199k.md (~6.5 - 7.5 phút)
SCENES = [
    # --- PHẦN 1: HOOK ---
    {
        "id": 1,
        "text": "Mỗi lần rủ nhau đi ăn Buffet một trăm chín mươi chín nghìn, tôi cá là trong nhóm bạn kiểu gì cũng có một chiến thần tuyên bố hùng hồn: Hôm nay tao nhịn đói từ sáng, vào đó tuyệt đối không ăn cơm, chỉ gắp thịt bò Mỹ với tôm sú, ăn cho sập quán luôn!",
        "bg": "01_buffet_entrance",
        "pose": None,
        "headline": "CHIẾN THẦN BUFFET 199K",
        "sfx": "whoosh",
    },
    {
        "id": 2,
        "text": "Hai tiếng sau, bạn ôm cái bụng căng như trống bước ra khỏi cửa, thở không ra hơi nhưng lòng đầy tự hào: Chuyến này chắc chắn mình ăn lời của chủ quán ít nhất bốn trăm nghìn!",
        "bg": "01_buffet_entrance_blur",
        "pose": "pose_02_coffee.png",
        "pose_side": "left",
        "headline": "TƯỞNG ĂN LỜI 400K?!",
        "subline": "NHƯNG SỰ THẬT THÌ SAO?",
        "sfx": "pop",
    },
    {
        "id": 3,
        "text": "Xin lỗi phải nói sự thật phũ phàng này: ngay lúc bạn đang tự hào vì ăn lỗ vốn của quán, thì đằng sau quầy thu ngân, chủ quán Buffet đang mỉm cười rất tươi, vì họ vừa kiếm lời còn cao hơn cả nhà hàng gọi món!",
        "bg": "paper",
        "pose": "pose_09_cash.png",
        "pose_side": "right",
        "headline": "CHỦ QUÁN VẪN LÃI ĐẬM!",
        "subline": "BIÊN LỢI NHUẬN CỰC KHỦNG",
        "sfx": "chaching",
    },
    {
        "id": 4,
        "text": "Làm sao một suất ăn thả ga một trăm chín mươi chín nghìn lại có thể sinh lời khủng đến vậy? Hôm nay, hãy cầm kính lúp lên và bóc tách từng đồng một trong Đế chế kinh tế học của Buffet!",
        "bg": "01_buffet_entrance_blur",
        "pose": "pose_08_magnifier.png",
        "pose_side": "left",
        "headline": "GIẢI MÃ KINH TẾ HỌC",
        "subline": "BẪY BUFFET 199K",
        "sfx": "ding",
    },

    # --- PHẦN 2: UNIT ECONOMICS ---
    {
        "id": 5,
        "text": "Đầu tiên, hãy bỏ cảm tính sang một bên và nhìn vào Kinh tế đơn vị, tức Unit Economics của một suất Buffet. Bạn hay nghĩ: mình ăn hết năm đĩa thịt bò, ra siêu thị mua chỗ đó chắc phải mất ba trăm nghìn!",
        "bg": "02_wholesale_meat",
        "pose": "pose_10_think.png",
        "pose_side": "left",
        "headline": "BÓC TÁCH UNIT ECONOMICS",
        "subline": "GIÁ VỐN THỰC SỰ LÀ BAO NHIÊU?",
        "sfx": "pop",
    },
    {
        "id": 6,
        "text": "Nhầm to rồi! Bạn mua lẻ nửa ký ba chỉ bò Mỹ ở siêu thị với giá một trăm năm mươi đến một trăm tám mươi nghìn. Nhưng các chuỗi Buffet lớn nhập trực tiếp theo tấn, theo container thịt đông lạnh từ nguồn sỉ.",
        "bg": "02_wholesale_meat",
        "pose": None,
        "headline": "MUA LẺ SIÊU THỊ vs NHẬP SỈ CONTAINER",
        "sfx": "whoosh",
    },
    {
        "id": 7,
        "text": "Giá vốn thực tế của một ký ba chỉ bò Mỹ nhập sỉ chỉ rơi vào khoảng một trăm mười đến một trăm ba mươi lăm nghìn đồng, tức là chỉ hơn mười một nghìn cho một lạng thịt!",
        "bg": "grid",
        "pose": "pose_04_laptop.png",
        "pose_side": "left",
        "math_box": {
            "title": "GIÁ NHẬP SỈ THỰC TẾ",
            "rows": [
                "Mua lẻ siêu thị: ~320.000Đ / KG",
                "Chuỗi nhập sỉ: ~120.000Đ / KG",
                "CHỈ ~12.000Đ / 1 LẠNG BÒ MỸ!",
            ],
        },
        "sfx": "ding",
    },
    {
        "id": 8,
        "text": "Bây giờ hãy tính sức ăn trung bình của một người trưởng thành. Dù bạn có nhịn đói từ sáng, dung tích dạ dày con người khi giãn tối đa cũng chỉ khoảng một đến một phẩy năm lít, tương đương tối đa năm trăm đến bảy trăm gram tổng đồ ăn.",
        "bg": "paper",
        "pose": "pose_01_explain.png",
        "pose_side": "left",
        "def_box": {
            "color": (21, 101, 192),
            "title": "GIỚI HẠN SINH HỌC DẠ DÀY",
            "subtitle": "SỨC ĂN TRUNG BÌNH: 500G - 700G",
            "body": "Bao gồm tất cả: thịt nướng, rau, nấm, kim chi, súp và tráng miệng. Rất hiếm ai ăn vượt quá 1kg!",
        },
        "sfx": "pop",
    },
    {
        "id": 9,
        "text": "Giả sử trong đó có tới bốn trăm gram là thịt bò và hải sản, cộng thêm rau, nước sốt và tráng miệng, thì tổng giá vốn nguyên liệu cho một khách ăn khỏe chỉ rơi vào khoảng sáu mươi đến bảy mươi lăm nghìn đồng!",
        "bg": "grid",
        "pose": "pose_03_shock.png",
        "pose_side": "left",
        "chart": {
            "title": "GIÁ VỐN vs GIÁ VÉ BUFFET (NGHÌN ĐỒNG)",
            "unit": "K",
            "bars": [
                ("Giá vốn (COGS)", 65, (255, 183, 77)),
                ("Giá vé thu về", 199, (76, 175, 80)),
            ],
        },
        "sfx": "chaching",
    },
    {
        "id": 10,
        "text": "Thu về một trăm chín mươi chín nghìn, giá vốn nguyên liệu thực tế chưa tới ba mươi lăm phần trăm! Bạn thấy chủ quán lỗ chỗ nào chưa?",
        "bg": "grid",
        "pose": "pose_02_coffee.png",
        "pose_side": "right",
        "headline": "GIÁ VỐN CHỈ ~33%!",
        "subline": "CHỦ QUÁN CHƯA BAO GIỜ LỖ",
        "sfx": "pop",
    },

    # --- PHẦN 3: BẪY TÂM LÝ #1 — CHOICE ARCHITECTURE ---
    {
        "id": 11,
        "text": "Nhưng sáu mươi lăm nghìn mới là con số trung bình. Để ép giá vốn xuống thấp hơn nữa, các chủ quán Buffet là bậc thầy của một bộ môn kinh tế học từng đoạt giải Nobel: Kiến trúc lựa chọn, hay Choice Architecture!",
        "bg": "03_buffet_line",
        "pose": "pose_08_magnifier.png",
        "pose_side": "left",
        "def_box": {
            "color": (94, 53, 177),
            "title": "KIẾN TRÚC LỰA CHỌN",
            "subtitle": "(CHOICE ARCHITECTURE)",
            "body": "Sắp xếp môi trường và thứ tự món ăn để khách hàng TỰ NGUYỆN chọn món có lợi nhất cho chủ quán!",
        },
        "sfx": "ding",
    },
    {
        "id": 12,
        "text": "Bạn để ý sơ đồ quầy lấy đồ mà xem. Ngay đầu lối vào, nơi bạn đang đói cồn cào và mất bình tĩnh nhất, luôn là các món tinh bột và đồ chiên rán thơm nức mũi: khoai tây chiên, cơm chiên, mì xào, bánh mì bơ tỏi và súp.",
        "bg": "03_buffet_line",
        "pose": None,
        "headline": "BẪY QUẦY LINE: TINH BỘT ĐỨNG ĐẦU!",
        "sfx": "whoosh",
    },
    {
        "id": 13,
        "text": "Trong khi đó, thịt bò ngon và hải sản luôn nằm tít ở cuối dãy, thậm chí phải chờ nhân viên lên từng mẻ nhỏ. Theo phản xạ, tám mươi phần trăm khách hàng sẽ xúc một chút đồ khai vị cho đỡ đói.",
        "bg": "grid",
        "pose": "pose_01_explain.png",
        "pose_side": "left",
        "flow": ["1. SÚP & SALAD (ĐẦU QUẦY)", "2. KHOAI CHIÊN & CƠM", "3. XÚC XÍCH & GÀ RÁN", "4. THỊT BÒ & TÔM (CUỐI QUẦY)"],
        "sfx": "pop",
    },
    {
        "id": 14,
        "text": "Chỉ cần một bát súp, vài miếng khoai tây chiên và hai lát bánh mì, bạn vừa tự tay lấp đầy bốn mươi phần trăm dạ dày bằng những nguyên liệu có giá vốn chỉ khoảng năm nghìn đồng!",
        "bg": "grid",
        "pose": "pose_03_shock.png",
        "pose_side": "left",
        "chart": {
            "title": "DUNG TÍCH DẠ DÀY BỊ LẤP ĐẦY (%)",
            "unit": "%",
            "bars": [
                ("Tinh bột giá rẻ", 40, (255, 183, 77)),
                ("Thịt & Hải sản", 45, (239, 83, 80)),
                ("Nước & Tráng miệng", 15, (100, 181, 246)),
            ],
        },
        "sfx": "chaching",
    },
    {
        "id": 15,
        "text": "Chưa hết đâu! Hãy nhìn dụng cụ gắp đồ: muôi múc súp, múc cơm thì sâu và to đùng; nhưng kẹp gắp tôm và thịt bò thì nhỏ xíu, chỉ gắp được từng miếng mỏng tang. Não người rất lười phải đứng gắp lặp đi lặp lại hai mươi lần trước ánh mắt người xếp hàng sau lưng, thế là bạn tự động lấy ít thịt hơn!",
        "bg": "paper",
        "pose": "pose_02_coffee.png",
        "pose_side": "right",
        "headline": "MUÔI CƠM TO ĐÙNG",
        "subline": "KẸP THỊT BÉ XÍU = TÂM LÝ LƯỜI GẮP!",
        "sfx": "pop",
    },

    # --- PHẦN 4: BẪY TÂM LÝ #2 — DECOY EFFECT ---
    {
        "id": 16,
        "text": "Bây giờ hãy nói đến cái bẫy tinh vi nhất mà hầu như ai đi ăn Buffet cũng từng dính: Hiệu ứng chim mồi, hay Decoy Effect!",
        "bg": "04_decoy_menu",
        "pose": None,
        "headline": "BẪY MENU: HIỆU ỨNG CHIM MỒI",
        "sfx": "whoosh",
    },
    {
        "id": 17,
        "text": "Biển quảng cáo ngoài đường treo to đùng chữ: Buffet chỉ từ một trăm chín mươi chín nghìn! Nhưng khi bạn ngồi vào bàn mở menu ra, bạn sẽ thấy có tới ba mức giá khác nhau.",
        "bg": "grid",
        "pose": "pose_08_magnifier.png",
        "pose_side": "left",
        "menu_decoy": True,
        "sfx": "ding",
    },
    {
        "id": 18,
        "text": "Gói một trăm chín mươi chín nghìn chỉ có thịt heo và vài món cơ bản. Gói hai trăm sáu mươi chín nghìn có thêm bò Mỹ, bạch tuộc, lẩu hai ngăn. Và gói ba trăm hai mươi chín nghìn có thêm hải sản cao cấp.",
        "bg": "grid",
        "pose": "pose_01_explain.png",
        "pose_side": "left",
        "menu_decoy": True,
        "sfx": "pop",
    },
    {
        "id": 19,
        "text": "Tâm lý bạn lúc đó lập tức nhảy số: Đằng nào cũng mất công đi ăn, thêm có bảy mươi nghìn mà được ăn bò Mỹ với hải sản, tội gì ăn gói cơ bản! Chúc mừng, gói một trăm chín mươi chín nghìn chỉ là mồi câu kéo bạn vào cửa, mục tiêu thật sự chủ quán muốn bán là gói hai trăm sáu mươi chín nghìn!",
        "bg": "04_decoy_menu",
        "pose": "pose_09_cash.png",
        "pose_side": "right",
        "def_box": {
            "color": (198, 40, 40),
            "title": "HIỆU ỨNG CHIM MỒI (DECOY)",
            "subtitle": "199K LÀ MỒI — 269K MỚI LÀ ĐÍCH!",
            "body": "Doanh thu/khách tăng +35%, trong khi giá vốn chênh lệch thực tế chỉ tăng thêm ~15K - 20K!",
        },
        "sfx": "chaching",
    },

    # --- PHẦN 5: LỢI ÍCH CẬN BIÊN & CÚ CHỐT HẠ NƯỚC NGỌT ---
    {
        "id": 20,
        "text": "Kể cả khi bạn tỉnh táo vượt qua hết mọi bẫy trên, bạn vẫn phải đối đầu với một quy luật sinh học lẫn kinh tế học không thể chống lại: Quy luật lợi ích cận biên giảm dần!",
        "bg": "grid",
        "pose": "pose_01_explain.png",
        "pose_side": "left",
        "curve_chart": True,
        "sfx": "ding",
    },
    {
        "id": 21,
        "text": "Miếng thịt bò nướng đầu tiên chấm sốt me ngon mười điểm. Miếng thứ năm còn tám điểm. Miếng thứ mười lăm chỉ còn ba điểm. Đến miếng thứ hai mươi lăm, vị ngon rơi xuống âm điểm vì cơ thể tiết ra hormone báo no và ngấy mỡ!",
        "bg": "grid",
        "pose": "pose_06_shrug.png",
        "pose_side": "left",
        "curve_chart": True,
        "sfx": "pop",
    },
    {
        "id": 22,
        "text": "Và để đẩy nhanh quá trình ngấy đó, thịt ở quán Buffet luôn được tẩm ướp rất đậm gia vị, hơi mặn hoặc cay nhẹ. Khát nước quá thì phải làm gì? Gọi ngay lon Coca hoặc ly trà đào!",
        "bg": "05_soda_upsell",
        "pose": None,
        "headline": "THỊT ƯỚP ĐẬM → KHÁT NƯỚC → GỌI NƯỚC NGỌT!",
        "sfx": "whoosh",
    },
    {
        "id": 23,
        "text": "Nhìn kỹ góc dưới menu nhé: một trăm chín mươi chín nghìn chưa bao gồm thuế VAT và đồ uống! Một lon nước ngọt giá nhập bảy nghìn, bán ra ba mươi lăm nghìn, biên lợi nhuận lên tới bốn trăm phần trăm!",
        "bg": "05_soda_upsell",
        "pose": "pose_03_shock.png",
        "pose_side": "left",
        "def_box": {
            "color": (0, 131, 143),
            "title": "BÁN CHÉO NƯỚC UỐNG",
            "subtitle": "BIÊN LỢI NHUẬN LÊN TỚI 400%!",
            "body": "Coca nhập 7K → Bán 35K. Nước có ga sinh khí làm đầy bụng nhanh gấp rưỡi → Khách ăn ít thịt hơn!",
        },
        "sfx": "chaching",
    },
    {
        "id": 24,
        "text": "Cộng dồn lại hóa đơn thực tế lúc tính tiền: gói hai trăm sáu mươi chín nghìn, cộng nước ngọt ba mươi lăm nghìn, khăn lạnh năm nghìn, cộng tám phần trăm VAT là ba trăm ba mươi tư nghìn đồng! Một cú bán chéo hoàn hảo ở cả hai đầu!",
        "bg": "grid",
        "pose": "pose_04_laptop.png",
        "pose_side": "left",
        "math_box": {
            "title": "HÓA ĐƠN THỰC TẾ KHI RA VỀ",
            "rows": [
                "Gói bò Mỹ (Decoy): 269.000Đ",
                "Nước ngọt + Khăn lạnh: 40.000Đ",
                "Cộng VAT 8% = 334.000Đ / NGƯỜI!",
            ],
        },
        "sfx": "chaching",
    },

    # --- PHẦN 6: LUẬT SỐ LỚN & 3 TỬ HUYỆT PHÁ SẢN ---
    {
        "id": 25,
        "text": "Nhiều bạn bảo: Thế gặp mấy ông tập gym ăn một lúc hai ký thịt thì quán vỡ nợ à? Không hề! Ngành Buffet vận hành dựa trên Luật số lớn, hay Law of Large Numbers.",
        "bg": "06_big_eater_vs_group",
        "pose": None,
        "headline": "LUẬT SỐ LỚN: 1 CHIẾN THẦN vs 3 NGƯỜI ĂN ÍT",
        "sfx": "pop",
    },
    {
        "id": 26,
        "text": "Cứ một chiến thần ăn khỏe, thì đi cùng bàn đó luôn có ba hoặc bốn người ăn rất ít: các bạn nữ sợ tăng cân, người lớn tuổi, hoặc trẻ em ăn vài miếng xúc xích là no. Tính bình quân trên một trăm khách một tối, chủ quán luôn thắng!",
        "bg": "06_big_eater_vs_group",
        "pose": "pose_07_thumbsup.png",
        "pose_side": "right",
        "def_box": {
            "color": (46, 125, 50),
            "title": "LUẬT SỐ LỚN & TỰ PHỤC VỤ",
            "subtitle": "CẮT GIẢM 50% NHÂN SỰ PHỤC VỤ",
            "body": "Khách hàng tự đi lấy đồ ăn = Lao động miễn phí cho nhà hàng! Tối ưu chi phí nhân sự cực khủng.",
        },
        "sfx": "ding",
    },
    {
        "id": 27,
        "text": "Khoan đã! Nghe có vẻ là cỗ máy in tiền, vậy tại sao vẫn có hàng loạt quán Buffet đóng cửa chỉ sau sáu tháng? Vì mô hình này có ba tử huyệt chết người!",
        "bg": "grid",
        "pose": "pose_11_stop.png",
        "pose_side": "left",
        "headline": "KHOAN ĐÃ!",
        "subline": "3 TỬ HUYỆT KHIẾN QUÁN BUFFET PHÁ SẢN",
        "sfx": "thud",
        "mood": "serious",
    },
    {
        "id": 28,
        "text": "Thứ nhất là Lãng phí thực phẩm, hay Food Waste. Quán gọi món chỉ nấu khi có khách đặt, còn Buffet phải bày sẵn cả trăm khay đồ tươi sống. Hôm nào trời mưa vắng khách, toàn bộ đồ bày ra cuối tối phải đổ bỏ, lỗ trắng tay!",
        "bg": "07_food_waste_clock",
        "pose": "pose_12_cry.png",
        "pose_side": "left",
        "badges": ["FOOD WASTE (ĐỒ THỪA)", "TRỜI MƯA = ĐỔ BỎ HẾT", "PHẠT TIỀN LẤY THỪA"],
        "sfx": "thud",
        "mood": "serious",
    },
    {
        "id": 29,
        "text": "Thứ hai là Tốc độ quay vòng bàn, gọi là Table Turnover Rate. Nếu khách trả một trăm chín mươi chín nghìn nhưng ngồi buôn chuyện bốn tiếng đồng hồ không về, quán mất trắng hai lượt khách mới. Đó là lý do các chuỗi lớn luôn giới hạn thời gian ăn tối đa chín mươi phút!",
        "bg": "07_food_waste_clock",
        "pose": "pose_03_shock.png",
        "pose_side": "right",
        "def_box": {
            "color": (198, 40, 40),
            "title": "VÒNG QUAY BÀN (90 PHÚT)",
            "subtitle": "(TABLE TURNOVER RATE)",
            "body": "Khách ngồi quá lâu = Kẹt bàn giờ vàng = Đứt doanh thu. Giới hạn 90 phút là bắt buộc để sống sót!",
        },
        "sfx": "whoosh",
        "mood": "serious",
    },
    {
        "id": 30,
        "text": "Thứ ba là áp lực chi phí cố định khổng lồ. Để bày được quầy line hoành tráng, quán bắt buộc phải thuê mặt bằng rộng hàng trăm mét vuông và gánh hóa đơn điện máy lạnh, hệ thống hút mùi cực khủng mỗi tháng.",
        "bg": "paper",
        "pose": "pose_12_cry.png",
        "pose_side": "left",
        "headline": "CHI PHÍ CỐ ĐỊNH KHỔNG LỒ",
        "subline": "MẶT BẰNG RỘNG + ĐIỆN HÚT MÙI + BẾP TỔNG",
        "sfx": "thud",
        "mood": "serious",
    },

    # --- PHẦN 7: KẾT LUẬN ---
    {
        "id": 31,
        "text": "Tóm lại, bữa Buffet một trăm chín mươi chín nghìn không phải là một cuộc chiến ăn thua giữa bạn và chủ quán. Thực chất, bạn đang trả tiền để mua sự tự do tâm lý: cảm giác được ăn thả ga mà không phải lo nhìn giá từng đĩa.",
        "bg": "01_buffet_entrance",
        "pose": "pose_05_mic.png",
        "pose_side": "left",
        "headline": "MUA SỰ TỰ DO TÂM LÝ",
        "subline": "ĂN THẢ GA KHÔNG LO NHÌN GIÁ!",
        "sfx": "ding",
    },
    {
        "id": 32,
        "text": "Còn chủ quán thì dùng kinh tế học hành vi, luật số lớn và kỹ thuật định giá để đảm bảo cuộc chơi này luôn có lãi. Một thỏa thuận mà cả hai bên đều cảm thấy mình là người chiến thắng!",
        "bg": "01_buffet_entrance_blur",
        "pose": "pose_07_thumbsup.png",
        "pose_side": "right",
        "headline": "WIN - WIN BẰNG KINH TẾ HỌC!",
        "subline": "KHÁCH VUI LÒNG — QUÁN CÓ LÃI",
        "sfx": "chaching",
    },
    {
        "id": 33,
        "text": "Còn bạn, mỗi lần đi ăn Buffet bạn thuộc team ăn cho vui hay team quyết tâm gỡ vốn của chủ quán? Và bạn muốn mình dùng kinh tế học giải mã mô hình kinh doanh nào ở tập tiếp theo? Comment ngay bên dưới cho mình biết nhé!",
        "bg": "01_buffet_entrance",
        "pose": "pose_05_mic.png",
        "pose_side": "left",
        "headline": "BẠN THUỘC TEAM NÀO?",
        "subline": "COMMENT CHỦ ĐỀ TẬP TIẾP THEO NHÉ!",
        "sfx": "pop",
    },
]


def get_duration(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "quiet", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ]).decode().strip()
    return float(out)


def generate_all_tts() -> list[float]:
    """Fast-paced, punchy broadcast Vietnamese narration."""
    durations = []
    af = (
        "atempo=1.24,"
        "silenceremove=start_periods=1:start_silence=0.03:start_threshold=-42dB:"
        "stop_periods=-1:stop_duration=0.14:stop_threshold=-38dB,"
        "areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-42dB,areverse,"
        "equalizer=f=180:width_type=h:width=100:g=2.5,"
        "equalizer=f=3000:width_type=h:width=1500:g=3.5,"
        "acompressor=threshold=-18dB:ratio=3.5:attack=6:release=90:makeup=3.0,"
        "alimiter=limit=0.92"
    )
    for sc in SCENES:
        mp3_path = os.path.join(BUILD_DIR, f"vo_{sc['id']:02d}.mp3")
        wav_path = os.path.join(BUILD_DIR, f"vo_{sc['id']:02d}.wav")
        clean = sc["text"].replace("—", ",").replace("...", ",").strip()
        tts = gTTS(text=clean, lang="vi", slow=False)
        tts.save(mp3_path)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", mp3_path,
            "-af", af, "-ar", str(SR), "-ac", "2", wav_path
        ], check=True)
        dur = get_duration(wav_path) + 0.18
        durations.append(dur)
        print(f"Scene {sc['id']:02d}: {dur:.2f}s")
    print(f"TOTAL DURATION: {sum(durations):.1f}s ({sum(durations)/60:.2f} min)")
    return durations


def synth_sfx(kind: str) -> np.ndarray:
    if kind == "pop":
        t = np.linspace(0, 0.11, int(SR * 0.11), endpoint=False)
        freq = 360 + 540 * np.exp(-t * 38)
        sig = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 30) * 0.32
    elif kind == "ding":
        t = np.linspace(0, 0.42, int(SR * 0.42), endpoint=False)
        sig = (np.sin(2 * np.pi * 1046.5 * t) + 0.45 * np.sin(2 * np.pi * 1568.0 * t)) * np.exp(-t * 8.5) * 0.20
    elif kind == "chaching":
        t = np.linspace(0, 0.48, int(SR * 0.48), endpoint=False)
        s1 = np.sin(2 * np.pi * 1318.5 * t) * np.exp(-t * 16) * (t < 0.11)
        t2 = np.maximum(0, t - 0.085)
        s2 = (np.sin(2 * np.pi * 2093.0 * t2) + 0.4 * np.sin(2 * np.pi * 2637.0 * t2)) * np.exp(-t2 * 9.5) * (t >= 0.085)
        sig = (s1 + s2) * 0.20
    elif kind == "thud":
        t = np.linspace(0, 0.22, int(SR * 0.22), endpoint=False)
        freq = 135 * np.exp(-t * 18) + 42
        sig = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 14) * 0.36
    else:  # whoosh
        t = np.linspace(0, 0.20, int(SR * 0.20), endpoint=False)
        noise = np.random.default_rng(42).normal(0, 1, len(t))
        env = np.sin(np.pi * t / 0.20) ** 2
        sig = np.convolve(noise, np.ones(16) / 16, mode="same") * env * 0.25
    return np.stack([sig, sig], axis=1).astype(np.float32)


def synth_bgm(total_sec: float, serious_start: float, serious_end: float) -> np.ndarray:
    n = int(SR * total_sec)
    upbeat_chords = [
        [293.66, 369.99, 440.00, 554.37],  # Dmaj7 (fresh vibe)
        [246.94, 293.66, 369.99, 440.00],  # Bm7
        [196.00, 246.94, 293.66, 369.99],  # Gmaj7
        [220.00, 277.18, 329.63, 392.00],  # A7
    ]
    serious_chords = [
        [220.00, 261.63, 329.63],
        [174.61, 220.00, 261.63],
        [146.83, 174.61, 220.00],
        [164.81, 196.00, 246.94],
    ]
    chord_dur = 2.0
    sig = np.zeros(n, dtype=np.float32)
    step = int(SR * chord_dur)
    for start in range(0, n, step):
        end = min(n, start + step)
        cur_sec = start / SR
        bank = serious_chords if (serious_start <= cur_sec <= serious_end) else upbeat_chords
        idx = (start // step) % len(bank)
        seg_t = np.arange(end - start, dtype=np.float32) / SR
        env = np.minimum(1.0, seg_t / 0.10) * np.exp(-seg_t * 0.65)
        c_sig = np.zeros(end - start, dtype=np.float32)
        for f in bank[idx]:
            c_sig += np.sin(2 * np.pi * f * seg_t) * 0.20
        bass_f = bank[idx][0] / 2.0
        c_sig += np.sin(2 * np.pi * bass_f * seg_t) * 0.34 * np.exp(-seg_t * 1.1)
        sig[start:end] = c_sig * env

    beat = int(SR * 0.5)
    rng = np.random.default_rng(77)
    for bi, b in enumerate(range(0, n, beat)):
        hl = min(int(SR * 0.025), n - b)
        ht = np.arange(hl, dtype=np.float32) / SR
        sig[b:b + hl] += rng.normal(0, 0.032, hl).astype(np.float32) * np.exp(-ht * 95)
        if bi % 2 == 0:
            kl = min(int(SR * 0.09), n - b)
            kt = np.arange(kl, dtype=np.float32) / SR
            kf = 100 * np.exp(-kt * 25) + 45
            sig[b:b + kl] += np.sin(2 * np.pi * np.cumsum(kf) / SR).astype(np.float32) * np.exp(-kt * 20) * 0.22

    sig *= 0.085
    return np.stack([sig, sig], axis=1)


def read_wav_float(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        raw = wf.readframes(wf.getnframes())
        return (np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0).reshape(-1, 2)


def build_master_audio(durations: list[float]) -> str:
    total_sec = sum(durations)
    total_samples = int(math.ceil(total_sec * SR))
    t_acc = 0.0
    s_start, s_end = total_sec, total_sec
    for sc, dur in zip(SCENES, durations):
        if sc.get("mood") == "serious":
            s_start = min(s_start, t_acc)
            s_end = t_acc + dur
        t_acc += dur

    mix = synth_bgm(total_sec + 0.5, s_start, s_end)[:total_samples]
    cursor = 0
    for sc, dur in zip(SCENES, durations):
        vo_path = os.path.join(BUILD_DIR, f"vo_{sc['id']:02d}.wav")
        vo = read_wav_float(vo_path)
        end_vo = min(total_samples, cursor + len(vo))
        mix[cursor:end_vo] += vo[:end_vo - cursor] * 0.96

        sfx = synth_sfx(sc["sfx"])
        end_sfx = min(total_samples, cursor + len(sfx))
        mix[cursor:end_sfx] += sfx[:end_sfx - cursor]
        cursor += int(round(dur * SR))

    mix = np.clip(mix, -0.98, 0.98)
    out_wav = os.path.join(BUILD_DIR, "master_audio.wav")
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out_wav


# --- Visual Helpers ---
def make_grid_bg() -> Image.Image:
    img = Image.new("RGB", (MAIN_W, MAIN_H), (26, 29, 36))
    draw = ImageDraw.Draw(img)
    for x in range(0, MAIN_W, 36):
        draw.line([(x, 0), (x, MAIN_H)], fill=(40, 44, 54), width=1)
    for y in range(0, MAIN_H, 36):
        draw.line([(0, y), (MAIN_W, y)], fill=(40, 44, 54), width=1)
    return img


def make_paper_bg() -> Image.Image:
    rng = np.random.default_rng(7)
    base = np.full((MAIN_H, MAIN_W), 228, dtype=np.float32)
    noise = rng.normal(0, 5.0, (MAIN_H, MAIN_W)).astype(np.float32)
    yy, xx = np.mgrid[0:MAIN_H, 0:MAIN_W]
    dist = np.sqrt(((xx - MAIN_W / 2) / (MAIN_W / 1.7)) ** 2 + ((yy - MAIN_H / 2) / (MAIN_H / 1.4)) ** 2)
    vignette = np.clip(1.0 - 0.34 * (dist ** 2), 0.56, 1.0)
    arr = np.clip((base + noise) * vignette, 0, 255).astype(np.uint8)
    return Image.fromarray(np.stack([arr, arr, arr], axis=2), mode="RGB")


def draw_outlined_text(draw: ImageDraw.Draw, xy, text, font, fill=(255, 255, 255), stroke_fill=(0, 0, 0), stroke_width=5, anchor="mm"):
    draw.text((xy[0] + 2, xy[1] + 3), text, font=font, fill=(0, 0, 0), anchor=anchor, stroke_width=stroke_width, stroke_fill=(0, 0, 0))
    draw.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=stroke_width, stroke_fill=stroke_fill)


def draw_red_x(draw: ImageDraw.Draw, cx: int, cy: int, size: int = 8):
    draw.line([(cx - size, cy - size), (cx + size, cy + size)], fill=(255, 235, 59), width=4)
    draw.line([(cx + size, cy - size), (cx - size, cy + size)], fill=(255, 235, 59), width=4)


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font.getlength(test) <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def load_scene_bg(name: str) -> Image.Image:
    for ext in (".jpg", ".png"):
        p = os.path.join(SCENES_DIR, name + ext)
        if os.path.exists(p):
            return Image.open(p).convert("RGB").resize((MAIN_W, MAIN_H), Image.Resampling.LANCZOS)
    return Image.open(os.path.join(SCENES_DIR, "01_buffet_entrance.jpg")).convert("RGB").resize((MAIN_W, MAIN_H), Image.Resampling.LANCZOS)


def render_video(durations: list[float], audio_path: str):
    scene_keys = [
        "01_buffet_entrance",
        "02_wholesale_meat",
        "03_buffet_line",
        "04_decoy_menu",
        "05_soda_upsell",
        "06_big_eater_vs_group",
        "07_food_waste_clock",
    ]
    bgs = {k: load_scene_bg(k) for k in scene_keys}
    bgs["01_buffet_entrance_blur"] = bgs["01_buffet_entrance"].filter(ImageFilter.GaussianBlur(radius=6))
    bgs["grid"] = make_grid_bg()
    bgs["paper"] = make_paper_bg()

    poses = {}
    for fn in os.listdir(POSES_DIR):
        if fn.endswith(".png"):
            im = Image.open(os.path.join(POSES_DIR, fn)).convert("RGBA")
            th = 270
            tw = int(im.width * (th / im.height))
            poses[fn] = im.resize((tw, th), Image.Resampling.LANCZOS)

    font_top = ImageFont.truetype(FONT_BOLD, 44)
    font_head = ImageFont.truetype(FONT_BOLD, 32)
    font_sub = ImageFont.truetype(FONT_BOLD, 23)
    font_body = ImageFont.truetype(FONT_BOLD, 19)
    font_small = ImageFont.truetype(FONT_BOLD, 16)

    outer_base = bgs["01_buffet_entrance"].resize((W, H), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=22))
    outer_base = Image.alpha_composite(outer_base.convert("RGBA"), Image.new("RGBA", (W, H), (14, 18, 28, 95))).convert("RGB")
    odraw = ImageDraw.Draw(outer_base)
    draw_outlined_text(odraw, (W // 2, 78), "Giải thích về", font_top, fill=(255, 235, 59), stroke_width=6)
    draw_outlined_text(odraw, (W // 2, H - 78), "Kinh tế học Buffet 199K", font_top, fill=(255, 235, 59), stroke_width=6)

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", audio_path,
        "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest", OUT_VIDEO,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    for sc, dur in zip(SCENES, durations):
        n_frames = int(round(dur * FPS))
        bg_key = sc["bg"]
        is_photo_bg = bg_key in scene_keys
        base_img = bgs[bg_key]

        for f in range(n_frames):
            t = f / FPS
            if is_photo_bg:
                scale = 1.0 + 0.07 * (t / max(dur, 0.1))
                zw, zh = int(MAIN_W * scale), int(MAIN_H * scale)
                zimg = base_img.resize((zw, zh), Image.Resampling.BILINEAR)
                x0, y0 = (zw - MAIN_W) // 2, (zh - MAIN_H) // 2
                main = zimg.crop((x0, y0, x0 + MAIN_W, y0 + MAIN_H)).convert("RGBA")
            else:
                main = base_img.copy().convert("RGBA")

            mdraw = ImageDraw.Draw(main)

            if sc.get("pose") and sc["pose"] in poses:
                p_im = poses[sc["pose"]]
                pop_s = (0.52 + 0.56 * math.sin((t / 0.20) * math.pi * 0.65)) if t < 0.20 else 1.0
                bob_y = int(math.sin(t * 10.5) * 5)
                angle = math.sin(t * 5.0) * 2.3
                pw = max(10, int(p_im.width * pop_s))
                ph = max(10, int(p_im.height * pop_s))
                p_cur = p_im.resize((pw, ph), Image.Resampling.BILINEAR).rotate(angle, resample=Image.Resampling.BILINEAR, expand=True)
                px = (MAIN_W - p_cur.width - 14) if sc.get("pose_side") == "right" else 14
                py = MAIN_H - p_cur.height + 10 + bob_y
                main.alpha_composite(p_cur, (px, py))

            # --- Special Infographic 1: Decoy Menu 3 Tiers ---
            if sc.get("menu_decoy"):
                draw_outlined_text(mdraw, (485, 45), "BẪY MENU 3 MỨC GIÁ (DECOY)", font_sub, fill=(255, 235, 59), stroke_width=4)
                tiers = [
                    ("CƠ BẢN", "199K", "Chỉ thịt heo", (69, 90, 100), False),
                    ("ĐẶC BIỆT", "269K", "+ Bò Mỹ & Lẩu", (198, 40, 40), True),
                    ("CAO CẤP", "329K", "+ Hải sản VIP", (69, 90, 100), False),
                ]
                for idx, (name, price, desc, col, highlight) in enumerate(tiers):
                    cx = 340 + idx * 145
                    top_y = 88 if highlight else 108
                    bot_y = 355 if highlight else 340
                    out_col = (255, 235, 59) if highlight else (200, 200, 200)
                    bw = 4 if highlight else 2
                    mdraw.rounded_rectangle([cx - 64, top_y, cx + 64, bot_y], radius=14, fill=col + (242,), outline=out_col, width=bw)
                    if highlight:
                        mdraw.rounded_rectangle([cx - 48, top_y - 16, cx + 48, top_y + 12], radius=8, fill=(255, 235, 59, 255))
                        draw_outlined_text(mdraw, (cx, top_y - 2), "BEST CHOICE", font_small, fill=(183, 28, 28), stroke_width=0)
                    draw_outlined_text(mdraw, (cx, top_y + 48), name, font_small, fill=(255, 255, 255), stroke_width=2)
                    draw_outlined_text(mdraw, (cx, top_y + 105), price, font_head, fill=(255, 235, 59) if highlight else (255, 255, 255), stroke_width=3)
                    draw_outlined_text(mdraw, (cx, top_y + 165), desc, font_small, fill=(235, 235, 235), stroke_width=2)

            # --- Special Infographic 2: Diminishing Marginal Utility Curve ---
            elif sc.get("curve_chart"):
                draw_outlined_text(mdraw, (485, 42), "LỢI ÍCH CẬN BIÊN GIẢM DẦN", font_sub, fill=(0, 229, 255), stroke_width=4)
                # Axes
                ax0, ay0, ax1, ay1 = 300, 95, 680, 330
                zero_y = 285
                mdraw.line([(ax0, ay0), (ax0, ay1)], fill=(200, 200, 200), width=3)
                mdraw.line([(ax0, zero_y), (ax1, zero_y)], fill=(200, 200, 200), width=3)
                draw_outlined_text(mdraw, (ax0 - 16, ay0 + 10), "+", font_sub, fill=(76, 175, 80), stroke_width=2)
                draw_outlined_text(mdraw, (ax0 - 16, ay1 - 5), "-", font_sub, fill=(239, 83, 80), stroke_width=2)

                pts = [
                    (320, 115, "Miếng 1 (10đ)"),
                    (410, 150, "Miếng 5 (8đ)"),
                    (520, 235, "Miếng 15 (3đ)"),
                    (635, 315, "Miếng 25 (-2đ)"),
                ]
                prog = min(1.0, max(0.0, (t - 0.3) / 1.8))
                n_draw = max(1, int(round(prog * len(pts))))
                for i in range(n_draw - 1):
                    mdraw.line([pts[i][:2], pts[i + 1][:2]], fill=(255, 235, 59), width=6)
                for i in range(n_draw):
                    px, py, lbl = pts[i]
                    col = (239, 83, 80) if i == 3 else (76, 175, 80)
                    mdraw.ellipse([px - 9, py - 9, px + 9, py + 9], fill=col, outline=(255, 255, 255), width=2)
                    draw_outlined_text(mdraw, (px, py - 24 if i < 3 else py + 24), lbl, font_small, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("badges"):
                for idx, badge in enumerate(sc["badges"]):
                    if t >= 0.6 + idx * 1.4:
                        by = 115 + idx * 74
                        bx0, bx1 = 290, 695
                        mdraw.rounded_rectangle([bx0, by - 26, bx1, by + 26], radius=12, fill=(198, 40, 40, 235), outline=(255, 255, 255), width=2)
                        draw_red_x(mdraw, bx0 + 26, by, size=8)
                        draw_outlined_text(mdraw, ((bx0 + bx1) // 2 + 12, by), badge, font_sub, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("math_box"):
                mb = sc["math_box"]
                draw_outlined_text(mdraw, (485, 55), mb["title"], font_sub, fill=(255, 235, 59), stroke_width=4)
                for idx, row in enumerate(mb["rows"]):
                    if t >= 0.4 + idx * 1.6:
                        by = 135 + idx * 78
                        col = (46, 125, 50, 240) if idx == 2 else (42, 49, 66, 235)
                        mdraw.rounded_rectangle([272, by - 28, 698, by + 28], radius=12, fill=col, outline=(255, 255, 255), width=2)
                        draw_outlined_text(mdraw, (485, by), row, font_body, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("chart"):
                ch = sc["chart"]
                unit = ch.get("unit", "%")
                draw_outlined_text(mdraw, (485, 44), ch["title"], font_sub, fill=(0, 229, 255), stroke_width=4)
                base_y = 338
                max_h = 205
                max_val = max(v for _, v, _ in ch["bars"])
                prog = min(1.0, max(0.0, (t - 0.4) / 1.3))
                ease = 1 - (1 - prog) ** 3
                nb = len(ch["bars"])
                spacing = 175 if nb == 2 else 135
                start_x = 400 if nb == 2 else 345
                for idx, (lbl, val, col) in enumerate(ch["bars"]):
                    cx = start_x + idx * spacing
                    bh = max(4, int((val / max_val) * max_h * ease))
                    mdraw.rounded_rectangle([cx - 42, base_y - bh, cx + 42, base_y], radius=8, fill=col + (245,), outline=(255, 255, 255), width=2)
                    draw_outlined_text(mdraw, (cx, base_y - bh - 20), f"{int(val * ease)}{unit}", font_sub, fill=(255, 235, 59), stroke_width=3)
                    draw_outlined_text(mdraw, (cx, base_y + 24), lbl, font_small, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("flow"):
                steps = sc["flow"]
                draw_outlined_text(mdraw, (485, 46), "THỨ TỰ QUẦY LINE BUFFET", font_sub, fill=(255, 235, 59), stroke_width=4)
                for idx, st in enumerate(steps):
                    if t >= 0.3 + idx * 1.1:
                        by = 108 + idx * 72
                        col = (198, 40, 40, 240) if idx == 3 else (38, 50, 56, 235)
                        mdraw.rounded_rectangle([300, by - 22, 675, by + 22], radius=10, fill=col, outline=(255, 255, 255), width=2)
                        draw_outlined_text(mdraw, (487, by), st, font_body, fill=(255, 255, 255), stroke_width=2)
                        if idx < len(steps) - 1:
                            mdraw.polygon([(487, by + 40), (477, by + 26), (497, by + 26)], fill=(255, 235, 59))

            elif sc.get("def_box"):
                db = sc["def_box"]
                if sc.get("pose_side") == "right":
                    bx0, by0, bx1, by1 = 22, 72, 452, 332
                else:
                    bx0, by0, bx1, by1 = 268, 72, 698, 332
                mdraw.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=db["color"] + (238,), outline=(255, 255, 255), width=3)
                cx = (bx0 + bx1) // 2
                draw_outlined_text(mdraw, (cx, by0 + 40), db["title"], font_sub, fill=(255, 235, 59), stroke_width=3)
                draw_outlined_text(mdraw, (cx, by0 + 74), db["subtitle"], font_small, fill=(224, 247, 250), stroke_width=2)
                lines = wrap_text(db["body"], font_body, (bx1 - bx0) - 34)
                for li, ln in enumerate(lines):
                    draw_outlined_text(mdraw, (cx, by0 + 130 + li * 33), ln, font_body, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("headline"):
                if not sc.get("pose"):
                    cx, cy = MAIN_W // 2, 58
                elif sc.get("pose_side") == "right":
                    cx, cy = 235, 145
                else:
                    cx, cy = 480, 145
                h_lines = wrap_text(sc["headline"], font_head, 420 if sc.get("pose") else 680)
                for hi, hl in enumerate(h_lines):
                    draw_outlined_text(mdraw, (cx, cy + hi * 42), hl, font_head, fill=(255, 235, 59), stroke_width=5)
                if sc.get("subline") and t >= 0.5:
                    s_lines = wrap_text(sc["subline"], font_sub, 420)
                    base_sy = cy + len(h_lines) * 42 + 22
                    for li, ln in enumerate(s_lines):
                        draw_outlined_text(mdraw, (cx, base_sy + li * 36), ln, font_sub, fill=(255, 255, 255), stroke_width=4)

            frame = outer_base.copy()
            frame.paste(main.convert("RGB"), (0, MAIN_Y))
            proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed with code {proc.returncode}")
    print(f"DONE! Full Buffet video saved to: {OUT_VIDEO}")


def main():
    t0 = time.time()
    durations = generate_all_tts()
    audio_path = build_master_audio(durations)
    render_video(durations, audio_path)
    print(f"Elapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
