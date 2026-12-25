"""Database extraction helper; the pipeline stages a consistent transactional snapshot."""
from sqlalchemy import text

def extract_sales(conn):
    return conn.execute(text("SELECT c.*,d.ngay_dat,d.ma_cua_hang,d.ma_khach_hang,d.ma_kenh,d.trang_thai FROM phone_source.chi_tiet_don_hang c JOIN phone_source.don_hang d USING(ma_don_hang)")).mappings().all()
