"""Extract and validate the Vietnamese phone market workbook."""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from io import BytesIO
from urllib.parse import urlsplit

from openpyxl import load_workbook

GUIDE = "Huong_dan"
DICTIONARY = "Tu_dien_du_lieu"
REFERENCES = "Nguon_du_lieu"
LISTINGS = "Chi_tiet_san_pham"
REVIEWS = "Danh_gia_khach_hang"
QUARTERS = "Thi_phan_theo_quy"
YEARS = "Thi_phan_ca_nam"
ECOMMERCE = "Doanh_so_TMDT"
RETAIL = "Ban_le_Viet_Nam"

HEADERS = {
    REFERENCES: "ma_nguon ten_nguon to_chuc loai_du_lieu pham_vi_viet_nam ky_du_lieu link_nguon muc_do_tin_cay han_che",
    LISTINGS: (
        "sku mau_dien_thoai thuong_hieu dong_may ram_gb bo_nho_gb phan_khuc_gia gia_ban_vnd "
        "gia_goc_vnd giam_gia_phan_tram diem_danh_gia so_luot_danh_gia luot_ban_hien_thi "
        "kenh_ban cua_hang khu_vuc nguoi_ban ngay_thu_thap link_san_pham_hoac_danh_muc ghi_chu"
    ),
    REVIEWS: (
        "ma_danh_gia customer_key_an_danh kenh_ban cua_hang mau_dien_thoai thuong_hieu bien_the_da_mua "
        "gia_ban_vnd_tai_thoi_diem_thu_thap diem_sao ngay_danh_gia noi_dung_danh_gia "
        "da_mua_hang_xac_thuc nguoi_ban link_san_pham ngay_thu_thap ghi_chu"
    ),
    QUARTERS: "nam quy ky thu_hang thuong_hieu thi_phan to_chuc_nguon pham_vi link_nguon ghi_chu",
    YEARS: "nam thu_hang thuong_hieu thi_phan to_chuc_nguon link_nguon ghi_chu",
    ECOMMERCE: "ky loai_ky doi_tuong thuong_hieu_hoac_nganh doanh_so_ty_vnd tang_truong_yoy kenh to_chuc_nguon link_nguon ghi_chu",
    RETAIL: "nam doanh_nghiep chuoi doanh_thu_ty_vnd tang_truong_yoy so_cua_hang_cuoi_nam link_nguon ghi_chu",
    DICTIONARY: "sheet cot kieu_du_lieu don_vi mo_ta vai_tro_kho_du_lieu",
}

DIMENSIONS = ("thuong_hieu", "san_pham", "thoi_gian", "kenh", "chuoi", "nguon")
TABLES = {
    LISTINGS: "gia_san_pham", REVIEWS: "danh_gia", QUARTERS: "thi_phan",
    YEARS: "thi_phan", ECOMMERCE: "doanh_so_tmdt", RETAIL: "ban_le",
}
FACTS = tuple(dict.fromkeys(TABLES.values()))
HALF_PERCENTAGE_POINT = Decimal("0.005")
BUSINESS_KEYS = {
    "gia_san_pham": ("sku", "chuoi", "nguoi_ban", "ky"),
    "danh_gia": ("ma_danh_gia",),
    "thi_phan": ("ky", "thuong_hieu", "to_chuc_nguon"),
    "doanh_so_tmdt": ("ky", "doi_tuong", "thuong_hieu_hoac_nganh", "kenh", "to_chuc_nguon"),
    "ban_le": ("ky", "doanh_nghiep", "chuoi"),
}


def extract(workbook_bytes):
    book = load_workbook(BytesIO(workbook_bytes), read_only=True, data_only=True)
    try:
        expected = {GUIDE, *HEADERS}
        if set(book.sheetnames) != expected:
            raise ValueError(f"Sheets khác hợp đồng dữ liệu: {sorted(set(book.sheetnames) ^ expected)}")
        for sheet in book:
            for row_num, values in enumerate(sheet.values, start=1):
                if any(value is not None for value in values):
                    yield {
                        "sheet": sheet.title, "dong_excel": row_num,
                        "payload": json.dumps(
                            values, ensure_ascii=False,
                            default=lambda value: value.isoformat(),
                        ),
                    }
    finally:
        book.close()


def clean(value):
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value.strip()) or None
    return value


class ExcelRow(dict):
    def text(self, key, required=True):
        value = self.get(key)
        if (value is None and required) or (value is not None and not isinstance(value, str)):
            raise ValueError(f"{key}: cần văn bản")
        return value

    def numeric(self, key, *, required=False, minimum=0, maximum=None, integer=False):
        value = self.get(key)
        if value is None and not required:
            return None
        if type(value) not in (int, float):
            raise ValueError(f"{key}: cần số")
        number = Decimal(str(value))
        if (not number.is_finite() or number < minimum or
                (maximum is not None and number > maximum) or
                (integer and number != number.to_integral_value())):
            raise ValueError(f"{key}: số ngoài miền hợp lệ")
        return int(number) if integer else number

    def day(self, key, required=True):
        value = self.text(key, required)
        if value is None:
            return None
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:T00:00:00)?", value):
            raise ValueError(f"{key}: cần ngày ISO")
        return date.fromisoformat(value[:10])

    def url(self, key):
        value = self.text(key)
        parts = urlsplit(value)
        if parts.scheme not in ("http", "https") or not parts.hostname or any(c.isspace() for c in value):
            raise ValueError(f"{key}: URL HTTP(S) không hợp lệ")
        return value


class WorkbookTransform:
    def __init__(self):
        self.rows = {table: {} for table in (*DIMENSIONS, *FACTS)}
        self.references = defaultdict(list)
        self.stats = []
        self.rejects = []

    def add(self, table, key, row):
        self.rows[table].setdefault(key, row)
        return self.rows[table][key]

    def brand(self, name):
        return self.add("thuong_hieu", name.casefold(), {"thuong_hieu": name})["thuong_hieu"]

    def product(self, row):
        brand = self.brand(row.text("thuong_hieu"))
        model = row.text("mau_dien_thoai")
        return self.add("san_pham", (brand, model.casefold()), {
            "thuong_hieu": brand, "mau_dien_thoai": model,
        })

    def label(self, dim, name):
        return self.add(dim, name.casefold(), {dim: name})[dim]

    def period(self, year, quarter=None, half=False, day=None):
        ky, kind = f"Năm {year}", "Năm"
        start, end = date(year, 1, 1), date(year, 12, 31)
        if day:
            ky, kind, start, end = day.isoformat(), "Ngày", day, day
        elif quarter:
            ky, kind = f"Q{quarter}/{year}", "Quý"
            start = date(year, 3 * quarter - 2, 1)
            end = date(year, 3 * quarter, (31, 30, 30, 31)[quarter - 1])
        elif half:
            ky, kind, end = f"6 tháng đầu {year}", "6 tháng", date(year, 6, 30)
        self.add("thoi_gian", ky, {
            "ky": ky, "loai_ky": kind, "nam": year, "quy": quarter,
            "ngay_bat_dau": start, "ngay_ket_thuc": end,
        })
        return ky

    def collection_day(self, row, key="ngay_thu_thap", required=True):
        day = row.day(key, required)
        return self.period(day.year, day=day) if day is not None else None

    def reference(self, row):
        source = {key: row.text(key, key not in ("muc_do_tin_cay", "han_che")) for key in row}
        source["link_nguon"] = row.url("link_nguon")
        code = source["ma_nguon"]
        if code in self.rows["nguon"]:
            raise ValueError("Trùng mã nguồn")
        self.rows["nguon"][code] = source
        self.references[source["link_nguon"]].append(source)

    def source_code(self, sheet, row, url_key):
        candidates = self.references[row.url(url_key)]
        source_types = {
            LISTINGS: "Snapshot sản phẩm", REVIEWS: "Đánh giá sau mua",
            QUARTERS: "Thị phần", YEARS: "Thị phần",
            ECOMMERCE: "Doanh số", RETAIL: ("Doanh thu", "Số cửa hàng"),
        }
        matching = [source for source in candidates if source["loai_du_lieu"].startswith(source_types[sheet])]
        if len(matching) != 1:
            raise ValueError(f"{url_key}: cần đúng một tham chiếu khớp loại dữ liệu")
        return matching[0]["ma_nguon"]

    def listing(self, row):
        price = row.numeric("gia_ban_vnd", required=True, minimum=1, integer=True)
        original = row.numeric("gia_goc_vnd", minimum=1, integer=True)
        discount = row.numeric("giam_gia_phan_tram", maximum=1)
        if original is not None:
            if price > original:
                raise ValueError("gia_goc_vnd thấp hơn gia_ban_vnd")
            if discount is not None:
                implied = Decimal(original - price) / original
                if abs(discount - implied) > HALF_PERCENTAGE_POINT:
                    raise ValueError("giam_gia_phan_tram không khớp hai mức giá")
        return {
            **self.product(row), "sku": row.text("sku"), "dong_may": row.text("dong_may", False),
            "ram_gb": row.numeric("ram_gb", minimum=1, integer=True, maximum=65535),
            "bo_nho_gb": row.numeric("bo_nho_gb", minimum=1, integer=True, maximum=65535),
            "phan_khuc_gia": row.text("phan_khuc_gia"),
            "gia_ban_vnd": price, "gia_goc_vnd": original, "giam_gia_phan_tram": discount,
            "diem_danh_gia": row.numeric("diem_danh_gia", maximum=5),
            "so_luot_danh_gia": row.numeric("so_luot_danh_gia", integer=True),
            "luot_ban_hien_thi": row.numeric("luot_ban_hien_thi", integer=True),
            "kenh": self.label("kenh", row.text("kenh_ban")),
            "chuoi": self.label("chuoi", row.text("cua_hang")),
            "nguoi_ban": row.text("nguoi_ban"), "khu_vuc": row.text("khu_vuc", False),
            "ky": self.collection_day(row),
        }

    def review(self, row):
        return {
            **self.product(row), "ma_danh_gia": row.text("ma_danh_gia"),
            "customer_key_an_danh": row.text("customer_key_an_danh"),
            "bien_the_da_mua": row.text("bien_the_da_mua", False),
            "gia_ban_vnd_tai_thoi_diem_thu_thap": row.numeric(
                "gia_ban_vnd_tai_thoi_diem_thu_thap", minimum=1, integer=True,
            ),
            "diem_sao": row.numeric("diem_sao", minimum=1, maximum=5, integer=True),
            "ngay_danh_gia": self.collection_day(row, "ngay_danh_gia", False),
            "noi_dung_danh_gia": row.text("noi_dung_danh_gia"),
            "da_mua_hang_xac_thuc": row.text("da_mua_hang_xac_thuc", False),
            "nguoi_ban": row.text("nguoi_ban"), "kenh": self.label("kenh", row.text("kenh_ban")),
            "chuoi": self.label("chuoi", row.text("cua_hang")), "ky": self.collection_day(row),
        }

    def share(self, sheet, row):
        year = row.numeric("nam", required=True, minimum=1900, maximum=9999, integer=True)
        quarter = None
        if sheet == QUARTERS:
            quarter = row.numeric("quy", required=True, minimum=1, maximum=4, integer=True)
        ky = self.period(year, quarter)
        if quarter and ky != row.text("ky"):
            raise ValueError("Ky không khớp Nam/Quy")
        return {
            "ky": ky, "thuong_hieu": self.brand(row.text("thuong_hieu")),
            "thu_hang": row.numeric("thu_hang", required=True, minimum=1, integer=True),
            "thi_phan": row.numeric("thi_phan", required=True, maximum=1),
            "to_chuc_nguon": row.text("to_chuc_nguon"), "pham_vi": row.text("pham_vi", False),
        }

    def ecommerce(self, row):
        label, kind = row.text("ky"), row.text("loai_ky")
        quarter = re.fullmatch(r"Q([1-4])/(\d{4})", label)
        half = re.fullmatch(r"6 tháng đầu (\d{4})", label)
        if quarter and kind == "Quý":
            ky = self.period(int(quarter[2]), int(quarter[1]))
        elif half and kind == "6 tháng":
            ky = self.period(int(half[1]), half=True)
        else:
            raise ValueError("Kỳ TMĐT không hợp lệ")
        subject, name = row.text("doi_tuong"), row.text("thuong_hieu_hoac_nganh")
        if subject not in ("Thương hiệu (toàn sàn, không chỉ điện thoại)", "Ngành Điện thoại & Máy tính bảng", "Toàn ngành"):
            raise ValueError("Phạm vi TMĐT không hợp lệ")
        brand = None if subject == "Toàn ngành" else self.brand(name)
        return {
            "ky": ky, "doi_tuong": subject, "thuong_hieu_hoac_nganh": name, "thuong_hieu": brand,
            "doanh_so_ty_vnd": row.numeric("doanh_so_ty_vnd", required=True),
            "tang_truong_yoy": row.numeric("tang_truong_yoy", minimum=-1),
            "kenh": self.label("kenh", row.text("kenh")),
            "to_chuc_nguon": row.text("to_chuc_nguon"),
        }

    def retail(self, row):
        year = row.numeric("nam", required=True, minimum=1900, maximum=9999, integer=True)
        return {
            "ky": self.period(year), "doanh_nghiep": row.text("doanh_nghiep"),
            "chuoi": self.label("chuoi", row.text("chuoi")),
            "doanh_thu_ty_vnd": row.numeric("doanh_thu_ty_vnd"),
            "tang_truong_yoy": row.numeric("tang_truong_yoy", minimum=-1),
            "so_cua_hang_cuoi_nam": row.numeric("so_cua_hang_cuoi_nam", integer=True),
        }

    def business_row(self, sheet, number, row):
        url_key = {LISTINGS: "link_san_pham_hoac_danh_muc", REVIEWS: "link_san_pham"}.get(sheet, "link_nguon")
        record = {"ma_nguon": self.source_code(sheet, row, url_key)}
        if sheet in (QUARTERS, YEARS):
            record.update(self.share(sheet, row))
        else:
            mapping = {LISTINGS: self.listing, REVIEWS: self.review, ECOMMERCE: self.ecommerce, RETAIL: self.retail}
            record.update(mapping[sheet](row))
        record.update(ghi_chu=row.text("ghi_chu", False), sheet=sheet, dong_excel=number)
        table = TABLES[sheet]
        key = tuple(record[field] for field in BUSINESS_KEYS[table])
        if key in self.rows[table]:
            raise ValueError(f"Trùng khóa nghiệp vụ {table}")
        self.rows[table][key] = record

    def sheet(self, name, staged):
        good = bad = 0
        missing = Counter()
        if name == GUIDE:
            good = len(staged)
        else:
            fields = HEADERS[name].split()
            header = staged.get(1, [])
            if [str(clean(v)).casefold() for v in header[:len(fields)]] != fields:
                bad += 1
                self.rejects.append((name, 1, "Tiêu đề cột không khớp hợp đồng"))
            else:
                for number, raw in staged.items():
                    values = [clean(v) for v in raw[:len(fields)]]
                    if number == 1 or not any(v is not None for v in values):
                        continue
                    if name == QUARTERS and isinstance(values[0], str) and values[0].startswith("Biểu đồ thị phần theo quý"):
                        continue
                    row = ExcelRow(zip(fields, values, strict=True))
                    missing.update(key for key, val in row.items() if val is None)
                    try:
                        if name == REFERENCES:
                            self.reference(row)
                        elif name == DICTIONARY:
                            for field in fields:
                                row.text(field)
                        else:
                            self.business_row(name, number, row)
                        good += 1
                    except ValueError as exc:
                        bad += 1
                        self.rejects.append((name, number, str(exc)))
                if name in TABLES and good == bad == 0:
                    self.rejects.append((name, 0, "Sheet nghiệp vụ bắt buộc không có dòng dữ liệu"))
        self.stats.append({
            "sheet": name, "so_dong_staging": len(staged), "so_dong_du_lieu": good + bad,
            "so_dong_hop_le": good, "so_dong_loi": bad,
            "null_theo_cot": json.dumps(missing, ensure_ascii=False),
        })

    def check_market_totals(self):
        groups = defaultdict(list)
        market = self.rows["thi_phan"]
        stats_by_sheet = {stat["sheet"]: stat for stat in self.stats}
        for key, row in market.items():
            scope = row["pham_vi"]
            group = (row["ky"], scope.casefold() if scope else None, row["to_chuc_nguon"].casefold())
            groups[group].append((key, row))
        for (period, scope, source), entries in groups.items():
            total = sum(row["thi_phan"] for _, row in entries)
            if total > 1 + HALF_PERCENTAGE_POINT * len(entries):
                reason = f"Tổng thị phần {total:.2%} vượt 100% sau dung sai làm tròn ({period}, {scope or 'NULL'}, {source})"
                for key, row in entries:
                    self.rejects.append((row["sheet"], row["dong_excel"], reason))
                    stats = stats_by_sheet[row["sheet"]]
                    stats["so_dong_hop_le"] -= 1
                    stats["so_dong_loi"] += 1
                    del market[key]

    def transform(self, staged):
        sheets = defaultdict(dict)
        for row in staged:
            sheets[row["sheet"]][row["dong_excel"]] = json.loads(row["payload"])
        for name in (*HEADERS, GUIDE):
            self.sheet(name, sheets[name])
        self.check_market_totals()
        return self
