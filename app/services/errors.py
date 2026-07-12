"""[biz] services 層共用例外。routers 依型別轉成對應 HTTP 狀態碼,services 本身不碰 HTTP。"""


class DuplicateProductError(Exception):
    """items 內 product_id 重複(BUILD-SPEC §6:422)。"""


class InsufficientStockError(Exception):
    """庫存不足,或品項不存在(原子扣庫存 rowcount=0,BUILD-SPEC §7.1:409 insufficient_stock)。"""


class LeadNotFoundError(Exception):
    """convert 目標 lead 不存在(BUILD-SPEC §6:404)。"""


class LeadAlreadyConvertedError(Exception):
    """convert 目標 lead 已是 converted(原子條件更新 rowcount=0,BUILD-SPEC §6:409)。"""
