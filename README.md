# 面向光热性能权衡的中小学教室优化设计研究

**以河南省寒冷地区为例** · 建筑学专业学位论文第一、二章及配套计算设计工程

[阅读合并 PDF](./面向光热性能权衡的中小学教室优化设计研究_前两章.pdf) · [下载 PDF](https://github.com/KAIR38324/classroom-daylight-thermal-optimization/raw/refs/heads/main/%E9%9D%A2%E5%90%91%E5%85%89%E7%83%AD%E6%80%A7%E8%83%BD%E6%9D%83%E8%A1%A1%E7%9A%84%E4%B8%AD%E5%B0%8F%E5%AD%A6%E6%95%99%E5%AE%A4%E4%BC%98%E5%8C%96%E8%AE%BE%E8%AE%A1%E7%A0%94%E7%A9%B6_%E5%89%8D%E4%B8%A4%E7%AB%A0.pdf) · [修订大纲](./修订大纲与调整说明.md) · [工程说明](./论文工程/README.md) · [文献核对](./研究档案/检索与证据核对.md) · [许可范围](./NOTICE.md)

一间教室的南窗和水平挑板一起抬高 300 mm，冬至正午受晒的课桌仍有 8 张。近窗的 C 桌却从整张桌面受晒变为不足一半，全室桌面受晒总面积从 1.562 ㎡ 增至 1.668 ㎡。这些变化来自一个 40 座普通教室的几何算例。读者可以逐桌核对窗洞、课桌和投影边界的位置。

![同一间普通教室在两种窗位下的直射光带及桌面受晒面积](论文工程/图纸/beam.svg)

[分层 DXF](论文工程/图纸/beam.dxf) · [矢量原图](论文工程/图纸/beam.svg) · [逐桌数据](论文工程/data/beam_desks.csv) · [计算与制图程序](论文工程/scripts/beam.py)

## 阅读路径

项目研究新建中小学教学楼的方案比选。第一章讨论教室性能研究、代理预测和设计偏好，第二章将采光、眩光、热环境指标与教室平面、窗墙剖面及候选排序联系起来。

| 阅读内容 | PDF 页序 | 配套材料 |
|---|---:|---|
| 第一章　绪论 | 6—32 | [研究背景](论文工程/chapters/intro-background.tex) · [研究问题与创新点](论文工程/chapters/intro-project.tex) |
| 其中 1.2　文献研究综述 | 9—27 | [教室设计与环境](论文工程/chapters/intro-environment.tex) · [多目标优化与机器学习](论文工程/chapters/intro-methods.tex) |
| 第二章　教室光热性能与优化设计的理论基础 | 33—64 | [空间原型](论文工程/chapters/theory-space.tex) · [评价指标](论文工程/chapters/theory-measures.tex) · [分项预测](论文工程/chapters/theory-models.tex) |
| 其中 2.4、2.5　设计偏好和建筑解释 | 53—64 | [偏好与排序](论文工程/chapters/theory-decision.tex) · [窗洞与课桌算例](论文工程/chapters/theory-design.tex) |
| 参考文献 | 65—73 | [已引 129 项](论文工程/references.bib) · [142 项题录与证据](研究档案/文献/引文与证据.csv) |

![教室轴测图及三个座位的观察方向](论文工程/图纸/room.svg)

全稿共 73 页，含 25 幅矢量图、12 张表和 30 个编号公式。6 幅图另有可分层编辑的 CAD 文件。下载后，用浏览器打开本地的[插图索引](论文工程/图纸/插图索引.html)或[文献索引](研究档案/文献/文献索引.html)即可查看图源、数据，或按语种、题名与小节检索。

## 复现与校核

建议使用 Python 3.13 并安装带中文支持的 TeX Live。本项目在 Windows、Python 3.13 和 TeX Live 2025 上核验。以下命令从仓库根目录运行。

```sh
python -B restore_template.py
python -B 论文工程/build.py --check
```

第一条命令按[固定提交](https://github.com/tuxify/zzuthesis/tree/7565f04df6ee5c935021b2d91582c60b5a2d5064)恢复三份原始模板依赖并核对 SHA-256。也可以用 `--from-dir` 指向本地同版本的模板目录。已有文件与记录不一致时，程序会停止并保留本机文件。

第二条命令在临时目录试编译，保留已发布的 PDF。要生成自己的版本，先保存需要保留的文件，再运行 `python -B 论文工程/build.py --record`，输出路径为根目录中的同名 PDF。

安装可选 Python 依赖后，还可分别核算示例、重绘图纸及检查仓库所附的 PDF。

```sh
python -m pip install -r 论文工程/requirements.txt
python -B 论文工程/scripts/recheck.py
python -B 研究档案/编译/图源复建检查.py
python -B 研究档案/编译/成稿检查.py
```

[成稿核查记录](研究档案/编译/成稿核查.md)列出文件指纹、引文、图纸比例和核验范围。两章中的算例用于说明设计判断与计算方法。仓库未包含后续章节的完整训练数据、模型权重、实校记录或第三方论文全文。[后续合稿核查清单](全文盲审风险与修改建议清单.md)中的待核数字应回到原始记录确认。

## 许可

**原创代码采用 [MIT](LICENSE)。论文、插图、图纸、数据和其他研究资料由各自权利人保留权利。** 具体边界和第三方依赖见[许可与署名](NOTICE.md)。
