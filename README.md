# 合并院系为什么改变录取率差？

本项目复现 Bickel、Hammel 与 O’Connell（1975）在 [Sex Bias in Graduate Admissions: Data from Berkeley](https://faculty.ucmerced.edu/jvevea/classes/Spark/readings/Bickel-Berkeley.pdf) 表 1 中对全校研究生录取数据的汇总分析。随后用 R 收录的六院系计数复用原文分层方法，并拓展到直接标准化和逐一移除分析。

1. **全校表 1 能否重现？** 依据 [Bickel、Hammel 与 O’Connell（1975）](https://doi.org/10.1126/science.187.4175.398) 第 399 页的四格数，女性录取率低 9.70 个百分点。Pearson χ² 为 111.2497，Yates 校正后为 110.8489。只有后者保留一位小数与 110.8 吻合，无法由此确定作者的选项。
2. **合并与分层有什么区别？** [R 六院系数据](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/UCBAdmissions.html) 的粗差为 −14.16 个百分点，A、B、D、F 的院系内差为正。男性更多投向合并录取率较高的 A、B。按论文第 401 页方法，女性实际录取 557，期望 541.64，无校正 CMH 检验 p = 0.2169。层间方向和幅度不一致。
3. **同一构成下还差多少？** 按合并申请份额直接标准化，女性 43.00%，男性 38.73%，未舍入的两率相差 +4.26 个百分点。逐一移除并重新归一化，移除 A 后仅 +0.09，差距大小对院系构成很敏感。

![六个院系与合计的率差及95%区间](figures/02_gaps.png)

所有率差均为女减男，以百分点计。本文 OR 以男性为参照。仅在核对 R 手册时另列相反方向的 OR。检验和区间以统计模型为前提。全校 12,763 份与六院系 4,526 份分开分析。第 402 页表 3 的 96 个单位逐层数据未取得，六院系只复用方法。不能据此判定个体是否遭遇歧视。

## 如何核对报告中的数字

| 报告 | Notebook 小节 | 可查的结果文件 |
| --- | --- | --- |
| 第 4 页，表 1、表 2 | §2 逐格对照原文的观察数、期望数、偏差和两种卡方值 | [全校四格](results/campus_cells.csv)、[汇总检验](results/campus.csv) |
| 第 5 页，表 3、图 1 | §3 申请流向、合并录取率和优势比 | [六院系合计](results/six.csv)、[分院系](results/departments.csv) |
| 第 6 页，表 4、图 2 | §3–5 率差区间、分层偏差、同质性检验和贡献 | [分院系](results/departments.csv)、[分层统计](results/stratified.csv) |
| 第 7–8 页，表 5、图 3 和讨论 | §5–6 共同权重、A 的贡献、六次移除及区间 | [敏感性分析](results/sensitivity.csv) |

计算一律先用原始频数或未舍入的比例，最后才舍入。以共同权重为例，42.995538% − 38.731858% 约为 +4.26 个百分点。R 手册给出的男对女 OR 是 1.83，用手册所列人数重算得到 1.8411，保留两位为 1.84。这里采用计数的计算结果，正文女对男 OR 为 0.543。

## 在 Windows 上运行

在本目录打开 PowerShell。验证环境为 Windows x64、CPython 3.12.10，使用系统的 Microsoft YaHei。绘图也支持 Noto Sans CJK SC、思源黑体等，需预装其中之一。首次安装依赖需要访问软件包源或使用预先下载的安装包。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe execute_notebook.py
```

已有符合依赖的环境时，用该环境的 python 执行最后两条即可。分析只读本地原始数据，不需联网。run.py 重建处理表、结果与 PNG。execute_notebook.py 清空旧输出，使用当前解释器启动新 Jupyter 内核，成功后写回输出。也可在支持 Jupyter 的编辑器中打开 [admissions.ipynb](admissions.ipynb)，选择该环境，重启并全部运行。将第 6 节的 omit 从 "A" 改为 "B" 等即可重算。无需安装 R。所有推断均为确定性计算。

## 目录与方法

- [data](data/README.md) 说明来源、提取、字段、使用条件、SHA-256 和结果列。raw 保留输入，processed 存放分性别的院系宽表。
- [src/analysis.py](src/analysis.py) 实现两种 χ²、Newcombe 率差区间、对数 OR 区间、超几何方差、statsmodels 分层校验与异质性检验、标准化及留一分析。共同权重区间固定各层申请量，使用独立二项方差。
- [src/figures.py](src/figures.py) 绘制 [申请流向](figures/01_destinations.png)、[率差](figures/02_gaps.png)、[敏感性](figures/03_influence.png)。results 存放六张全精度 CSV。图表末位可能因展示时舍入而略有差异。
- [requirements.txt](requirements.txt) 固定分析及无界面执行 Notebook 的版本。运行中若指纹不符，应核对下载版本和换行符，不应跳过校验。
