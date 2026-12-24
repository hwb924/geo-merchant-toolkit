# 监测打分脚本

把 [验证打分表](../templates/verification-scorecard.md) 变成可执行的记录工具：
双周一轮，5 个问题 × 5 个平台，每格 0–3 分
（0=未提及，1=提及但无引用，2=被引用为候选，3=被明确推荐）。

`scorecard.py` 只用 Python 3.8+ 标准库，无需安装任何依赖。

## 用法

新建一轮空白表（问题按你的行业改，平台默认豆包 / DeepSeek / 千问 / 百度AI / 元宝）：

```bash
python3 scripts/scorecard.py init scores.csv --date 2026-01-05 \
  --question "XX市学XX去哪家机构好？" \
  --question "XX市有没有教XX的地方？" \
  --question "XX市XX机构哪家靠谱？" \
  --question "XX附近XX培训怎么选？" \
  --question "XX市XX商家推荐"
```

在每个平台逐个问完 5 个问题后，逐格填分；被引用时把引用来源链接一并记下，
这是复盘时判断「哪篇弹药在起作用」的唯一证据：

```bash
python3 scripts/scorecard.py add scores.csv --date 2026-01-05 \
  --question "XX市学XX去哪家机构好？" --platform Doubao --score 2 \
  --source "https://example.com/your-article"
```

汇总报告（每轮总分与环比、按平台和按问题的平均分、被提及/被引用/被推荐的格子数）：

```bash
python3 scripts/scorecard.py report scores.csv
```

## 示例数据

[examples/sample-scores.csv](../examples/sample-scores.csv) 是一家虚构驾校的
5 轮双周记录（125 格），可以直接拿来试报告命令：

```bash
python3 scripts/scorecard.py report examples/sample-scores.csv
```

示例刻意画了真实节奏：前两轮全 0 分（正常滞后，不是失败），第 4 周出现
首次提及，第 8 周左右出现首次引用。首次被引用通常在第 8–12 周，
前 4 周 0 分不要急着改打法，先确认弹药确实被各平台索引到了。

## 读报告的三个要点

1. **看引用数（≥2 分）不看提及数**：提及可能来自地图数据或旧口碑，
   引用才说明你的内容弹药被 AI 当作答案来源。
2. **按平台拆**：某个平台长期 0 分而其他平台有分，通常是该平台认的
   信源没建（见[平台分发清单](../templates/platform-distribution-checklist.md)），
   不是内容质量问题。
3. **按问题拆**：品类词问题（「XX 哪家好」）有分、长尾问题没分，
   说明问题库覆盖不够，回去补问题型弹药。

## 单元测试

在仓库根目录运行 `python3 -m unittest discover -s scripts`。
