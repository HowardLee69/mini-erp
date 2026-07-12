"""[biz] services 層共用例外。routers 依型別轉成對應 HTTP 狀態碼,services 本身不碰 HTTP。"""


class DuplicateProductError(Exception):
    """items 內 product_id 重複(BUILD-SPEC §6:422)。"""


class InsufficientStockError(Exception):
    """庫存不足(原子扣庫存 rowcount=0,BUILD-SPEC §7.1:409 insufficient_stock)。"""


class ProductNotFoundError(Exception):
    """items 內含不存在的 product_id(BUILD-SPEC §13 F1:422 product_not_found,訂單零殘留)。"""

    def __init__(self, missing_ids: list[int]):
        self.missing_ids = missing_ids
        super().__init__(f"product_not_found: {missing_ids}")


class LeadNotFoundError(Exception):
    """convert 目標 lead 不存在(BUILD-SPEC §6:404)。"""


class LeadAlreadyConvertedError(Exception):
    """convert 目標 lead 已是 converted(原子條件更新 rowcount=0,BUILD-SPEC §6:409)。"""
