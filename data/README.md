# 数据、口径及使用条件

两张原始表于 2026-12-11 取得，单位均为 1973 年秋季入学的申请份数。全校表与六院系表范围有重叠，分别计算，不拼接或相加。文件为 UTF-8，随附 .gitattributes 禁止修改原始表换行。读入时校验字节级 SHA-256。

## 全校 101 个招生单位

[原论文扫描件](https://faculty.ucmerced.edu/jvevea/classes/Spark/readings/Bickel-Berkeley.pdf) 第 399 页表 1 的 Observed 两列，逐格转录为 raw/campus.csv。第 398 页界定了可以作出决定的 12,763 份申请。Gender 是原表报告的性别类别，Admitted 和 Rejected 分别对应 Admit 和 Deny，Source 记录位置。只录入事实频数，保留署名与出处。原文版权归权利人，本项目不再分发扫描件、图或版面，未获论文整体的开放许可。

Bickel, P. J., Hammel, E. A. & O’Connell, J. W. (1975). Sex Bias in Graduate Admissions: Data from Berkeley. Science 187(4175), 398–404. [DOI](https://doi.org/10.1126/science.187.4175.398)

SHA-256 `919deca7415dc3376d571f71be0e5f69c87508e3cd006ed865f9ef75f0817b76`

## 六个申请量最大的院系

raw/UCBAdmissions.csv 为 [Rdatasets 的 CSV](https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/master/csv/datasets/UCBAdmissions.csv) 原文件。对照 [R datasets 手册](https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/UCBAdmissions.html)、[R 官方源数组](https://svn.r-project.org/R/trunk/src/library/datasets/data/UCBAdmissions.R) 和 [源数组镜像](https://raw.githubusercontent.com/wch/r-source/trunk/src/library/datasets/data/UCBAdmissions.R)，按 Admit 最快、Gender 次之、Dept 最慢的顺序核对全部 24 个单元。rownames 仅是行号，Admit 为 Admitted/Rejected，Gender 为 Male/Female，Dept 为 A–F，Freq 为每个组合中的申请份数。无缺失、重复组合或负数。总数 4,526。女性 557/1,835，男性 1,198/2,691。

[原包说明](https://raw.githubusercontent.com/wch/r-source/trunk/src/library/datasets/DESCRIPTION.in) 标为 R 的一部分。[Rdatasets 的许可说明](https://github.com/vincentarelbundock/Rdatasets#license) 区分仓库代码和数据，未确认每组数字的单独许可。此处仅随附公开事实频数供教学复核，保留原始出处，不将镜像代码的 GPL-3 直接当成数据许可，也不对数据另授许可。进一步使用时请核实对应条件。

SHA-256 `92ae5a362fd3a09847ee388823286381b847b48fd1c9a1eca387c987a1b5eba3`

## 对照值与计算范围

- [原论文第 399 页表 1](https://faculty.ucmerced.edu/jvevea/classes/Spark/readings/Bickel-Berkeley.pdf#page=2) 的四个观察数是分析输入。期望数、偏差和检验统计量由程序计算。Notebook 中另外录入的原表报告值仅用于比对。原表将尾概率印为 0，重算的两个尾概率都大于 0。
- 第 401 页给出分层公式。第 402 页表 3 的 96 个招生单位缺少完整的分层计数，无法用全校四格数反推出每一层的申请分布。项目中的分层结果仅涉及 A–F。标准化与逐一移除是本项目的拓展。
- R 手册中的男对女 OR 为 1.83。按人数计算，(1198 × 1278) / (1493 × 557) 约为 1.8411，常规四舍五入得到 1.84。差异原因不明。结果表统一报告反方向的女对男 OR。

## 从计数到各张表

- processed/counts.csv 每个院系和性别一行，按结局展开，无插补。results/campus_cells.csv 保留全校各格的观察数、期望数及残差。
- campus、six 和 departments 中 n 是总申请数，nf、nm 分别为女性和男性申请数，fa、ma 为录取数，fr、mr 为拒绝数。pf、pm、pooled 分别为女、男与合并录取率，均为 0 至 1 的比例。gap_pp、low_pp、high_pp 是女性减男性的百分点差和 Newcombe 95% 区间。OR 及 OR_low、OR_high 为女对男的录取优势比和对数近似区间。
- flow_f、flow_m 表示各性别投向该院系的比例。weight 是两组合计构成，contribution_pp 是该权重乘院系率差。expected_f、diff_f、variance、balance 为层内女性录取期望数、实际减期望、超几何方差、概率差系数。stratified 汇总分层检验及 OR 异质性检验。df 表示自由度。
- sensitivity 的 All 为全部，A–F 指移除的院系。raw_f/m、std_f/m 分别是粗率、标准化率。raw_pp、std_pp 是对应差值，low_pp 和 high_pp 是固定权重下标准化差的近似 95% 区间。change_pp 为该情形标准化差减完整样本标准化差。w_A 至 w_F 为各次共同权重。
