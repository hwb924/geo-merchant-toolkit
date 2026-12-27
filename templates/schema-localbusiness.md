# Schema.org LocalBusiness 结构化数据模板

官网单页（哪怕只有一个页面）是商家自己能完全控制的信源。
在页面 `<head>` 里放一段 JSON-LD 结构化数据，等于把 NAP 口径表
以机器可读的形式再声明一次：搜索引擎与 AI 检索在抓取官网时，
能直接拿到名称、地址、电话、营业时间，不必从正文里猜。

前提：字段值必须与 [NAP 标准口径表](NAP-template.md) 逐字一致。
结构化数据与页面可见内容不一致（比如 JSON-LD 里写了页面上没有的
评分、价格）属于误导性标记，可能被搜索引擎降权，也会让 AI
引用到互相矛盾的信息——这正是 GEO 要消除的东西。

## 模板（复制后替换占位符）

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "（对外品牌，与招牌一致）",
  "legalName": "（营业执照公司全称）",
  "description": "（一句话说清做什么、服务谁，60 字以内，不用最高级表述）",
  "url": "https://example.com/",
  "telephone": "+86-000-0000-0000",
  "address": {
    "@type": "PostalAddress",
    "addressCountry": "CN",
    "addressRegion": "（省）",
    "addressLocality": "（市）",
    "streetAddress": "（区/县 + 路 + 门牌，与执照地址一致）"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": 0.0,
    "longitude": 0.0
  },
  "openingHoursSpecification": [
    {
      "@type": "OpeningHoursSpecification",
      "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
      "opens": "09:00",
      "closes": "18:00"
    }
  ],
  "sameAs": [
    "（地图商户页链接）",
    "（百科词条链接，如有）",
    "（官方社交账号主页链接）"
  ]
}
</script>
```

## 字段说明

| 字段 | 填什么 | 注意 |
|---|---|---|
| `@type` | 行业更具体的子类型优先 | 餐饮用 `Restaurant`、教育培训可用 `EducationalOrganization`、零售用 `Store`；不确定就用 `LocalBusiness`，不要乱选 |
| `name` / `legalName` | 对外品牌 / 执照全称 | 两者不同时都填；AI 回答里出现哪个名字，取决于它抓到的信源，两个都声明能减少「查无此店」 |
| `description` | 业务一句话 | 写事实（做什么、在哪、服务谁），不写「全市最好」这类无证据的最高级 |
| `telephone` | 对外咨询电话 | 带国家区号 `+86`，与地图、百科、弹药文章里出现的号码完全一致 |
| `address` | 执照地址拆分 | `streetAddress` 不要写简称或地标式描述（「XX 商场三楼」放页面正文，不进结构化数据） |
| `geo` | 门店经纬度 | 从地图商户后台复制，不要凭记忆估；坐标错了会把导航带偏 |
| `openingHoursSpecification` | 营业时间 | 按星期几分组；节假日特殊时间不要写死在这里，页面正文另行说明 |
| `sameAs` | 其他官方主页链接 | 只放商家自己控制或已认领的页面（地图认领页、百科、官方账号），不要放黄页聚合站的未认领条目 |

## 不要填的字段

- `aggregateRating` / `review`：除非评分真实来自页面上可见的用户评价
  且可溯源。给自己编评分是最常见的误导性标记。
- `priceRange`：价格体系不稳定时宁可不填；填了就要与实际收费一致。
- `founder`、`foundingDate` 等：填了就要能拿出执照或公开记录佐证，
  拿不出就不填——事实库三区里「事实」区的标准同样适用。

## 上线前自查

1. 用 Schema.org 官方校验器（validator.schema.org）或搜索引擎的
   富媒体结果测试工具粘贴页面 URL，确认 JSON 无语法错误、
   类型被正确识别。
2. 逐字段对照 NAP 口径表：名称、电话、地址、营业时间四项逐字一致。
3. 页面正文里同样出现这四项（结构化数据不能是页面上看不到的信息）。
4. 改电话、搬地址、改营业时间时，JSON-LD 与 NAP 表、地图、百科
   同步修改——只改一处等于制造新的矛盾信源。
5. 双周验证打分时若 AI 回答里的电话/地址与口径表不符，
   先查官网 JSON-LD 是否被改动过，再去纠正外部信源。

## 预期管理

结构化数据解决的是「机器读得懂、读得准」，不直接带来排名或推荐。
它的价值在与 NAP 一致性、A 级信源、内容弹药叠加后，
让 AI 在引用商家信息时少出错、敢引用。效果观察周期与整体 GEO
一致，按 8–12 周预期，不因加了 JSON-LD 而缩短。
