# 数据库保护测试报告
SAFETY_GATE=BLOCKED broker_orders=FORBIDDEN。STAGING候选未部署。

判定 PASS（离线临时库）。TestDbGuard 6项：正常保留、缺account不自动初始化、缺DB不自动创建、结构不符停止、initial不符不重置、迁移备份校验报告+禁DELETE。正式DB未触碰。
