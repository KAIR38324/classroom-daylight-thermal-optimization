# 计算性设计与教学建筑优化文献核对记录

检索日期为 2026 年 12 月 30 日。围绕教室设计任务做主题检索与相关文献追查，收录 34 条，其中期刊论文 30 篇、会议论文 3 篇、专著 1 部。按研究问题选取相关文献，收录量仅反映本次核对的范围。

## 检索范围

在期刊官网、作者机构库、会议论文集及开放书籍网站查阅原文或摘要，以 Crossref 题录和出版方记录核对作者、题名、载体、年份及 DOI。只查到摘要时，结论限于摘要明确报告的内容。点击题名可查出处，BibTeX 文件保留 32 条文献的 DOI。Cawley 与 Talbot 的论文按 JMLR 官网题录收录，Rasmussen 与 Williams 的专著按作者公开版版权页注明的 2006 年收录。各研究中相同的变量缩写未必具有相同的时间或空间统计口径。

- 教学空间与采光。`(school OR classroom) AND (daylight OR glare) AND thermal AND (multi-objective OR optimization)`，加搜 Zhengzhou、cold climate、exterior corridor。
- 性能模拟与代理模型。`building performance simulation AND (surrogate OR metamodel) AND (ANN OR Gaussian process OR accuracy)`。
- 搜索方法与验证。`Latin hypercube sampling`、`NSGA-II`、`Pareto assessment`、`model selection AND bias`、`cross-validation AND spatial`。
- 设计偏好与交互。`building performance design AND (multi-criteria decision OR preference)`、`large language models AND (building energy modeling OR daylighting OR multi-objective selection)`。

## 教学建筑与教室优化

| 引文键 | 文献与来源 | 核对依据 | 可支持的论述及适用界限 |
|---|---|---|---|
| `mtXu2021Two` | Xu（2021） [A two-stage multi-objective optimization method for envelope and energy generation systems of primary and secondary school teaching buildings in China](https://doi.org/10.1016/j.buildenv.2021.108142) | 期刊摘要及研究要点 | 研究将中小学教学楼围护结构设计与光伏发电系统划分为两个优化阶段，第一阶段用 ANN 配合多目标求解，涉及采光、热舒适、节能与经济性。同一教学楼上不同层级的设计任务需要分别界定可调变量。 |
| `mtXu2022Window` | Xu（2022） [A multi-objective optimization method based on an adaptive meta-model for classroom design with smart electrochromic windows](https://doi.org/10.1016/j.energy.2021.122777) | 期刊摘要及研究要点 | 中小学教室电致变色窗研究分别处理采光与观景功能，采用自适应元模型，并将 NSGA-II 用于神经网络训练与结构优化。其动态透射控制策略有别于固定外遮阳。 |
| `mtChen2026ZZ` | Chen（2026） [A Meta-Model-Based Multi-Objective Optimization Method for Primary and Secondary School Classrooms—A Case Study of Zhengzhou](https://www.mdpi.com/2075-5309/16/10/2020) | 期刊全文，摘要、指标定义及图表 | 以 10 项设计参数构建南北向各 3 个 ANN，预测 UDI、DGI 和制冷能耗强度 cEUI。多目标搜索与聚类针对南向教室，得到 390 个非支配方案。原文给出使用时段多视点 DGI 的第 95 百分位、部分方案的复算和自然语言赋权示例。热环境可接受时长与制冷能耗各有定义，不能直接比较增益。详见补充记录的原文定位。 |
| `mtMai2026Corridor` | Mai（2026） [Synergistic Optimization of Daylighting and Thermal Performance and Heterogeneous Design Strategies for Teaching Buildings with Different Exterior-Corridor Orientations](https://www.mdpi.com/2075-5309/16/21/4225) | 期刊原文，摘要与研究对象 | 广州外廊式教学楼研究比较南、北向外廊，发现高性能分类中教室进深及廊侧窗墙比的贡献随廊向而异。应在比较中明确区分走廊朝向、教室主采光面朝向和内外廊类型。案例涉及制冷能耗，参数区间不能直接移植到河南。 |

## 建筑模拟与代理模型

| 引文键 | 文献与来源 | 核对依据 | 可支持的论述及适用界限 |
|---|---|---|---|
| `mtWest2019` | Westermann（2019） [Surrogate modelling for sustainable building design – A review](https://doi.org/10.1016/j.enbuild.2019.05.057) | 期刊综述摘要与方法摘录 | 梳理可持续建筑设计中代理模型的三类用途，包括概念阶段预测、敏感性及不确定性分析、设计优化。计算代价低支持反复比较候选，仍需说明数据覆盖范围与代理误差。 |
| `mtMagnier2010` | Magnier（2010） [Multiobjective optimization of building design using TRNSYS simulations, genetic algorithm, and Artificial Neural Network](https://apps.uc.pt/mypage/files/uc5706/831) | 论文原文，摘要与仿真设置 | 以 TRNSYS 样本训练 ANN，再将其接入 NSGA-II，展示以快速模型辅助多目标搜索的早期实践。用于建立方法沿革，勿将 ANN 与遗传算法联合使用本身当作新意。 |
| `mtNguyen2014` | Nguyen（2014） [A review on simulation-based optimization methods applied to building performance analysis](https://doi.org/10.1016/j.apenergy.2013.08.061) | 期刊综述摘要 | 从仿真驱动的建筑优化研究中归纳不连续、多峰、多目标、代理模型与不确定性问题，可用于说明算法选择应服从建筑问题及计算预算。综述不提供本研究的收敛证据。 |
| `mtOstergard2017` | Østergård（2017） [Early Building Design: Informed decision-making by exploring multidimensional design space using sensitivity analysis](https://doi.org/10.1016/j.enbuild.2017.02.059) | 期刊摘要及研究要点 | 把建模人员的预处理与多方参与的方案讨论分开。先通过敏感性分析缩减设计空间，再借助交互可视化与元模型解释修改输入的综合后果，可对照建筑师在筛选与设计推敲中的角色。 |
| `mtOstergard2018` | Østergård（2018） [A comparison of six metamodeling techniques applied to building performance simulations](https://doi.org/10.1016/j.apenergy.2017.10.102) | 期刊摘要及研究要点 | 比较 6 种模型、5 项建筑性能指标和 8 个测试问题，除准确性外还考虑效率、稳健性、易用性和可解释性。在该试验中 GPR 精度较高，大训练集上的效率低于神经网络等方法。可据此提出按任务比较模型的理由，不能据此指定每个教室指标的优胜模型。 |
| `mtGao2021` | Gao（2021） [A new design exploring framework based on sensitivity analysis and Gaussian process regression in the early design stage](https://doi.org/10.1080/13467581.2020.1783271) | 期刊方法摘录 | 把敏感性分析与高斯过程回归用于建筑方案早期探索，强调区分设计者可调整的参数与空调设定、内部得热等情境条件。需要核实这些条件与具体教室模拟的关系。 |
| `mtLi2025Glare` | Li（2025） [Highly generalized surrogate models for indoor glare performance based on multimodal deep learning networks at the early design stage](https://doi.org/10.1016/j.buildenv.2025.112706) | 期刊摘要及方法摘录 | 多模态网络结合空间、材料及环境特征预测亮度分布和 DGP，讨论场景变化对眩光代理模型的泛化要求。该工作与单一结构化特征输入的 DGI 回归在量纲、目标和输入上均有差别。 |
| `mtMaltais2017` | Maltais（2017） [Daylighting 'energy and comfort' performance in office buildings: Sensitivity analysis, metamodel and pareto front](https://corpus.ulaval.ca/entities/publication/3ccc935a-cdea-4aa9-833b-9c401cecd581) | 作者机构库摘要 | 蒙特利尔办公建筑研究借助 1900 次模拟，比较窗墙比、挑檐等变量与年度眩光和照明需求的关系。可用于支持挑檐与开窗应当联合评估。文中 AGI 是年度指标，其取值不能直接解释某时刻的 DGI。 |
| `mtYue2023` | Yue（2023） [A comparison of six metamodeling techniques applied to multi building performance vectors prediction on gymnasiums under multiple climate conditions](https://doi.org/10.1016/j.apenergy.2022.120481) | 索引库作者摘要 | 以中国不同气候条件下的 4 个体育馆案例比较 6 类代理模型，预测能耗、温度和二氧化碳等指标。比较模型时兼顾精度、耗时、鲁棒性和使用成本，研究场景与普通教室不同。 |
| `mtCruz2024` | Cruz（2024） [Multi-objective optimization based on surrogate models for sustainable building design: A systematic literature review](https://doi.org/10.1016/j.buildenv.2024.112147) | 系统综述摘要及研究要点 | 在该文纳入的建筑多目标优化研究中，ANN 和 LHS 使用广泛，NSGA-II 常与非支配解分析配合。可用于判断技术组合是否已有先例，不能把综述样本外推为所有建筑研究。 |

## 试验设计与模型检验

| 引文键 | 文献与来源 | 核对依据 | 可支持的论述及适用界限 |
|---|---|---|---|
| `mtMcKay1979` | McKay（1979） [Comparison of Three Methods for Selecting Values of Input Variables in the Analysis of Output from a Computer Code](https://doi.org/10.1080/00401706.1979.10489755) | 原始论文摘要及采样定义 | 比较简单随机、分层及拉丁超立方采样，是连续设计参数按等概率区间分层的来源。在给定估计量和条件下讨论方差，不能据此宣称任意高维设计空间内的联合分布均匀。 |
| `mtStein1987` | Stein（1987） [Large Sample Properties of Simulations Using Latin Hypercube Sampling](https://doi.org/10.1080/00401706.1987.10488205) | 期刊摘要 | 拉丁超立方采样的大样本方差收益与被积函数的可加性有关。用于说明单变量边际分层仍需搭配对成组几何约束、参数相关及交互项的检查。 |
| `mtRumelhart1986` | Rumelhart（1986） [Learning representations by back-propagating errors](https://doi.org/10.1038/323533a0) | 期刊原始摘要 | 反向传播依据输出误差调整连接权重，隐层学习任务相关表示。可支撑 ANN 的训练原理，无法说明本研究的网络深度、训练预算或误差优于其他模型。 |
| `mtRasmussen2006` | Rasmussen（2006） [Gaussian Processes for Machine Learning](https://gaussianprocess.org/gpml/chapters/) | 教材开放原文，第 2、4、5 章 | 高斯过程回归的函数先验、协方差核、预测均值与方差、超参数学习。预测分布以核与噪声设定为条件，不能直接给物理模型或实测偏差定界。 |
| `mtKennedy2000` | Kennedy（2000） [Predicting the output from a complex computer code when fast approximations are available](https://www2.stat.duke.edu/courses/Spring14/sta961.01/ref/KennOHag2000.pdf) | 论文原文，摘要与模型说明 | 以贝叶斯方法利用高成本模拟与低成本近似结果的关联。若写北向眩光的多保真训练，需要明确各层的来源及差异模型。脚本命名不能证明采用了该文的具体建模方式。 |
| `mtCawley2010` | Cawley（2010） [On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation](https://jmlr.org/papers/v11/cawley10a.html) | 期刊原文与摘要 | 反复优化有限样本上的模型选择指标也会过拟合。提出保留独立测试集并将预处理、调参与最终评估分开的依据。论文中的验证设计不等同于本研究已经完成该验证。 |
| `mtRoberts2017` | Roberts（2017） [Cross‐validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure](https://doi.org/10.1111/ecog.02881) | 论文原文，分组验证讨论 | 有空间或层级依赖的数据应当按所需的推广场景考虑分块验证。该文来自生态领域，通用验证原则可用于说明同一学校多个样本随机切分与跨学校留出检验的区别。 |

## 多目标寻优与设计偏好

| 引文键 | 文献与来源 | 核对依据 | 可支持的论述及适用界限 |
|---|---|---|---|
| `mtDeb2002` | Deb（2002） [A fast and elitist multiobjective genetic algorithm: NSGA-II](https://web.njit.edu/~horacio/Math451H/download/2002-6-2-DEB-NSGA-II.pdf) | 原始算法论文 | 交代 NSGA-II 的快速非支配排序、精英保留和基于拥挤距离的多样性维护。多代计算给出所设变量、约束和预测器下的近似解集，不能据此保证全局最优。 |
| `mtZitzler2003` | Zitzler（2003） [Performance assessment of multiobjective optimizers: an analysis and review](https://sop.tik.ee.ethz.ch/publicationListFiles/ztlf2003a.pdf) | 原始论文，摘要及方法框架 | 讨论如何评价多目标搜索产生的近似解集和常用质量指标的局限。不同批次的解数量不能单独证明算法优劣，比较需固定问题、评价尺度和计算预算。 |
| `mtMarler2010` | Marler（2010） [The weighted sum method for multi-objective optimization: new insights](https://doi.org/10.1007/s00158-009-0460-7) | 作者公开摘要及原文摘录 | 权重的实际含义取决于目标函数的取值和缩放。用于说明偏好排序需要披露归一化基准与权重。对固定候选集的加权排序和直接以加权和代替多目标求解须作区别。 |
| `mtRousseeuw1987` | Rousseeuw（1987） [Silhouettes: A graphical aid to the interpretation and validation of cluster analysis](https://doi.org/10.1016/0377-0427(87)90125-7) | 原始论文摘要与图示定义 | 轮廓系数比较样本所在簇的紧密性及其与相邻簇的分离程度。可辅助选择分组数，不能据此直接确定某个方案可建造或更受设计师认可。 |
| `mtRobinson2019` | Robinson（2019） [Applying Desirability Functions To Preference Modelling In Low-Energy Building Design Optimization](https://publications.ibpsa.org/conference/paper/?id=bs2019_210998) | 会议原文摘要 | 用各性能目标的满意度函数在寻优之前纳入多方偏好，与生成候选后再排序形成对照。论文应指出自身偏好在搜索的哪一阶段起作用。 |
| `mtHan2023` | Han（2023） [An interactive multi-criteria decision-making method for building performance design](https://doi.org/10.1016/j.enbuild.2023.112793) | 期刊摘要及研究要点 | 敏感性分析和层次分析法结合，为建筑师提供基于当前方案与预期目标的交互修改建议。案例为中国办公建筑，该案例报告的提效幅度不能直接移用于本研究。 |
| `mtHartigan1979` | Hartigan（1979） [Algorithm AS 136: A K-means clustering algorithm](https://www.stat.cmu.edu/~rnugent/PCMI2016/papers/HartiganKMeans.pdf) | 算法原文，描述与目的 | K-means 按簇内平方和聚类。设计空间的单位、标准化方案及聚类变量都会影响结果。簇中心可能不满足离散构造约束，说明设计策略时宜从已有可行方案中选择代表。 |

## 语言模型与人机协同

| 引文键 | 文献与来源 | 核对依据 | 可支持的论述及适用界限 |
|---|---|---|---|
| `mtJiang2024EPlus` | Jiang（2024） [EPlus-LLM: A large language model-based computing platform for automated building energy modeling](https://doi.org/10.1016/j.apenergy.2024.123431) | 期刊摘要及方法摘录 | EPlus-LLM 将建筑、使用与设备描述转换为可运行的模型并调用 EnergyPlus。可用于区分建模环节的语言转换与优化完成后的偏好表达。性能计算依赖仿真引擎。 |
| `mtLi2025MCP` | Li（2025） [EnergyPlus-MCP: A model-context-protocol server for AI-driven building energy modeling](https://eta.lbl.gov/publications/energyplus-mcp-model-context) | 论文摘要及实验室记录 | EnergyPlus-MCP 将模型编辑、检查和执行等工具开放给对话界面，提供多区域改造示例。工具调用与纯语言回答的证据来源不同。本研究的平台不能据此宣称已经自动调用物理仿真。 |
| `mtZhou2025Scope` | Zhou（2025） [L-SCOPE: An LLM-Assisted Interactive Platform for Efficient Building Design Optimization](https://isasbec.abc2.net/index.php/sasbe/article/view/2554) | 会议论文摘要及作者信息 | L-SCOPE 把语言交互、信息增益引导的参数分析与用户触发的执行衔接起来。可用于梳理语言模型介入建筑优化的不同位置，单一案例不足以证明设计师普遍受益。 |
| `mtLawless2024` | Lawless（2024） [“I Want It That Way”: Enabling Interactive Decision Support Using Large Language Models and Constraint Programming](https://research.rug.nl/en/publications/i-want-it-that-way-enabling-interactive-decision-support-using-la/) | 发表版机构库条目及作者预印本摘要 | 在会议日程任务中将语言模型与约束规划结合，以日记研究、量化测试和原型用户研究检查偏好引导过程。为对话澄清与可计算约束分工提供方法先例，建筑方案须另行验证。 |
| `mtJovine2026` | Jovine（2026） [LISTEN to Your Preferences: An LLM Framework for Multi-Objective Selection](https://ijcai.org/proceedings/2026/403) | 会议原文，摘要及算法说明 | LISTEN 从自然语言推断多目标偏好，对比参数化效用更新和候选分组比较，以机票、购物及排考任务检验选择一致性。它允许模型迭代观察候选，与本研究中只生成可审核规则的方式不同。 |
| `mtKaya2026` | Kaya（2026） [Can Large Language Models Support Early-Stage Building Envelope Decisions? Comparing LLM Predictions with Building Performance Simulation Results](https://www.mdpi.com/2673-8945/6/4/237) | 期刊原文，摘要与试验设计 | 以土耳其伊兹密尔一栋教育建筑为例，比较玻璃、窗墙比和外遮阳调整后的语言模型判断与 EnergyPlus 结果。模型对热负荷变化方向与数值大小的表现不同，复合得热与传热效应易被误判。支持让物理计算承担定量判断，不能推断本研究偏好模块的实际效用。 |
