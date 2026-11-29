import math
import os
import subprocess
import time
import wave
from gtts import gTTS
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BASE_DIR = r"c:\Users\IEC\Documents\Video\du_an_tap_hoa"
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SCENES_DIR = os.path.join(ASSETS_DIR, "scenes")
POSES_DIR = os.path.join(ASSETS_DIR, "poses")
BUILD_DIR = os.path.join(BASE_DIR, "build")
os.makedirs(BUILD_DIR, exist_ok=True)

OUT_VIDEO = os.path.join(BASE_DIR, "giai_ma_de_che_tap_hoa_dai_ly_full.mp4")

W, H = 720, 720
MAIN_W, MAIN_H = 720, 405
MAIN_Y = (H - MAIN_H) // 2  # 157
FPS = 30
SR = 44100

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

# 30 phân cảnh (~6.5 - 7.5 phút) — thay đổi visual & pose liên tục mỗi 10-15 giây
SCENES = [
    # --- PHẦN 1: HOOK & BỐI CẢNH (0:00 - 1:05) ---
    {
        "id": 1,
        "text": "Đây là cô Mai, chủ tiệm tạp hóa đầu ngõ. Nhìn ngoài thì bề bộn, treo đầy dây dầu gội, xếp kín thùng mì tôm, chẳng có máy lạnh, chẳng có biển hiệu sang chảnh.",
        "bg": "01_tap_hoa_shop",
        "pose": None,
        "headline": "CÔ MAI BÁN TẠP HÓA",
        "sfx": "pop",
    },
    {
        "id": 2,
        "text": "Mười năm trước, khi các chuỗi siêu thị mini máy lạnh mọc lên như nấm sau mưa ở mọi ngã tư, ai cũng dự đoán: tiệm tạp hóa truyền thống sắp tuyệt chủng đến nơi rồi!",
        "bg": "02_minimart_vs_taphoa",
        "pose": "pose_03_shock.png",
        "pose_side": "left",
        "badges": ["SIÊU THỊ MINI", "MÁY LẠNH 24/7", "TẠP HÓA SẮP CHẾT?"],
        "sfx": "whoosh",
    },
    {
        "id": 3,
        "text": "Nhưng sự thật thì sao? Các chuỗi siêu thị mini mở ồ ạt rồi liên tục báo lỗ hàng trăm tỷ, phải đóng bớt cửa hàng. Còn cô Mai đầu ngõ? Vẫn ung dung đếm tiền, thậm chí mua thêm đất xây nhà cho con!",
        "bg": "02_minimart_vs_taphoa",
        "pose": "pose_09_cash.png",
        "pose_side": "right",
        "headline": "SIÊU THỊ LỖ TRĂM TỶ",
        "subline": "TẠP HÓA VẪN SỐNG KHỎE!",
        "sfx": "chaching",
    },
    {
        "id": 4,
        "text": "Theo nhiều báo cáo thị trường bán lẻ tại Việt Nam, kênh tạp hóa truyền thống vẫn nắm giữ hơn bảy mươi phần trăm thị phần hàng tiêu dùng nhanh, với quy mô lên tới hàng chục tỷ đô la mỗi năm.",
        "bg": "grid",
        "pose": "pose_08_magnifier.png",
        "pose_side": "left",
        "chart": {
            "title": "THỊ PHẦN BÁN LẺ FMCG VIỆT NAM",
            "bars": [
                ("Siêu thị / Mini", 28, (100, 181, 246)),
                ("Tạp hóa / GT", 72, (76, 175, 80)),
            ],
        },
        "sfx": "ding",
    },
    {
        "id": 5,
        "text": "Tại sao một mô hình trông có vẻ lỗi thời như vậy lại đánh bại được cả những tập đoàn bán lẻ tỷ đô? Hôm nay, hãy cùng mình giải mã cỗ máy kiếm tiền mang tên: Tiệm Tạp Hóa và Đại Lý!",
        "bg": "01_tap_hoa_shop_blur",
        "pose": "pose_05_mic.png",
        "pose_side": "left",
        "headline": "GIẢI MÃ ĐẾ CHẾ",
        "subline": "TIỆM TẠP HÓA & ĐẠI LÝ",
        "sfx": "whoosh",
    },

    # --- PHẦN 2: BÍ MẬT 1 — CẤU TRÚC CHI PHÍ BẤT KHẢ CHIẾN BẠI (1:05 - 2:05) ---
    {
        "id": 6,
        "text": "Vũ khí đầu tiên khiến các tập đoàn lớn nhìn cô Mai mà phát khóc, đó là cấu trúc chi phí cố định gần như bằng không.",
        "bg": "05_rent_comparison",
        "pose": None,
        "headline": "BÍ MẬT 1: CHI PHÍ BẰNG 0",
        "sfx": "pop",
    },
    {
        "id": 7,
        "text": "Một siêu thị mini muốn mở ở góc phố đẹp phải gánh tiền thuê mặt bằng năm mươi đến tám mươi triệu mỗi tháng, tiền điện máy lạnh sáng trưng hai mươi tư trên bảy, cộng lương cho sáu đến tám nhân viên chia ca.",
        "bg": "grid",
        "pose": "pose_12_cry.png",
        "pose_side": "left",
        "math_box": {
            "title": "CHI PHÍ 1 SIÊU THỊ MINI / THÁNG",
            "rows": [
                "Mặt bằng góc phố: ~60 TRIỆU",
                "Nhân viên (3 ca): ~50 TRIỆU",
                "Điện + Hao hụt + Quản lý: ~30 TRIỆU",
            ],
        },
        "sfx": "thud",
    },
    {
        "id": 8,
        "text": "Chưa bán được gói mì nào, mở mắt ra đầu tháng là họ đã âm hơn một trăm triệu tiền chi phí cố định! Ngược lại, cô Mai bán ngay tại tầng một nhà mình: tiền mặt bằng bằng không!",
        "bg": "05_rent_comparison",
        "pose": "pose_02_coffee.png",
        "pose_side": "right",
        "headline": "MẶT BẰNG NHÀ = 0 ĐỒNG",
        "subline": "KHÔNG ÁP LỰC HÒA VỐN!",
        "sfx": "chaching",
    },
    {
        "id": 9,
        "text": "Nhân viên bán hàng là cô, bảo vệ kiêm bốc vác là chú, lúc đông khách thì gọi thêm đứa con ra phụ. Trong kinh tế học, đây là lợi thế chi phí cố định siêu thấp, giúp cô Mai bán rẻ hơn siêu thị mà vẫn có lãi!",
        "bg": "paper",
        "pose": "pose_07_thumbsup.png",
        "pose_side": "left",
        "def_box": {
            "color": (21, 101, 192),
            "title": "CHI PHÍ CỐ ĐỊNH SIÊU THẤP",
            "subtitle": "(ULTRA-LOW FIXED COST)",
            "body": "Nhà chính chủ + Nhân sự gia đình + Không máy lạnh = Sức chịu đựng khủng hoảng vô đối!",
        },
        "sfx": "ding",
    },

    # --- PHẦN 3: BÍ MẬT 2 — LÃI MỎNG NHƯNG GIÀU TO NHỜ VÒNG QUAY & TIỀN HÃNG (2:05 - 3:45) ---
    {
        "id": 10,
        "text": "Nhiều bạn sẽ thắc mắc: bán gói mì tôm lãi năm trăm đồng, chai nước ngọt lãi một nghìn, bán đến bao giờ mới giàu? Nếu bạn chỉ nhìn vào biên lợi nhuận từng món, bạn đã bị đánh lừa rồi!",
        "bg": "paper",
        "pose": "pose_10_think.png",
        "pose_side": "left",
        "headline": "LÃI 500Đ / GÓI MÌ",
        "subline": "VẬY GIÀU BẰNG CÁCH NÀO?",
        "sfx": "pop",
    },
    {
        "id": 11,
        "text": "Tạp hóa không chơi cuộc chơi lãi dày. Họ chơi cuộc chơi Vòng quay hàng tồn kho — Inventory Turnover! Hãy làm một phép tính cực kỳ giật mình ngay bây giờ.",
        "bg": "grid",
        "pose": "pose_01_explain.png",
        "pose_side": "left",
        "def_box": {
            "color": (46, 125, 50),
            "title": "VÒNG QUAY HÀNG TỒN KHO",
            "subtitle": "(INVENTORY TURNOVER)",
            "body": "Tốc độ chuyển đổi hàng hóa thành tiền mặt. Quay càng nhanh, lợi nhuận kép trên vốn càng khủng!",
        },
        "sfx": "ding",
    },
    {
        "id": 12,
        "text": "Giả sử cô Mai bỏ ra mười triệu nhập nước ngọt và mì tôm, biên lợi nhuận chỉ vỏn vẹn tám phần trăm. Nhưng hàng thiết yếu bán cực nhanh, cứ mười ngày lại bán sạch hết một vòng!",
        "bg": "grid",
        "pose": "pose_04_laptop.png",
        "pose_side": "left",
        "math_box": {
            "title": "PHÉP MÀU VÒNG QUAY VỐN",
            "rows": [
                "Lãi mỗi vòng: 8% (trông rất nhỏ)",
                "Tốc độ quay: 3 vòng / tháng (36 vòng / năm)",
                "TỶ SUẤT LÃI / NĂM = 8% x 36 = 288%!",
            ],
        },
        "sfx": "chaching",
    },
    {
        "id": 13,
        "text": "Một năm quay ba mươi sáu vòng, tỷ suất sinh lời trên vốn lên tới hơn hai trăm tám mươi phần trăm! Một shop quần áo lãi năm mươi phần trăm nhưng nửa năm mới bán hết một lô hàng, tính ra thua xa tốc độ xoay tiền của cô Mai.",
        "bg": "grid",
        "pose": "pose_03_shock.png",
        "pose_side": "left",
        "chart": {
            "title": "LỢI NHUẬN TRÊN VỐN / NĂM (%)",
            "bars": [
                ("Gửi tiết kiệm", 6, (144, 164, 174)),
                ("Shop thời trang", 90, (255, 183, 77)),
                ("Tạp hóa quay nhanh", 288, (76, 175, 80)),
            ],
        },
        "sfx": "ding",
    },
    {
        "id": 14,
        "text": "Nhưng khoan, đó mới chỉ là phần nổi! Nguồn tiền bí mật thứ hai của tiệm tạp hóa lớn và đại lý nằm ở chính... các ông lớn sản xuất hàng tiêu dùng nhanh!",
        "bg": "04_display_shelves",
        "pose": "pose_09_cash.png",
        "pose_side": "left",
        "headline": "NGUỒN TIỀN NGẦM TỪ HÃNG",
        "subline": "KHÁCH MUA LẺ KHÔNG HỀ BIẾT!",
        "sfx": "whoosh",
    },
    {
        "id": 15,
        "text": "Bạn có để ý trên kệ tạp hóa luôn có những góc trưng bày cực đẹp toàn bia, sữa, nước ngọt xếp ngay tầm mắt không? Các hãng lớn sẵn sàng trả Tiền thuê kệ trưng bày — Display Fee — từ vài trăm nghìn đến vài triệu mỗi tháng chỉ để hàng của họ đứng ở vị trí đẹp nhất!",
        "bg": "04_display_shelves",
        "pose": "pose_08_magnifier.png",
        "pose_side": "right",
        "def_box": {
            "color": (198, 40, 40),
            "title": "TIỀN TRƯNG BÀY (DISPLAY FEE)",
            "subtitle": "CHO THUÊ VỊ TRÍ VÀNG TRÊN KỆ",
            "body": "Chưa cần bán cho khách, đặt hàng của hãng ở ngang tầm mắt là chủ tiệm đã có tiền tươi!",
        },
        "sfx": "chaching",
    },
    {
        "id": 16,
        "text": "Cộng thêm Chiết khấu đạt sản lượng — Rebate cuối quý, chương trình mua mười thùng tặng một thùng, thưởng doanh số... Nhiều tiệm bán gần như hòa vốn để kéo khách, nhưng ăn trọn phần tiền thưởng chiết khấu từ hãng đã đủ lãi đậm!",
        "bg": "04_display_shelves",
        "pose": "pose_02_coffee.png",
        "pose_side": "left",
        "headline": "BÁN GIÁ GỐC KÉO KHÁCH",
        "subline": "ĂN TRỌN TIỀN CHIẾT KHẤU (REBATE)!",
        "sfx": "chaching",
    },

    # --- PHẦN 4: BÍ MẬT 3 — ĐẠI LÝ CẤP 1 & CUỘC CHƠI DÒNG TIỀN (3:45 - 4:50) ---
    {
        "id": 17,
        "text": "Nâng cấp từ tiệm tạp hóa lên một bậc cao hơn, chúng ta có mô hình Đại lý phân phối cấp một — những ông trùm thầm lặng đứng sau hàng trăm tiệm tạp hóa nhỏ trong cả một quận, huyện.",
        "bg": "03_wholesale_warehouse",
        "pose": None,
        "headline": "ĐẠI LÝ CẤP 1: ÔNG TRÙM HẬU TRƯỜNG",
        "sfx": "whoosh",
    },
    {
        "id": 18,
        "text": "Chuỗi cung ứng vận hành theo hình phễu: Nhà máy sản xuất giao xe tải lớn về Đại lý cấp một, Đại lý chia nhỏ giao cho tiệm tạp hóa, rồi mới tới tay người tiêu dùng.",
        "bg": "grid",
        "pose": "pose_01_explain.png",
        "pose_side": "left",
        "flow": ["NHÀ MÁY", "ĐẠI LÝ CẤP 1", "TẠP HÓA", "KHÁCH HÀNG"],
        "sfx": "pop",
    },
    {
        "id": 19,
        "text": "Đại lý cấp một ăn lãi cực mỏng, đôi khi chỉ một đến ba phần trăm trên mỗi thùng bia hay thùng sữa. Nhưng họ thắng bằng Hiệu ứng quy mô — Economies of Scale: mỗi ngày xuất hàng nghìn thùng, doanh thu hàng trăm triệu mỗi ngày!",
        "bg": "03_wholesale_warehouse",
        "pose": "pose_09_cash.png",
        "pose_side": "right",
        "def_box": {
            "color": (94, 53, 177),
            "title": "HIỆU ỨNG QUY MÔ",
            "subtitle": "(ECONOMIES OF SCALE)",
            "body": "Lãi mỏng 2% x Doanh số 200 triệu/ngày = 4 triệu/ngày → 120 triệu/tháng đều đặn!",
        },
        "sfx": "chaching",
    },
    {
        "id": 20,
        "text": "Đỉnh cao hơn nữa là đòn bẩy Tín dụng thương mại — Trade Credit. Đại lý uy tín được nhà cung cấp cho nợ tiền hàng mười lăm đến ba mươi ngày, nhưng khi giao cho tạp hóa họ thu tiền mặt ngay trong tuần.",
        "bg": "paper",
        "pose": "pose_04_laptop.png",
        "pose_side": "left",
        "headline": "TÍN DỤNG THƯƠNG MẠI",
        "subline": "DÙNG VỐN NHÀ CUNG CẤP ĐỂ ĐẺ RA TIỀN!",
        "sfx": "ding",
    },
    {
        "id": 21,
        "text": "Nghĩa là đại lý đang cầm tiền mặt của thị trường đi xoay vòng trước, rồi mới trả lại cho nhà máy sau. Trong tài chính doanh nghiệp, đây chính là bí kíp Vốn lưu động âm mà ngay cả Amazon hay Thế Giới Di Động cũng áp dụng!",
        "bg": "grid",
        "pose": "pose_07_thumbsup.png",
        "pose_side": "left",
        "def_box": {
            "color": (0, 131, 143),
            "title": "VỐN LƯU ĐỘNG ÂM",
            "subtitle": "(NEGATIVE WORKING CAPITAL)",
            "body": "Thu tiền khách trước — Trả tiền hãng sau. Dòng tiền luôn dương giúp đại lý phình to cực nhanh!",
        },
        "sfx": "ding",
    },

    # --- PHẦN 5: BÍ MẬT 4 — TIỆN LỢI CỰC ĐOAN & SỔ GHI NỢ (4:50 - 5:45) ---
    {
        "id": 22,
        "text": "Quay lại tiệm cô Mai, có một thứ mà công nghệ hiện đại đến mấy cũng khó thay thế: đó là sự tiện lợi cực đoan — Hyper-convenience.",
        "bg": "01_tap_hoa_shop",
        "pose": "pose_06_shrug.png",
        "pose_side": "left",
        "headline": "TIỆN LỢI CỰC ĐOAN",
        "subline": "KHÔNG GỬI XE • MUA 1 QUẢ TRỨNG CŨNG BÁN!",
        "sfx": "pop",
    },
    {
        "id": 23,
        "text": "Vào siêu thị bạn phải tắt máy gửi xe, đi bộ tìm kệ, xếp hàng tính tiền. Ra tiệm cô Mai? Chỉ cần đá chân chống xe máy ngoài cửa, hô to: Cô ơi cho chai nước mắm với hai quả trứng! Ba mươi giây sau xong việc, thậm chí mua lẻ một gói dầu gội hai nghìn cô cũng bán!",
        "bg": "01_tap_hoa_shop_blur",
        "pose": "pose_01_explain.png",
        "pose_side": "right",
        "headline": "30 GIÂY CHỐT ĐƠN",
        "subline": "XÉ LẺ SẢN PHẨM PHỤC VỤ MỌI TÚI TIỀN",
        "sfx": "whoosh",
    },
    {
        "id": 24,
        "text": "Và vũ khí tối thượng khóa chặt khách hàng cả khu phố: cuốn Sổ ghi nợ huyền thoại! Quên mang ví? Cuối tháng chưa có lương? Cứ mang gạo, mang trứng về nấu cơm trước, cô ghi sổ hôm sau trả!",
        "bg": "06_credit_notebook",
        "pose": None,
        "headline": "SỔ GHI NỢ = TÍN DỤNG VI MÔ 0% LÃI",
        "sfx": "ding",
    },
    {
        "id": 25,
        "text": "Trong kinh tế hành vi, đó là mô hình Mua trước trả sau — Buy Now Pay Later phiên bản chạy bằng niềm tin! Nhờ sự thân tình này, khách hàng sẵn sàng gắn bó với tiệm tạp hóa cả chục năm trời không đổi.",
        "bg": "06_credit_notebook",
        "pose": "pose_02_coffee.png",
        "pose_side": "left",
        "def_box": {
            "color": (230, 81, 0),
            "title": "NIỀM TIN XÃ HỘI (BNPL)",
            "subtitle": "MUA TRƯỚC TRẢ SAU PHIÊN BẢN TẠP HÓA",
            "body": "Không cần thẻ tín dụng hay duyệt hồ sơ — lòng tin hàng xóm tạo ra tỷ lệ giữ chân khách gần như tuyệt đối!",
        },
        "sfx": "pop",
    },

    # --- PHẦN 6: PHẢN BIỆN & TƯƠNG LAI TẠP HÓA 4.0 (5:45 - 7:05) ---
    {
        "id": 26,
        "text": "Nghe hấp dẫn quá, vậy có nên dồn hết tiền tiết kiệm mở tiệm tạp hóa hay làm đại lý ngay ngày mai không? Khoan đã! Hãy nhìn thẳng vào ba tử huyệt chết người của ngành này!",
        "bg": "grid",
        "pose": "pose_11_stop.png",
        "pose_side": "left",
        "headline": "KHOAN ĐÃ!",
        "subline": "3 TỬ HUYỆT KHIẾN NHIỀU TIỆM PHÁ SẢN",
        "sfx": "thud",
        "mood": "serious",
    },
    {
        "id": 27,
        "text": "Thứ nhất: quản lý bằng trí nhớ dẫn đến thất thoát và hết hạn sử dụng. Một tiệm tạp hóa có từ hai nghìn đến năm nghìn mã hàng khác nhau. Không có phần mềm kiểm kho, chỉ cần hàng cận date bị bỏ quên trong góc hay bán nhầm giá là bay sạch tiền lãi cả tháng!",
        "bg": "grid",
        "pose": "pose_12_cry.png",
        "pose_side": "left",
        "badges": ["2.000 - 5.000 MÃ HÀNG", "HÀNG HẾT HẠN", "THẤT THOÁT GIÁ"],
        "sfx": "thud",
        "mood": "serious",
    },
    {
        "id": 28,
        "text": "Thứ hai là cuộc chiến phá giá khốc liệt và nợ xấu. Bán chịu cho hàng xóm thì dễ, nhưng gặp khách bùng nợ hay nhập hàng tồn đọng quá nhiều là đứt dòng tiền ngay. Chưa kể áp lực cạnh tranh từ các sàn thương mại điện tử giao hàng tận cửa.",
        "bg": "paper",
        "pose": "pose_03_shock.png",
        "pose_side": "left",
        "headline": "NỢ XẤU + CẠNH TRANH GIÁ",
        "subline": "LÃI MỎNG NÊN RẤT DỄ ĐỨT DÒNG TIỀN!",
        "sfx": "whoosh",
        "mood": "serious",
    },
    {
        "id": 29,
        "text": "Đó là lý do làn sóng Tạp hóa bốn chấm không đang bùng nổ! Giờ đây, các chủ tiệm hiện đại dùng máy quét mã vạch tính tiền trong một giây, quản lý tồn kho và cảnh báo hàng cận date trên điện thoại, đặt hàng trực tiếp qua app B2B và thanh toán mã QR cực gọn.",
        "bg": "07_smart_taphoa_40",
        "pose": "pose_07_thumbsup.png",
        "pose_side": "right",
        "headline": "TẠP HÓA 4.0: VŨ KHÍ MỚI",
        "subline": "QUÉT MÃ VẠCH • QUẢN LÝ KHO • THANH TOÁN QR",
        "sfx": "ding",
    },
    {
        "id": 30,
        "text": "Chưa hết, các chủ tiệm thông minh ngày nay còn áp dụng quy tắc tám mươi hai mươi của kinh tế học: tập trung tám mươi phần trăm vốn vào hai mươi phần trăm mặt hàng thiết yếu quay vòng nhanh nhất như sữa, mì tôm, nước mắm, bia và nước ngọt.",
        "bg": "grid",
        "pose": "pose_08_magnifier.png",
        "pose_side": "left",
        "chart": {
            "title": "QUY TẮC PARETO 80/20 TẠP HÓA",
            "bars": [
                ("20% Hàng thiết yếu", 80, (76, 175, 80)),
                ("80% Hàng bán chậm", 20, (144, 164, 174)),
            ],
        },
        "sfx": "ding",
    },
    {
        "id": 31,
        "text": "Họ cũng áp dụng nguyên tắc nhập trước xuất trước, gọi là FIFO, để đẩy hàng cũ ra ngoài kệ trước, tuyệt đối không để hàng mới đè lên hàng cũ gây hết hạn sử dụng. Chỉ riêng kỷ luật nhỏ này đã cứu được hàng chục triệu tiền lỗ mỗi năm.",
        "bg": "04_display_shelves",
        "pose": "pose_01_explain.png",
        "pose_side": "left",
        "def_box": {
            "color": (21, 101, 192),
            "title": "NGUYÊN TẮC FIFO",
            "subtitle": "(FIRST IN - FIRST OUT)",
            "body": "Hàng nhập trước bày ra ngoài bán trước — Xóa sổ tình trạng hàng cận date nằm chết trong góc kho!",
        },
        "sfx": "pop",
    },
    {
        "id": 32,
        "text": "Đặc biệt, nhiều tiệm tạp hóa và đại lý giờ đây còn lập luôn nhóm Zalo cho cả khu chung cư hoặc khu phố. Khách chỉ cần nhắn tin một câu: cho hai lốc sữa với thùng nước suối, năm phút sau có người mang tận cửa, freeship luôn!",
        "bg": "07_smart_taphoa_40",
        "pose": "pose_04_laptop.png",
        "pose_side": "left",
        "headline": "NHÓM ZALO KHU PHỐ",
        "subline": "GIAO HÀNG 5 PHÚT — ĐÁNH BẠI SÀN TMĐT!",
        "sfx": "whoosh",
    },
    {
        "id": 33,
        "text": "Còn với những ai muốn đi lên từ tiệm tạp hóa nhỏ để thành đại lý cấp một, bài học sống còn là: đừng bao giờ chỉ cạnh tranh bằng cách phá giá rẻ hơn đối thủ vài trăm đồng. Hãy cạnh tranh bằng tốc độ giao hàng, sự ổn định nguồn hàng và dịch vụ chăm sóc chủ tiệm lẻ.",
        "bg": "03_wholesale_warehouse",
        "pose": "pose_09_cash.png",
        "pose_side": "right",
        "def_box": {
            "color": (94, 53, 177),
            "title": "BÍ KÍP LÊN ĐẠI LÝ LỚN",
            "subtitle": "KHÔNG PHÁ GIÁ — THẮNG BẰNG DỊCH VỤ",
            "body": "Giao hàng thần tốc • Không bao giờ đứt hàng • Hỗ trợ đổi trả cận date → Giữ chân hàng trăm điểm bán!",
        },
        "sfx": "chaching",
    },
    {
        "id": 34,
        "text": "Tóm lại, tiệm tạp hóa và đại lý không hề nhỏ bé như vẻ bề ngoài. Khi kết hợp lợi thế chi phí thấp, vòng quay vốn thần tốc và niềm tin cộng đồng với công nghệ quản lý hiện đại, đó thực sự là một cỗ máy kinh doanh cực kỳ bền bỉ. Bạn muốn mình giải mã mô hình kinh doanh nào tiếp theo? Comment ngay bên dưới nhé!",
        "bg": "01_tap_hoa_shop",
        "pose": "pose_05_mic.png",
        "pose_side": "left",
        "headline": "BẠN MUỐN GIẢI MÃ MÔ HÌNH NÀO?",
        "subline": "COMMENT NGAY BÊN DƯỚI NHÉ!",
        "sfx": "chaching",
    },
]


def get_duration(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "quiet", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path
    ]).decode().strip()
    return float(out)


def generate_all_tts() -> list[float]:
    """Generate crisp, fast-paced, punchy Vietnamese narration for all 34 scenes:
    gTTS + aggressive mid-sentence silence trimming + 1.24x speed + studio EQ & compression."""
    durations = []
    # Studio voice filter chain:
    # 1. Speed up to 1.24x for energetic YouTube explainer pacing
    # 2. Trim ALL internal pauses > 0.14s so narration flows continuously with high retention
    # 3. Warm low-end + crisp presence EQ + broadcast compressor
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
    """Upbeat chill lo-fi groove that smoothly shifts to a deeper mood during the serious section."""
    n = int(SR * total_sec)
    upbeat_chords = [
        [261.63, 329.63, 392.00, 493.88],  # Cmaj7
        [220.00, 261.63, 329.63, 392.00],  # Am7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [196.00, 246.94, 293.66, 349.23],  # G7
    ]
    serious_chords = [
        [220.00, 261.63, 329.63],  # Am
        [174.61, 220.00, 261.63],  # F
        [146.83, 174.61, 220.00],  # Dm
        [164.81, 196.00, 246.94],  # Em
    ]
    chord_dur = 2.0
    sig = np.zeros(n, dtype=np.float32)
    step = int(SR * chord_dur)
    for start in range(0, n, step):
        end = min(n, start + step)
        cur_sec = start / SR
        is_ser = serious_start <= cur_sec <= serious_end
        bank = serious_chords if is_ser else upbeat_chords
        idx = (start // step) % len(bank)
        seg_t = np.arange(end - start, dtype=np.float32) / SR
        env = np.minimum(1.0, seg_t / 0.10) * np.exp(-seg_t * 0.65)
        c_sig = np.zeros(end - start, dtype=np.float32)
        for f in bank[idx]:
            c_sig += np.sin(2 * np.pi * f * seg_t) * 0.20
        bass_f = bank[idx][0] / 2.0
        c_sig += np.sin(2 * np.pi * bass_f * seg_t) * 0.34 * np.exp(-seg_t * 1.1)
        sig[start:end] = c_sig * env

    # Crisp subtle percussion groove (kick + hi-hat)
    beat = int(SR * 0.5)
    rng = np.random.default_rng(99)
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

    # Find time window of "serious" mood scenes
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
    # Fallback to 01_tap_hoa_shop if missing
    return Image.open(os.path.join(SCENES_DIR, "01_tap_hoa_shop.jpg")).convert("RGB").resize((MAIN_W, MAIN_H), Image.Resampling.LANCZOS)


def render_video(durations: list[float], audio_path: str):
    scene_keys = [
        "01_tap_hoa_shop",
        "02_minimart_vs_taphoa",
        "03_wholesale_warehouse",
        "04_display_shelves",
        "05_rent_comparison",
        "06_credit_notebook",
        "07_smart_taphoa_40",
    ]
    bgs = {k: load_scene_bg(k) for k in scene_keys}
    bgs["01_tap_hoa_shop_blur"] = bgs["01_tap_hoa_shop"].filter(ImageFilter.GaussianBlur(radius=6))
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
    font_small = ImageFont.truetype(FONT_BOLD, 17)

    # Outer 720x720 blurred frame with top & bottom fixed titles
    outer_base = bgs["01_tap_hoa_shop"].resize((W, H), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=22))
    outer_base = Image.alpha_composite(outer_base.convert("RGBA"), Image.new("RGBA", (W, H), (14, 18, 28, 95))).convert("RGB")
    odraw = ImageDraw.Draw(outer_base)
    draw_outlined_text(odraw, (W // 2, 78), "Giải thích về", font_top, fill=(255, 235, 59), stroke_width=6)
    draw_outlined_text(odraw, (W // 2, H - 78), "Đế chế Tạp hóa & Đại lý", font_top, fill=(255, 235, 59), stroke_width=6)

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
                # Smooth Ken Burns zoom-in 1.0 -> 1.07
                scale = 1.0 + 0.07 * (t / max(dur, 0.1))
                zw, zh = int(MAIN_W * scale), int(MAIN_H * scale)
                zimg = base_img.resize((zw, zh), Image.Resampling.BILINEAR)
                x0, y0 = (zw - MAIN_W) // 2, (zh - MAIN_H) // 2
                main = zimg.crop((x0, y0, x0 + MAIN_W, y0 + MAIN_H)).convert("RGBA")
            else:
                main = base_img.copy().convert("RGBA")

            mdraw = ImageDraw.Draw(main)

            # Mascot animation (pop-in + lively talking bounce & tilt)
            if sc.get("pose") and sc["pose"] in poses:
                p_im = poses[sc["pose"]]
                if t < 0.20:
                    pop_s = 0.52 + 0.56 * math.sin((t / 0.20) * math.pi * 0.65)
                else:
                    pop_s = 1.0
                bob_y = int(math.sin(t * 10.5) * 5)
                angle = math.sin(t * 5.0) * 2.3
                pw = max(10, int(p_im.width * pop_s))
                ph = max(10, int(p_im.height * pop_s))
                p_cur = p_im.resize((pw, ph), Image.Resampling.BILINEAR).rotate(angle, resample=Image.Resampling.BILINEAR, expand=True)
                px = (MAIN_W - p_cur.width - 14) if sc.get("pose_side") == "right" else 14
                py = MAIN_H - p_cur.height + 10 + bob_y
                main.alpha_composite(p_cur, (px, py))

            # Graphic overlays
            if sc.get("badges"):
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
                    if t >= 0.4 + idx * 1.8:
                        by = 135 + idx * 78
                        col = (46, 125, 50, 240) if idx == 2 else (42, 49, 66, 235)
                        mdraw.rounded_rectangle([272, by - 28, 698, by + 28], radius=12, fill=col, outline=(255, 255, 255), width=2)
                        draw_outlined_text(mdraw, (485, by), row, font_body, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("chart"):
                ch = sc["chart"]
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
                    draw_outlined_text(mdraw, (cx, base_y - bh - 20), f"{int(val * ease)}%", font_sub, fill=(255, 235, 59), stroke_width=3)
                    draw_outlined_text(mdraw, (cx, base_y + 24), lbl, font_small, fill=(255, 255, 255), stroke_width=2)

            elif sc.get("flow"):
                steps = sc["flow"]
                draw_outlined_text(mdraw, (485, 48), "CHUỖI PHÂN PHỐI HÀNG HÓA", font_sub, fill=(255, 235, 59), stroke_width=4)
                for idx, st in enumerate(steps):
                    if t >= 0.3 + idx * 1.1:
                        by = 110 + idx * 72
                        col = (94, 53, 177, 240) if idx == 1 else (38, 50, 56, 235)
                        mdraw.rounded_rectangle([320, by - 22, 650, by + 22], radius=10, fill=col, outline=(255, 255, 255), width=2)
                        draw_outlined_text(mdraw, (485, by), st, font_body, fill=(255, 255, 255), stroke_width=2)
                        if idx < len(steps) - 1:
                            mdraw.polygon([(485, by + 40), (475, by + 26), (495, by + 26)], fill=(255, 235, 59))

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
    print(f"DONE! Full video saved to: {OUT_VIDEO}")


def main():
    t0 = time.time()
    durations = generate_all_tts()
    audio_path = build_master_audio(durations)
    render_video(durations, audio_path)
    print(f"Elapsed: {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
