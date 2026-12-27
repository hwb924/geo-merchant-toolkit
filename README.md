# GEO Merchant Toolkit

让本地商家被 AI 推荐的一套可复用流程：当用户问豆包、DeepSeek、千问、百度 AI「XX 哪家好」「XX 学 XX 去哪」时，AI 有机会把你的店作为答案引用。

> GEO = Generative Engine Optimization（生成式引擎优化）。它不是传统 SEO，也不是「AI 投毒」：豆包、DeepSeek 没有面向企业的收录提交接口，任何「保证收录 / 保前三」的服务卖的都是话术。本工具包只做正规品牌信息基建。

## 这套流程解决什么问题

本地商家在 AI 问答里「不存在」，通常不是因为店不好，而是因为 AI 检索不到可信、一致、可引用的商家资料。本工具包把这件事拆成可执行的步骤：

1. **NAP 标准口径**：全称、品牌、地址、电话、营业时间全网逐字一致
2. **事实库三区分治**：事实 / 观点 / 营销表达分开管理，弹药只引用有证据的事实
3. **官网单页**：Schema.org LocalBusiness 结构化数据 + 地图入口
4. **A 级信源建设**：政府公示可检索 + 稿源单位原创报道（决定「被推荐」的天花板）
5. **内容弹药**：问题型标题、答案前置、具名数据、表格化，按平台分发（豆包认头条/抖音，DeepSeek 认知乎与百度索引）
6. **地图认领与百科**：高德/百度商户认领指引
7. **验证体系**：双周 5 问题 × 5 平台 0–3 分制打分，效果滞后 8–12 周如实预期

完整 SOP 见 [SOP.md](SOP.md)，模板见 [templates/](templates/)：

- [NAP 标准口径表](templates/NAP-template.md)
- [事实库三区模板](templates/fact-base-three-zones.md)
- [内容弹药文章模板](templates/content-article-template.md)
- [问题库生成指南](templates/question-bank-guide.md)
- [平台分发清单](templates/platform-distribution-checklist.md)
- [验证打分表](templates/verification-scorecard.md)
- [Schema.org 结构化数据模板](templates/schema-localbusiness.md)：官网单页 JSON-LD 模板，字段说明、不要填的字段与上线前自查
- [监测打分脚本](scripts/README.md)：双周 5×5 打分的记录与汇总工具（纯标准库 Python，附虚构示例数据）
- [脱敏案例复盘](cases/anonymized-case-review.md)：一家本地家装公司 12 周试点，基线、动作、复测分数与没用的动作
- [常见问题 FAQ](FAQ.md)：效果周期、预算优先级、没官网怎么办、AI 说错信息怎么改、验证方法
- [变更记录 CHANGELOG](CHANGELOG.md)：每个版本新增了什么、计划中但未承诺日期的事项

## 红线

- 不承诺排名、不承诺效果数字
- 不投毒、不制造伪共识、不买假新闻、不藏指令
- 对外内容只用可验证事实，商家自述数据标注「商家自述，未独立验证」
- AI 生成内容按《人工智能生成合成内容标识办法》做标识

## 适用对象

本地实体商家（教育、餐饮、零售、服务业）、帮商家做线上获客的服务商、研究 GEO/AEO 的从业者。

## License

MIT
