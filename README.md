# FatePal 四柱录入校验器

[English usage guide](README.en.md)

录入「甲子 戊寅 丙申 戊子」，四对干支各自都在六十甲子里。问题出在前两柱的搭配。按甲年起月，寅月应为丙寅。程序会指出这处差别，供你回查原始记录，并保留录入值。

适用于古籍校勘、电子表格清洗和排盘软件回归测试。Python 3.9 及以上，运行和测试只用标准库。全程离线，接受年、月、日、时四柱，无需姓名、地点或出生日期。

## 第一次使用

下载仓库，进入含有 `fatepal_bazi_check.py` 的目录。以下命令使用 Python 3，可按环境将 `python3` 换成 `python`。

```sh
python3 -m fatepal_bazi_check 甲子 丙寅 丙申 戊子
python3 -m fatepal_bazi_check "甲子戊寅丙申戊子"
```

第一条通过。第二条会逐柱说明，并包含下面这行，进程退出码为 1。

```text
  [复核] 年上起月按甲年从丙寅月起，向后数 0 步到寅月，应为丙寅，录入戊寅，请核对原始记录。
```

如果原件按时、日、月、年从左向右排列，请先核实列名并调换列序。程序不会猜测方向、替换形近字或调整换日规则。

## 批量校验与结果导出

使用 UTF-8 CSV。首行固定为 `year,month,day,hour`。每行一条记录，空字段保留原列位。可以从[六条合成样本](examples/pillars.csv)开始。

```sh
python3 -m fatepal_bazi_check --csv examples/pillars.csv
python3 -m fatepal_bazi_check --csv examples/pillars.csv --json > checks.jsonl
python3 -m fatepal_bazi_check --csv - --json < examples/pillars.csv
```

| 样本记录 | 预期结果 |
| --- | --- |
| 1、6 | 两组关系均相符，第 6 条覆盖丑月和亥时 |
| 2 | 年干起月不合 |
| 3 | 日干起时不合 |
| 4 | 两组关系均不合 |
| 5 | 月柱为空，跳过年上起月，日上起时仍报告不合 |

带 `--json` 时每条记录输出一行 JSON。批量输出的 `record` 从表头之后的第 1 条开始计数。原文单元格可能出现在输出中，请自行妥善保存结果文件。

| 退出码 | 含义 |
| --- | --- |
| 0 | 全部记录通过 |
| 1 | 校验已完成，至少一条需要复核。自带样本会得到此码 |
| 2 | 命令、文件、编码、CSV 语法或表头有误，或只有表头。已输出的部分不能当作完整批次 |

## 在 Python 中使用

把单文件模块放在项目可导入的位置。单条文本可以连写，也可用空白或逗号、顿号分隔。空白与逗号分隔方式请勿混用，逗号两侧的空格可以保留。

```python
from fatepal_bazi_check import check, check_columns, check_csv

assert check("壬寅，癸丑，己巳，乙亥")["ok"]
report = check_columns(["甲子", "戊寅", "丙申", "戊子"])
for item in report["checks"]:
    if item["status"] == "fail":
        print(item["rule"], item["reason"], item.get("expected"))

with open("examples/pillars.csv", encoding="utf-8-sig", newline="") as f:
    print([row["record"] for row in check_csv(f) if not row["ok"]])
# [2, 3, 4, 5]
```

`ok` 表示整条记录是否相符，`pillars` 保留去掉首尾空白的输入列。检查项含规则名 `rule`、状态 `status` 和中文解释 `reason`。列数不对时仅返回 `format`。四列齐全时依次检查 `year`、`month`、`day`、`hour`、`year_month`、`day_hour`。每项状态为 `pass`、`fail` 或 `skip`。可计算的跨柱检查另附 `expected`，表示固定起算天干与目标地支时的推导值。

## 能查到什么

可以识别错位、错字、干支阴阳不合以及月干、时干与起算规则不合。即使每条检查都通过，也不能证明四柱在某个真实时刻同时出现。排盘和录入之间还有时区、换日、交节等环节，详见[计算方法与边界](docs/method.md)。本工具不推断性格、运势或人生事件。

## 验证与复现

```sh
python3 -m unittest discover -s tests -v
```

测试遍历十干和十二支的 120 种组合，逐格核对五组起月和起时参照表，以及空列、错字和命令行退出码。另对照 [FatePal 公开命例表](https://fatepal.ai/learn/bazi-basics/case-library)的 183 条记录，174 条相符，9 条待查，分类与表中校注一致。[复核方法与版本指纹](docs/verification.md)提供独立复现命令。

代码采用 MIT 许可。引用的站外页面和原书材料不随本项目分发。

## 获取源码与维护

[下载 v1.0.0 源码](https://github.com/PRCrecluse/fatepal-bazi-check/archive/refs/tags/v1.0.0.zip) 并解压后，在根目录运行 `python3 -m unittest discover -s tests -v`。源码使用 [MIT 许可](LICENSE)。欢迎按[贡献说明](CONTRIBUTING.md)提交可复现的合成样例。

## 区分抄录冲突与换日差异

四柱字符合法，仍可能出现年干与月干不相配的情况。先用 [FP-031 等 48 条录入样例](https://github.com/PRCrecluse/fatepal-devkit/tree/main/dataset)检查导入逻辑。如果两张盘各自都能通过，再用 [23 点换日对照 FPX-001](https://prcrecluse.github.io/fatepal/#case=FPX-001&lang=zh-CN)排查参数差异。校验器不会自行选择换日规则。
