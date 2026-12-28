"""NautilusTrader适配层：轻量模式禁止启动引擎。"""
class EngineAdapter:
    def start(self): raise RuntimeError("轻量研发模式禁止启动引擎，等独立VM")
