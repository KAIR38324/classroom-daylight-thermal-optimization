# 热舒适理论的补充核查

2026 年 12 月 30 日补入，独立于首轮书目复核。

- `apmv24` 对照雷丁大学[作者接受稿](https://centaur.reading.ac.uk/116593/1/aPMV%20calculation-R2%20Cent%20AUR.pdf)的题录页、系数推导及表 1，与[期刊题录](https://doi.org/10.1016/j.buildenv.2024.111481)核对。该文研究自适应系数的估计及零点处理，不能证明本项目具体选用了哪个系数。
- `gb50785` 的[条文及说明](https://www.yuanlin8.com/guifan/jianzhu/4211921a.html)第 5.1 至 5.2 节区分非人工冷热源条件、自适应系数与评价等级。教学时段聚合为本文研究定义。
- `scDGP06` 第 3 式可用来辨别窗眩光指数的两种立体角，另以公开 [Radiance 2.11 版 evalglare 源代码](https://www.radiance-online.org/cgi-bin/viewcvs.cgi/ray/src/util/evalglare.c?revision=2.11&view=markup)对照常数位置。此处版本号指该文件修订版，不代表论文原实验程序版本。

- `evalDGI` [固定修订版本的源文件](https://github.com/NatLabRockies/Radiance/blob/2fcca99ace2f2435f32a09525ad31f2b3be3c1bc/src/util/evalglare.c#L1087-L1108)第 1099 至 1106 行明列位置指数的平方、常数 0.478、背景亮度及光源平均亮度；文件首部注明修订号和日期。第 2953 至 2969 行说明无源分支的处理。正文给出的是与该项目实现相符的常用公式，未由此推定课题存档中所装组件的版本。

## 综述图表补查

- `litWu24`　Wu 与 Wagner（2024）。[期刊论文](https://doi.org/10.1016/j.enbuild.2024.113891)及[作者机构公开全文](https://publikationen.bibliothek.kit.edu/1000167555/152096929)。第 4 页和文末结论。湖南衡阳乡村自然通风中学冬季、过渡季、夏季热中性温度依次为 14.9、19.2、25.7 ℃，对应问卷中热环境可接受的比例为 79.3%、81.8%、71.9%。对同校不同季节的描述不外推为河南项目设定温度。
- `zhWang2017Qinghai`　[期刊全文](https://www.jcee.com.cn/zh/article/doi/10.11835/j.issn.1674-4764.2017.01.006/)中 MTS 与 PMV 分别为零所对应的中性温度，冬季为 13.8、14.5 ℃。`zhJiang2022Luoyang`　[公开全文](https://www.scszlxh.com/uploads/6760397a.pdf)第 4 页，同一口径的夏季数值为 26.5、24.6 ℃。差值均以现场回归减去模型预测，保留原文一位小数。两组是独立调查。
- `litElwy24`　Elwy 与 Hagishima（2024）。[期刊全文](https://www.sciencedirect.com/science/article/pii/S0378778824008855)图 10 及其上方的正文。进入决定系数比较的 176 个代理模型中有 137 个基于人工神经网络，计量单位为模型，不能当作论文篇数或某一模型胜出次数。
- `litTag26`　Taghavifard 与 Cheraghi（2026）。[会议论文](https://papers.cumincad.org/cgi-bin/works/paper/caadria2026_606)，[DOI](https://doi.org/10.52842/conf.caadria.2026.3.397)。第 2 节。通过对话组织不同朝向的开窗约束和目标，影响优化过程。与已有方案的筛选分开讨论。
- `mtChen2026ZZ`　[期刊全文](https://www.mdpi.com/2075-5309/16/10/2020)表 3 为分朝向六个模型的固定测试集结果，表 4 按输出列出五折结果，未逐朝向列示。正文第 2.2.1、2.5、3.4.3 和 3.5.4 节另核优化对象、回代计算和偏好表达。图中仅重绘表列数字，不引入学位论文实验数据。

## 建筑师参与、偏好转译与校验

- `litXu09Arch`　徐峰、张国强、解明镜（2009）。[论文原文](https://www.chinasbe.com/uploadfile/2015/1125/20151125090201568.pdf)，[篇卷页核对](https://www.chinasbe.com/index.php?a=show&c=index&catid=27&id=229&m=content)。围绕集成化设计将建筑模拟与评价置于多个设计阶段。原研究对象为建筑节能，本文借其讨论动态反馈的时机。
- `litYuan23Arch`　袁烽、许心慧、王月阳（2023）。[学校转载及作者](https://www.szcp.edu.cn/_design/xwdt/20567.html)，[期刊引文核页](https://bjjz.cbpt.cnki.net/portal/journal/portal/client/paper/ccb05066b35f1ad0ec9fb8f202fccfe6)。从建筑师与人工智能的互动看设计分工。文中的生成议题不能用来证明本平台的推荐准确。
- `litAmershi19`　[CHI 2019 原文](https://www.microsoft.com/en-us/research/wp-content/uploads/2019/01/Guidelines-for-Human-AI-Interaction-camera-ready.pdf)表 1 的第 9、10 条，核对[便于修正](https://www.microsoft.com/en-us/haxtoolkit/guideline/support-efficient-correction/)和[不确定时缩小服务范围](https://www.microsoft.com/en-us/haxtoolkit/guideline/scope-services-when-in-doubt/)。作为错误修正与澄清的依据，不将设计原则当作受试实验证据。
- `litPicard21`　[ACL 主办方题录和全文](https://aclanthology.org/2021.emnlp-main.779/)。原研究在生成时利用增量解析限制形式语言的候选输出。仅用于说明什么是形式约束。本文区分生成期约束与生成后逐项校验，未认定项目部署了 PICARD。
