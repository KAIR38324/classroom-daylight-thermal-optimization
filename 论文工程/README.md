# 建筑学专业学位论文前两章 · 本机工程

题名为《面向光热性能权衡的中小学教室优化设计研究——以河南省寒冷地区为例》。本工程排印匿名中文封面、目录、图表清单、第一章、第二章及实际引用的文献。原始 Word、思维导图和旧大纲没有参与自动覆盖。

[打开固定 PDF](../面向光热性能权衡的中小学教室优化设计研究_前两章.pdf)　[修订大纲](../修订大纲与调整说明.md)　[看图和数据](图纸/插图索引.html)　[检索文献](../研究档案/文献/文献索引.html)　[内部核查清单](../全文盲审风险与修改建议清单.md)

## 重新编译

从仓库首次下载后，先在仓库根目录执行 `python -B restore_template.py` 恢复三个上游依赖。可用 `--from-dir` 指定本地模板目录。已有相同版本的电脑可直接离线编译。

[main.tex](main.tex) 是唯一入口。在本机用 PowerShell 切换到本目录，执行下列命令即可离线生成固定文件。当前 Windows 环境已具备所需程序。

```powershell
python -B build.py
```

[编译脚本](build.py) 在临时文件夹内运行 XeLaTeX、BibTeX 和两轮 XeLaTeX，需要时再加一轮。它先检查日志、交叉引用及文献键，再用本机的 PyMuPDF 核对章数、文献编号、附件、批注和失效内链。通过后才替换上一级目录的固定 PDF。若阅读器以独占方式打开旧文件，关闭该文件后再编译。不要把工程中的中间文件作为送审附件。

- 仅检查改稿是否编得过，执行 `python -B build.py --check`。这会保留原 PDF。
- 正文或引用变动后，采用下列顺序同步更新正式输出、检查记录和本地文献索引。索引生成器按当前论文的章节文件和六组文献库读取信息。后来增删章节、参考文献或图名时，应同时检查相应脚本的输入范围。

```powershell
python -B build.py --record
if ($LASTEXITCODE -ne 0) { throw "编译未通过" }
python -B ../研究档案/文献/生成索引.py
```

固定输出仅一份。正文及插图的源文件均为 UTF-8。需要在其他电脑复编时，请一并复制工程和同级的研究档案。普通编译只依赖本地 TeX 与 Python 标准库。安装 PyMuPDF 后会自动启用成品检查。本机验证环境为 Windows、TeX Live 2025、XeLaTeX、BibTeX 和 Python 3.13。可选工具版本见 [requirements.txt](requirements.txt)。换机后如需补齐这些工具，可在独立 Python 环境运行 `python -m pip install -r requirements.txt`。该命令不安装 TeX 或系统字体。正文中文字体沿用模板，图内中文优先使用微软雅黑，缺失时回退到黑体。换字体或 TeX 版本后须再看分页。

## 改稿位置

| 需要改动的内容 | 相应文件 |
|---|---|
| 题名、属性、表格列型和图号命令 | [setup.tex](setup.tex)，题名同时在[封面](front/title.tex)及 [build.py](build.py) 的目标文件名中出现 |
| 第一章主体 | [背景](chapters/intro-background.tex)、[教室环境研究](chapters/intro-environment.tex)、[优化、预测、语言与评述](chapters/intro-methods.tex)、[创新点及研究设计](chapters/intro-project.tex) |
| 第二章主体 | [空间原型](chapters/theory-space.tex)、[性能指标](chapters/theory-measures.tex)、[预测理论](chapters/theory-models.tex)、[偏好与决策](chapters/theory-decision.tex)、[建筑解释](chapters/theory-design.tex) |
| 论文所引文献 | [references.bib](references.bib)。增补条目时，保留唯一引用键，在[文献档案](../研究档案/检索与证据核对.md)对应的源组同时登记出处和可用范围 |
| 图纸、插图与算例 | [图纸目录](图纸/插图索引.html)逐项链接 SVG、DXF、TikZ、计算脚本和相应 CSV。正文由 `figures` 下的 TikZ 源绘制 |

工程直接使用 [tuxify/zzuthesis](https://github.com/tuxify/zzuthesis) 的硕士模式。保留 [zzuthesis.cls](https://github.com/tuxify/zzuthesis/blob/7565f04df6ee5c935021b2d91582c60b5a2d5064/zzuthesis.cls)、[docutils.sty](https://github.com/tuxify/zzuthesis/blob/7565f04df6ee5c935021b2d91582c60b5a2d5064/docutils.sty) 和 [zzubib.bst](https://github.com/tuxify/zzuthesis/blob/7565f04df6ee5c935021b2d91582c60b5a2d5064/zzubib.bst) 的上游原件。匿名封面调用原模板，隐藏身份字段和校名图样。版本、适配和待核实事项见[模板与送审依据](../研究档案/规范/模板与送审依据.md)。目前的检查脚本针对这份两章节选，扩展到整本学位论文时，应将封面、章数、图表和文献的检查范围一起更新。

## 图纸和数据复算

PDF 中图和文字均保留矢量信息。工程图以毫米为单位，图 2.1 平面、图 2.2 立面与图 2.4 剖面在原幅按 1∶100 绘制。图 2.14 两幅直射范围平面为 1∶150，局部为 1∶40。打印时按实际大小，浏览器缩放或适配纸张后请依标注与比例尺读图。图 1.3、图 1.6 是文献分析示意，不能量取工程尺寸。

六张 CAD 图保留分层 DXF 与原生 SVG。其余 SVG 由相同的 TikZ 源直接导出，字形转成路径以便异机阅读。要改其中的文字，请改绘图脚本或图中的 TeX。直接修改导出的 SVG、DXF 不会反向更新论文。若直接修改了 TikZ，先把修改回写相应脚本或另存，避免再生成时丢失。

| 图源 | 内容与输入 |
|---|---|
| [architecture.py](scripts/architecture.py)、[cadplates.py](scripts/cadplates.py) | 轴测、40 座定位和工程平立剖。几何设定同时关系到桌面和剖面算例 |
| [envelope.py](scripts/envelope.py)、[intro.py](scripts/intro.py) | 两站气象、太阳位置、窗墙比换算、走廊类型、研究框架与设计意见 |
| [litcad.py](scripts/litcad.py)、[litplots.py](scripts/litplots.py) | 综述的测量图、构件剖面、热中性温度、方案取舍、输入范围和模型比较。数字出处分别见图注与[补核记录](../研究档案/文献/supplement.md) |
| [measures.py](scripts/measures.py)、[choices.py](scripts/choices.py) | 照度、热感觉、视向、输入采样、窗洞上移与偏好表达。均为理论例题 |
| [technical.py](scripts/technical.py) | 代理模型与非支配排序。高斯过程使用合成点，排序用四个假设方案 |
| [beam.py](scripts/beam.py) | 按窗洞、挑板与每张课桌的位置求交，校核座位与剖面，写出四张直射分析表及对应 CAD 图 |
| [ink.py](scripts/ink.py)、[palette.tex](figures/palette.tex) | 共用的矢量图元、字体和颜色定义 |

**只复算现有表格中的数字**　运行 `python -B scripts/recheck.py`。脚本含 NumPy 独立矩阵计算。不要使用会关闭断言的 Python 优化模式。

**核验全部插图能否重建**　运行 `python -B ../研究档案/编译/图源复建检查.py`。此项在系统临时目录中重绘，逐项核对 TeX、CSV 和图录，校验 SVG 画幅与节点数，以及 DXF 图层、单位、图元和文件完整性。保留当前工程不变。

**确实需要更新源图时**　只运行改动涉及的脚本。若改变教室几何，请同步更新各脚本共用的尺寸及正文例题，再按下列顺序重绘全套。命令会覆盖相应图源和算例表。最后执行本页的编译命令。

```powershell
foreach ($name in @('architecture','envelope','intro','measures','choices','technical','litplots','cadplates','litcad','beam','recheck','export_svg')) {
    python -B "scripts/$name.py"
    if ($LASTEXITCODE -ne 0) { throw "请检查 $name" }
}
```

[export_svg.py](scripts/export_svg.py) 只覆盖非 CAD 图的 SVG 和图录，保留六幅原生矢量工程图。气象图直接读 [climate.csv](data/climate.csv)。[sources.csv](data/sources.csv) 列明郑州、安阳站 EPW 下载位置与原文件校验值。要重新汇总，可将两站 EPW 所在文件夹作为参数交给 [climate.py](scripts/climate.py)，也可显式执行 `python -B scripts/climate.py --download` 从公开源获取两站文件。来源变化时先比对另存的 `_new.csv`。普通编译和插图复建均无须联网。

以上操作复现的是本次两章中的插图、例题和版面。原始训练样本、学校调查原表和平台运行记录未被当作本工程的生成数据。核对后续章节须另据原研究档案进行。
