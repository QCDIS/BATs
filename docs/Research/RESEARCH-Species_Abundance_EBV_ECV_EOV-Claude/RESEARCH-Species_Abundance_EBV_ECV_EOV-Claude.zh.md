# 物种丰度仍是生物多样性缺失的基本变量

截至 2026 年 12 月 21 日，GEO BON 的物种丰度 EBV 已有明确定义，但仍然是空白：对 EBV 数据门户的实时查询返回 **60 个数据集，没有一个归入"物种丰度（Species abundances）"** ([EBV Data Portal API](https://portal.geobon.org/api/v1/datasets))。个别类群的丰度本身已有较好的测量。欧盟农田鸟类在 **1990 年至 2023 年间下降了 42%** ([EEA](https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe))，SCANS-IV 在 2022 年统计到欧洲大西洋水域约有 **140 万头鲸豚类** ([TiHo](https://www.tiho-hannover.de/en/universitaet/aktuelles-veroeffentlichungen/news/detail/aktuelle-zaehlungen-14-millionen-wale-delfine-und-schweinswale-im-europaeischen-atlantik))。这些数字以指标和调查估算的形式存在，而不是网格化、经空缺填补的 EBV 数据立方体。三个基本变量框架在性质上并不一致。GCOS 为 **55 个 ECV** 设定了数值化的目标（Goal）、突破（Breakthrough）和阈值（Threshold）要求，其中没有一个涵盖动物丰度。GOOS 有 **36 个 EOV**，并于 2026 年末重新发布了生物学规范表，分为理想、期望和最低三个层级。GEO BON 有 **6 个类别和 21 个 EBV 名称**，但没有设定数值化的精度目标。欧洲正在把优先排序转化为实践。EuropaBON 的清单从 **70 个增至 84 个 EBV**。2025 年的一篇空缺分析论文发现，**48 个基于实地数据的 EBV 中有 79%** 的跨国数据覆盖的国家不足 70% ([Santana et al. 2025](https://doi.org/10.1111/conl.13134))。一项欧盟筹备行动（2026–2028 年）目前正在落实一小组 EBV，涉及陆地生境、淡水底栖无脊椎动物、淡水生境、海草、海洋哺乳动物和传粉者 ([INBO](https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo))。这一组与生物多样性遇见数据（Biodiversity Meets Data，BMD）的优先事项高度吻合。由此带来的实际后果是：物种丰度的监测空缺分析必须首先在三种表述需求的方式之间进行转换。本报告提出了具体做法：三层空缺分析方法、随可用数据分级的精度层级、将连通性作为分层的基本变量处理，以及采用 CAPTAIN 式模拟来评估监测的价值。

## 如何阅读本报告

本报告基于 2026 年 12 月 21 日整理的六份研究笔记以及此前一项海洋哺乳动物 EBV 研究。带有行内引用的陈述是经所引来源核实的事实。以 **推论：** 开头的段落或句子是作者基于这些事实的推理。以 **建议：** 开头的段落是新的构想，并非已发布的标准。标有 **（未经核实）** 的条目来自背景知识或搜索摘要，研究笔记无法对照一手来源加以确认；再次使用前请先核对。凡来源之间存在冲突，则同时给出两个数值。

## 主要发现

- 物种丰度 EBV 被定义为"针对某一物种类群的全球范围、在连续的空间和时间单元上预测的个体数量"，该定义至 2026 年 12 月 21 日未变 ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/))。
- EBV 数据门户上没有任何数据集使用"Species abundances"这一 EBV 名称。唯一属于丰度类型的立方体，即西欧夜间鸟类迁徙，被归入群落丰度（Community abundance） ([EBV Data Portal API](https://portal.geobon.org/api/v1/datasets))。
- EuropaBON 在 2023 年指定了 70 个 EBV，到 2024–2026 年增至 84 个。2026 年路线图以鸟类丰度为例，并提议设立欧洲生物多样性观测协调中心（EBOCC） ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530); [Kissling et al. 2026](https://doi.org/10.1038/s44358-026-00140-6))。
- EuropaBON 仅将海洋哺乳动物指定为分布类 EBV（10–50 km，每 3 年或 6 年一次），因此海洋哺乳动物丰度产品将扩展欧洲现有的规范 ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530))。
- GCOS 在 GCOS-244/245（2022 年）下仍使用 55 个 ECV。将其精简为 41 个 ECV 和 174 个量值的调整，要到 2028 年实施计划才生效 ([GCOS ECV Rationalization](https://gcos.wmo.int/node/24967); [van der Wel & Bombelli 2026](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf))。
- GOOS 列有 36 个 EOV，其中 12 个属于生物与生态系统类。12 份 BioEco 规范表中有 11 份已于 2026 年 10 月至 12 月发布；海洋哺乳动物规范表仍是草案（v2.1，2026 年 6 月） ([OceanExpert doclist 168](https://oceanexpert.org/doclist/168))。
- GCOS 的海洋生境 ECV 是四个 BioEco EOV 的并集，浮游生物 ECV 则合并了两个。动物丰度没有对应的 ECV ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。
- 没有任何框架为任何 EBV 或 BioEco EOV 的丰度变量发布 GCOS 式的数值要求。这种缺失本身就是监测空缺方面的主要发现。

## 物种丰度 EBV 已有定义，但仍是空槽

### 在连续时空上预测的计数

GEO BON 将"物种丰度（Species abundances）"归入 **物种种群（Species populations）** 类别，该类别下仅有一个同级变量"物种分布（Species distributions）" ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/))。该类别被定义为"物种种群的分布和丰度的空间与时间变异"。分布 EBV 是出现概率，而丰度 EBV 是 **预测的个体数量**，两者均"针对某一物种类群的全球范围、在连续的空间和时间单元上" ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/))。与之最接近的相关变量位于另一类别："群落丰度（Community abundance）"，定义为"生态集合中生物的丰度"（群落组成）。较早的 EBV netCDF 文档仍沿用已被取代的名称"种群丰度（Population abundance）" ([EBV Portal how-to](https://portal.geobon.org/downloads/pdf/how_to_ebv-portal.pdf))。

其可操作的形式源自 Jetz et al. (2019)。他们将物种种群 EBV 定义为"其分辨率经调整以反映可用证据和可接受的不确定性水平"的时间–空间–物种立方体，并指出分布"比丰度更容易处理" ([Jetz et al. 2019](https://doi.org/10.1038/s41559-019-0826-1))。GEO BON 的标准容器是 EBVCube netCDF。它有四个维度（经度、纬度、时间、实体），以及情景、指标和立方体的层级结构，由 R 包 ebvcube 读写 ([ebvcube manual](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html))。

2026 年 12 月 21 日的门户查询使这一空缺变得具体。在 60 个数据集中，有 11 个属于物种种群类别，且全部被标为"物种分布"或"其他"。例子包括哺乳动物的生境可用性、《栖息地指令》和《鸟类指令》物种的分布、EBBA 农田鸟类分布，以及基于 GBIF 出现记录立方体构建的两个 10 km 出现指标原型 ([EBV Data Portal API](https://portal.geobon.org/api/v1/datasets))。

**推论：** 在 Jetz et al. (2019) 发表七年之后，所有已发布的物种种群立方体仍基于分布、生境或出现记录。一个 ebv_class 为"Species populations"、ebv_name 为"Species abundances"、以物种为实体的模型化丰度立方体将是同类中的首例，无论针对海洋哺乳动物还是任何其他类群。

### 从 2013 年 Pereira 到 2026 年欧洲骨干体系的脉络

这一概念始于 Pereira et al. (2013)，他们仿照气候变量提出了 EBV ([Pereira et al. 2013](https://doi.org/10.1126/science.1229931))。Schmeller et al. (2017) 给出了 EBV 的可操作定义，GEO BON 的 EBV 图即改编自该文 ([Schmeller et al. 2017](https://doi.org/10.1007/s10531-017-1386-9))。Navarro et al. (2017) 构建了全球协调的框架 ([Navarro et al. 2017](https://doi.org/10.1016/j.cosust.2018.02.005))。Kissling et al. (2018) 阐述了从原始数据到分布和丰度 EBV 的多步工作流程。他们指出丰度数据大多是机会性计数或标准化的种群时间序列 ([Kissling et al. 2018](https://doi.org/10.1111/brv.12359))。Fernández et al. (2020) 描述了如何通过建模将原位数据与遥感数据整合为 EBV ([Fernández et al. 2020](https://doi.org/10.1007/978-3-030-33157-3_18))。Kissling et al. (2026) 提议以 84 个 EBV 作为欧洲监测的骨干，并以"鸟类丰度"为例 ([UvA news](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system))。

**推论：** 按 Schmeller et al. (2017) 的理解，丰度 EBV 是介于原始观测与指标之间的、经过建模并填补空缺的层。地球生命力指数（LPI）、常见鸟类指数和草地蝴蝶指数是由丰度 EBV 或其前身派生而来的，它们本身并不是 EBV。

### 数据产品：丰度时间序列很多，丰度表面很少

若干产品已经符合"在连续单元上建模"的形式，但没有一个被打包为 EBV 立方体。**eBird Status and Trends** 估算全球鸟类的逐周相对丰度。数据版本 2023 于 2025 年发布（doi:10.2173/WZTW8903），而趋势产品仍停留在预测年份 2022，康奈尔大学不鼓励跨版本比较状态（Status）产品 ([eBird](https://science.ebird.org/es/status-and-trends/data-access/ebird-status-data-version-2023); [ebirdst vignette](https://search.r-project.org/CRAN/packages/ebirdst/vignettes/trends.html))。**EMODnet Biology** 将连续浮游生物记录器（CPR）的桡足类丰度转换为网格化的平均丰度图层 ([EMODnet](https://emodnet.ec.europa.eu/en/use-case/operational-zooplankton-data-service-long-term-monitoring-programme))。**SCANS-IV** 的密度表面模型给出了欧洲大西洋鲸豚类的空间密度 ([Gilles et al. 2025](https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022))。

其他大多数来源提供的是丰度 **时间序列**，它们是 EBV 或指标的输入。LPI 报告称，受监测的脊椎动物种群平均下降 **73%（1970–2020 年）** ([WWF](https://www.worldwildlife.org/news/press-releases/wildlife-population-sizes-decline-73-on-average-but-tiger-elephant-turtle-and-tuna-recoveries-offer-hope/))。Our World in Data 强调，约一半种群出现下降，另一半保持稳定或增长 ([OWID](https://ourworldindata.org/2024-living-planet-index))。OWID 一个题为"2026 LPI update"的页面同样报告 73%，而是否存在新的《地球生命力报告 2026》则 **（未经核实）** ([OWID 2026](https://ourworldindata.org/2026-lpi-update))。**BioTIME 2.0** 收录了来自 708 项研究的 11,989,233 条记录，涵盖 56,400 个分类单元 ([Dornelas et al. 2025](https://researchonline.jcu.edu.au/94569/1/94569.pdf))。**RAM Legacy** v4.66（2024 年 11 月，CC BY 4.0）汇编了鱼类种群评估 ([Zenodo](https://zenodo.org/records/14043031))。B-Cubed **出现记录立方体** 按分类单元、网格单元和时间汇总 GBIF 记录。它们省略了空单元，因此无法推断缺失（不出现） ([B3 cube spec](https://labs.gbif.org/~mblissett/b3-spec.html))。

**推论：** 支持丰度 EBV 的证据分为三个层级。第一级是基于设计的绝对估算（SCANS、海豹计数、种群评估）。第二级是来自结构化或半结构化公民科学的模型化相对丰度（eBird、蝴蝶监测）。第三级是机会性出现记录立方体，只能给出占有率或相对强度。只有前两个层级能在严格意义上给出定义所要求的"预测计数"。

### 模型必须把真实丰度与观测过程区分开来

丰度 EBV 需要能将生态状态与探测和努力量分离的模型。对于结构化计数，这类模型包括 N-mixture 模型 ([Royle 2004](https://doi.org/10.1111/j.0006-341X.2004.00142.x)，DOI 未重新核实)、结合密度表面模型的距离抽样 ([Miller et al. 2013](https://doi.org/10.1111/2041-210X.12105)，DOI 未重新核实)以及空间标记重捕。**整合式 SDM** 以点过程模型作为统一框架，整合结构化和机会性数据 ([Isaac et al. 2020](https://doi.org/10.1016/j.tree.2019.08.006))。诸如 HMSC 之类的联合 SDM 可以对整个群落的计数进行建模 ([Ovaskainen et al. 2017](https://doi.org/10.1111/ele.12757)，DOI 未重新核实)。欧洲的鸟类和蝴蝶指数采用 TRIM 对数线性泊松模型和区域 GAM，并通过几何平均数合并为多物种指标 ([Gregory et al. 2005](https://doi.org/10.1098/rstb.2004.1602); [Schmucki et al. 2016](https://doi.org/10.1111/1365-2664.12561); 两个 DOI 均未重新核实)。

这些汇总指标在统计上存在争议。Leung et al. (2020) 发现，约 1% 出现极端下降的种群驱动了全球 LPI 均值，而约 98.6% 的种群没有显示均值趋势 ([Leung et al. 2020](https://doi.org/10.1038/s41586-020-2920-6))。Buschke et al. (2021) 表明，随机波动会使 LPI 的空缺填补步骤产生偏差。作者的博客将下降幅度被夸大的程度估计为约 9.6%，同时仍称 LPI 为公认的全球标准 ([Buschke et al. 2021](https://link.springer.com/article/10.1038/s41559-021-01494-0); [blog](https://communities.springernature.com/posts/accounting-for-random-population-fluctuations-in-the-living-planet-index))。

**推论：** 密度表面模型、空间标记重捕和空间 N-mixture 模型产生绝对密度表面，直接符合 EBV 的定义。整合式 SDM 给出的是强度，只有当至少一个数据集已校准到绝对计数时，该强度才是绝对的。TRIM 和 LPI 类指数给出的是不含空间表面的相对时间序列，因此它们是指标的输入，而非 EBV 立方体。

### 不确定性存在于指标之中，而非专用字段

EBVCube 元数据 **没有专用的不确定性槽位**。生产者将不确定性作为额外的指标添加，ebvcube 则即时计算标准差 ([ebvcube manual](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html))。GEO BON 的 EML-EBV 规范描述了输入数据在空间、时间和分类维度上的不确定性，例如坐标不精确，但没有设定目标精度 ([EML-EBV profile](https://geobon.org/terms/eml-ebv-profile.html))。政策评估对不确定性的使用更为明确。当置信区间跨越评估阈值时，OSPAR 的海豹指标 M-3 可以被判定为"不确定（inconclusive）" ([OSPAR M-3](https://oap.ospar.org/media/filer_public/dd/59/dd59c79f-437e-44d6-b7a0-840fb38ff1f6/p00847_m3_seal_abundance_qsr23.pdf))。B-Cubed 和 INBO 为基于立方体的指标提出了稳健性度量和自助法置信区间 ([INBO](https://www.vlaanderen.be/inbo/publicaties/design-of-data-and-indicator-robustness-measures))。覆盖空缺是另一个来源：SCANS-IV 的总数只是最小值，因为苏格兰以西水域未被调查 ([TiHo](https://www.tiho-hannover.de/en/universitaet/aktuelles-veroeffentlichungen/news/detail/aktuelle-zaehlungen-14-millionen-wale-delfine-und-schweinswale-im-europaeischen-atlantik))。

**建议：** 丰度 EBV 立方体应包含 abundance_mean、abundance_sd、abundance_q025 和 abundance_q975 等指标。它还可以选择性地增加 detection_corrected 标记和 data_support 指标（每个单元的调查次数或有效样本量），并利用情景来表示不同的模型结构。不确定性应通过对后验抽样重采样或自助法从 EBV 传递到指标，而不是代入均值。

### 类群示例：指标已成熟，尚无立方体

| 类群 | 主要丰度产品 | 最新引用的头条数据 | 形式 | 与 EBV 立方体的距离 |
|---|---|---|---|---|
| 鸟类 | PECBMS / EU Common Bird Index；eBird Status and Trends；雷达迁徙立方体 | 168 种欧盟常见鸟类 −15%，农田鸟类 −42%，森林鸟类 −4.5%（1990–2023 年） ([EEA](https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe)) | 指数时间序列；逐周相对丰度栅格 | eBird 较接近（网格化、模型化）；指数处于指标层面 |
| 蝴蝶 | eBMS / EU Grassland Butterfly Index | −50%（1991–2023 年）和 −47%（1991–2024 年），22 个国家，17 个物种 ([Zenodo 17174718](https://zenodo.org/records/17174718); [Zenodo 18414228](https://zenodo.org/records/18414228)) | 多物种指数 | 处于指标层面；样点计数可输入空间模型 |
| 鱼类 | RAM Legacy 种群评估；ICES DATRAS 拖网调查（网址未经核实） | RAM Legacy v4.66，CC BY 4.0 ([Zenodo](https://zenodo.org/records/14043031)) | 种群层面的生物量和丰度序列 | 以种群为单位，而非网格 |
| 海洋哺乳动物（鲸豚类） | SCANS-IV 基于设计的调查和密度表面模型 | 约 140 万头鲸豚类，约 409,000 头港湾鼠海豚（2022 年） ([TiHo](https://www.tiho-hannover.de/en/universitaet/aktuelles-veroeffentlichungen/news/detail/aktuelle-zaehlungen-14-millionen-wale-delfine-und-schweinswale-im-europaeischen-atlantik)) | 绝对密度表面 | 最接近定义 |
| 海豹 | OSPAR Common Indicator M-3 | 灰海豹总体上升；大北海的斑海豹结果不一；冰岛/北极水域两者均在下降 ([OSPAR QSR 2023](https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/)) | 每个评估单元的上岸点计数和幼崽产量 | 以评估单元为单位，而非网格 |
| 浮游生物 | 通过 DASSH/OBIS 获取的连续浮游生物记录器；EMODnet 网格化桡足类图层 | 约 240 万条出现记录，299 个分类单元 ([OBIS](https://obis.org/dataset/10134dbd-457e-4a97-9a89-b4e9f81482ca)) | 样本丰度和网格化平均值 | 网格化图层较接近 |

鸟类和蝴蝶的序列还表明，头条数据在多大程度上取决于基准年：农田鸟类的下降幅度在连续几版中先后报告为 −36%、−40%，再到 −42% ([EEA](https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe))。**推论：** EBV 元数据必须明确记录基准年。海洋方面的例子（SCANS 密度表面、CPR 网格化图层）是首批海洋物种丰度 EBV 立方体的天然候选。

### 近期的基础设施仍缺少丰度流程

BON in a Box 于 2026 年成为正式发布的平台。其流程将原始数据转化为 EBV 和指标，并且必须开放、由 API 驱动且可审计 ([Gonzalez et al. 2026](https://academic.oup.com/bioscience/article/76/4/345/8424339))。其 SDM 流程为物种栖息地指数提供输入，但研究笔记中未发现丰度流程。BioDT（2022–2025 年）构建了十个原型数字孪生，包括实时鸟类监测 ([PMC12864969](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12864969/))。EuropaBON 的工作流模板涵盖湿地、陆地和迁徙鸟类、商业和洄游鱼类、部分哺乳动物、蝴蝶、媒介生物和害虫的丰度，但不包括海洋哺乳动物 ([Zenodo 10680436](https://zenodo.org/records/10680436))。

## EBV 的优先排序从 21 个全球名称收窄到 6 个欧洲试点

### GEO BON 保持 6 个类别和 21 个名称

GEO BON 页面列出了 6 个类别和 21 个 EBV 名称。该页面未标注日期（版权 2014–2026 年），且部分变量名称不一致，例如图标列表中为"Genetic diversity"，而表格中为"Intraspecific genetic diversity" ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/))。门户 API 还列出了生态系统服务和跨领域类别，因此其结构与网页不同 ([portal API](https://portal.geobon.org/api/v1/ebv))。

| EBV 类别 | EBV 名称（当前页面） |
|---|---|
| 遗传组成 | Intraspecific genetic diversity; Genetic differentiation; Effective population size; Inbreeding |
| 物种种群 | Species distributions; Species abundances |
| 物种性状 | Morphology; Physiology; Phenology; Movement; Reproduction |
| 群落组成 | Community abundance; Taxonomic/phylogenetic diversity; Trait diversity; Interaction diversity |
| 生态系统功能 | Primary productivity; Ecosystem phenology; Ecosystem disturbances |
| 生态系统结构 | Live cover fraction; Ecosystem distribution; Ecosystem Vertical Profile |

未发现 GEO BON 的变更日志。**推论（未经核实）：** 与 2013 年的清单相比，生态系统类 EBV 已被整合为"Ecosystem distribution"和"Live cover fraction"等通用名称，取代了"Habitat structure"和"Ecosystem extent and fragmentation"等名称。对于 EBVCube 元数据，请使用 ebvcube 允许列表中的名称，而不是网页上的名称。

### EuropaBON 指定了 70 个 EBV，随后增至 84 个

EuropaBON 通过一个为期 18 个月的过程得出其清单 ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530))。2021 年 5 月举行的一次有 362 名参与者的利益相关方研讨会和一项快速调查产生了 75 个候选 EBV。内部评审涵盖 243 个候选变量，并将其缩减为 46 个。2022 年 4 月 29 日的一次专家研讨会将清单扩充到 90 多个，第三轮评审又将其削减为 72 个。2022 年 10 月 7 日，欧盟委员会生物多样性知识中心的特设小组（包括 DG ENV、DG MARE、DG AGRI、EEA 和 GBIF）对政策相关性和可行性进行了评分。2022 年 6 月至 12 月撰写的情况说明随后产出了 **"70 个独特、可行、与政策相关且规范充分的 EBV"**：32 个陆地、20 个淡水和 18 个海洋。其中 37 个以物种为重点，33 个以生态系统为重点；46% 需以 10 km² 或更细的尺度建模；鸟类是代表最多的类群（n=9）。

后来的成果给出 **84 个 EBV**。它们是 EuropaBON GitHub 总清单（最后编辑于 2024 年 4 月 30 日）、Santana et al. (2025) 以及 2026 年路线图 ([EBV-Descriptions wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki); [Santana et al. 2025](https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf))。**推论：** 最合理的解释是，D4.1 之后的公开评审和规范制定工作使清单从 70 个增至 84 个。没有来源说明原因，而且 D4.1 自身的行号编到 73。

与 BMD 最相关的 D4.1 条目列于下表 ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530))。

| D4.1 行 | EuropaBON EBV | 空间分辨率 | 时间分辨率 | 政策标签 |
|---|---|---|---|---|
| 26 | 海洋哺乳动物的物种分布（有/无或出现概率） | 10×10 至 50×50 km | 每 3 年或 6 年 | MSFD D1 |
| 28 | 海洋底栖无脊椎动物的物种分布 | 10×10 至 50×50 km | 季节至年度 | MSFD D6 和 D1 |
| 34 | 海洋海草生境的生态系统分布 | 10×10 m 至 300×300 m | 每 3 年或 6 年 | MSFD D1 和 D6 |
| 12 | 淡水底栖无脊椎动物的生态质量比 | 河流集水区 | 每 2–3 年 | WFD |
| 16 | 淡水 EUNIS 生境的生态系统分布 | 100 m 至 1 km | 每年 | WFD、《栖息地指令》 |
| 67 | EUNIS 生境（陆地）的连通性 | 连通性指数 | 每年 | 生物多样性战略 |

84 个 EBV 的清单还包括"软底底栖大型无脊椎动物群落的功能群群落丰度"、"河流连通性——自由流动的河流"和"高度洄游海洋哺乳动物的迁徙物候" ([EBV-Descriptions wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki))。一篇相关的用户需求论文参考了 300 多名利益相关方，并建议设立一个欧洲协调中心 ([Moersberger et al. 2024](https://doi.org/10.1111/conl.13038))。

### 2025 年空缺分析论文与 2026 年瓶颈论文

Santana et al. (2025) 评估了 84 个 EBV 中需要原位、基于实地数据的 **48 个**，覆盖 47 个国家 ([Santana et al. 2025](https://doi.org/10.1111/conl.13134))。其六类空缺为：

- G1 整合（谁？）
- G2 采样协议（如何？）
- G3 实体（什么？）
- G4 空间采样（何处？）
- G5 时间采样（何时？），要求有 2012 年之前的基线、2021 年仍在进行采样、两年或以上的时间序列，以及频率不低于 EBV 所需的分辨率
- G6 可获取性

他们采用改编自 Kissling et al. (2018) 的十项标准，并按"一票否决"规则对这些空缺打分。**48 个 EBV 中有 11 个** 的数据没有跨国整合。对于 **79%** 的 EBV，整合覆盖的国家不足 70%。最大的空缺出现在空间和时间采样设计方面。海洋数据的整合主要停留在区域海层面。鸟类、蝴蝶以及由 WFD 监测提供数据的 EBV，其数据最为完整 ([Santana et al. 2025](https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf))。该论文自身对沿海国家的数量前后不一（正文为 32 个，图注为 22 个）。

Morán-Ordóñez 等人在 2026 年末的一项后续研究，对照 84 个 EBV 评估了 17 个协调一致的欧洲监测计划 ([JRC147547](https://publications.jrc.ec.europa.eu/repository/handle/JRC147547))。该研究发现了四个瓶颈：

- 监测产出与 EBV 定义不一致
- 分类、空间和时间覆盖不足
- 开放获取有限
- 工作流自动化不完整

研究指出，零散的监测和不一致的协议制约了海洋 EBV。

### 2026 年路线图与 EBOCC 筹备行动

Kissling et al. (2026) 提议设立 EBOCC，以协调工作流程、统一方法，并使监测与《2030 年生物多样性战略》、《自然恢复条例》（NRR）、《鸟类指令》、《栖息地指令》、《水框架指令》和《海洋战略框架指令》以及 GBF 保持一致 ([UvA news](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system))。各来源对发表日期的说法不一：Knowledge4Policy 给出 2026 年 2 月 24 日，而 JRC 的记录为 2026 年 5 月 6 日 ([Knowledge4Policy](https://knowledge4policy.ec.europa.eu/node/84746_ga); [JRC143533](https://publications.jrc.ec.europa.eu/repository/handle/JRC143533))。**EBOCC 筹备行动**（合同 EC-ENV/2025/OP/0021）自 2026 年 1 月 1 日持续到 2028 年 12 月 31 日。它正在落实"EuropaBON 提出的一小组陆地、淡水和海洋 EBV"：**陆地生境、淡水底栖无脊椎动物、淡水生境、海草生境、海洋哺乳动物和传粉者** ([INBO](https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo))。adelphi 牵头该联盟，成员包括奥地利环境署、OFB、SYKE 和 INBO。该行动还为 NRR 第 10 条的传粉者监测（EU-PoMS）开展能力建设，并旨在减轻成员国的报告负担 ([Umweltbundesamt](https://www.umweltbundesamt.at/en/news260210-eu-biodiversity-observation-coordination-center))。未找到其预算和里程碑。

### BMD 的优先事项与 EBOCC 试点组一致，但缺乏公开来源

BMD 是 Horizon Europe 资助项目 101181294（2025 年 3 月 1 日至 2029 年 2 月 28 日；欧盟出资 727 万欧元；协调方 Naturalis）。它构建单一访问入口、多维数据立方体以及面向各领域的虚拟研究环境（VRE），但其 CORDIS 记录并未提及 EBV ([CORDIS](https://cordis.europa.eu/project/id/101181294))。这些 VRE 在陆地和淡水领域以 eLTER 为基础，在海洋领域以 LifeWatch ERIC 为基础 ([LifeWatch ERIC](https://www.lifewatch.eu/?p=39485))。**未发现任何公开的 BMD 文件列出其五项优先 EBV**，因此为本研究给出的清单无法在外部得到验证。每一项优先事项都与某个 EuropaBON EBV 名称相对应 ([EBV-Descriptions wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki))：

- 陆地生境类型的连通性："Connectivity of terrestrial ecosystem habitat types"
- 海草分布："Ecosystem distribution of marine seagrass habitats"
- 底栖无脊椎动物群落组成：软底大型无脊椎动物群落丰度 EBV 和淡水 EQR EBV
- 淡水生境分布："Ecosystem distribution of freshwater EUNIS habitats"
- 海洋哺乳动物物种丰度：EuropaBON 中仅有"Species distributions of marine mammals"

**推论：** BMD 和 EBOCC 两组几乎一一重合，这表明两者采用了同一套 EuropaBON 优先排序和欧盟委员会的需求。因此，BMD 的成果可以直接为 EBOCC 试点提供输入。与全部 84 个 EBV 相比，两组都更倾向于那些服务于法定义务报告的 EBV（《栖息地指令》第 17 条、WFD 生态质量比、MSFD D1 和 D6、NRR 第 5 条和第 10 条）。

### 政策联系贯穿 GBF 指标和欧盟报告

GBF 监测框架通过第 15/5 号决定（2022 年 12 月）获得通过，并由 **第 16/31 号决定** 作了技术更新，该决定于 2025 年 2 月 27 日通过，并于 2025 年 6 月 3 日重新发布 ([CBD/COP/DEC/16/31](https://www.cbd.int/doc/decisions/cop-16/cop-16-dec-31-en.pdf))。其头条指标包括 A.1 生态系统红色名录、A.2 自然生态系统面积、A.3 红色名录指数、A.4 有效种群规模超过 500 的种群比例、2.1 恢复面积、3.1 保护区和 OECM 覆盖率、5.1 处于可持续水平的鱼类种群、6.1 入侵物种定殖以及 21.1 生物多样性信息。目标 A 的组成指标包括 A.CT.3 **物种栖息地指数**、A.CT.4 生物多样性栖息地指数、A.CT.6 受保护连通指数、A.CT.7 保护区代表性与连通性指数、A.CT.10 **地球生命力指数**以及 A.CT.11 **野生鸟类指数**。补充指标包括 A.CY.14 海底物理损害、A.CY.15 河流破碎化指数、A.CY.16 平均物种丰度以及 A.CY.17 浮游生物生物量和丰度的变化。一份二手幻灯片报告称有 28 个头条指标、54 个组成指标、16 个二元指标和 120 个补充指标 **（未对照决定文本核实）** ([SEEA deck](https://seea.un.org/sites/seea.un.org/files/seea_-_cop-16_outcomes_-_250625_rev.pdf))。GEO BON 向 CBD 提交的材料指出，其提议的指标"是基于 EBV 框架制定的"。该材料将 SHI 描述为衡量"物种栖息地的估计连通性、规模和质量的变化"，并由物种种群 EBV 构建而成 ([GEO BON CBD submission](https://www.cbd.int/doc/c/815b/9afa/941a22fc6c8760acbf3ab6a3/geobon-headline-indicators-en.pdf))。

在欧盟方面，NRR（条例 (EU) 2024/1991）已经生效，根据实施条例 (EU) 2025/912，国家恢复计划草案应于 **2026 年 9 月 1 日** 前提交 ([EUR-Lex 2024/1991](https://eur-lex.europa.eu/eli/reg/2024/1991/oj); [EUR-Lex 2025/912](https://eur-lex.europa.eu/eli/reg_impl/2025/912/oj/eng))。成员国已于 2025 年 7 月 31 日前提交了 2019–2024 年的《栖息地指令》第 17 条报告，EEA 计划在 2027 年发布下一份《自然状况》报告 **（日期来自搜索摘要）** ([Eionet CDR](https://cdr.eionet.europa.eu/help/habitats_art17); [EEA BISE](https://biodiversity.europa.eu/europes-biodiversity/state-of-nature))。EuropaBON 将其海洋 EBV 与 MSFD 描述项 D1 和 D6 挂钩，并将其淡水群落 EBV 与 WFD 生态质量比挂钩 ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530))。由于 EUR-Lex 页面未返回文本，以下条款层面的细节 **（未经核实）**：

- NRR 第 5 条对包括海草在内的海洋生境的恢复目标（2030 年 30%，2040 年 60%，2050 年 90%）
- NRR 第 11 条的农业指标，包括草地蝴蝶指数和常见农田鸟类指数
- MSFD 决定 (EU) 2017/848 的标准 D1C2"种群丰度"

**推论：** 以下对应关系综合了 D4.1 的政策标签、第 16/31 号决定和 GEO BON 的提交材料。除 D4.1 的 MSFD 和 WFD 标签外，它并非已发布的表格。

| BMD / EuropaBON EBV（GEO BON 类别） | 欧盟政策对接点 | GBF 指标 |
|---|---|---|
| 陆地生境类型的连通性（生态系统结构） | 《2030 年生物多样性战略》生态廊道；NRR 第 4 条（未经核实） | A.CT.3 SHI 连通性组成部分；A.CT.6 受保护连通指数；A.CT.7 PARC；目标 3 |
| 海草的生态系统分布（生态系统结构） | NRR 第 5 条（未经核实）；MSFD D1 和 D6；《栖息地指令》附件 I 生境 | A.2 自然生态系统面积；A.1 生态系统红色名录；2.1 恢复面积 |
| 底栖无脊椎动物群落组成（群落组成） | MSFD D6 和 D1；WFD 底栖无脊椎动物 EQR | A.1 和 A.2（状况）；A.CY.14 海底损害 |
| 淡水 EUNIS 生境的生态系统分布（生态系统结构） | WFD；《栖息地指令》附件 I；NRR 第 4 条（未经核实） | A.2；A.1；A.CY.15 河流破碎化指数 |
| 海洋哺乳动物物种丰度（物种种群） | MSFD D1（D1C2 种群丰度，未经核实）；《栖息地指令》第 17 条种群规模；OSPAR M-3 | A.3 红色名录指数；A.CT.10 地球生命力指数；5.CY.5 鲸豚类误捕 |

## GCOS ECV：55 个带数值目标的变量，在 2028 年前处于精简调整中

### 清单及其审查周期

GCOS 认定了 **55 个 ECV**：16 个大气、20 个陆地和 19 个海洋 ([GCOS ECVs](https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables))。GCOS 由 WMO、IOC-UNESCO、UNEP 和 ISC 共同发起。它成立于 1992 年，服务于 UNFCCC 的系统观测议程，并由三个专家组（AOPC、OOPC、TOPC）指导 ([van der Wel & Bombelli 2026](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf))。

| 领域 | 分组 | ECV |
|---|---|---|
| 大气 | 地面 | Precipitation; Surface Pressure; Surface Radiation Budget; Surface Temperature; Surface Water Vapour; Surface Wind Speed and Direction |
| 大气 | 高空 | Earth Radiation Budget; Lightning; Upper-air Temperature; Upper-air Water Vapour; Upper-air Wind Speed and Direction |
| 大气 | 成分 | Aerosols; Carbon Dioxide, Methane and other Greenhouse Gases; Clouds; Ozone; Precursors for Aerosols and Ozone |
| 陆地 | 水圈 | Groundwater; Lakes; River Discharge; Terrestrial Water Storage; Evaporation from Land; Soil Moisture |
| 陆地 | 冰冻圈 | Glaciers; Ice Sheets and Ice Shelves; Permafrost; Snow |
| 陆地 | 生物圈 | Above-ground Biomass; Albedo; Fire; FAPAR; Land Cover; Land Surface Temperature; Leaf Area Index; Soil Carbon |
| 陆地 | 人类圈 | Anthropogenic Greenhouse Gas Emissions; Anthropogenic Water Use |
| 海洋 | 物理 | Ocean Surface Heat Flux; Sea Ice; Sea Level; Sea State; Surface Currents; Sea Surface Salinity; Surface Stress; Sea Surface Temperature; Subsurface Currents; Subsurface Salinity; Subsurface Temperature |
| 海洋 | 生物地球化学 | Inorganic Carbon; Nitrous Oxide; Nutrients; Ocean Colour; Oxygen; Transient Tracers |
| 海洋 | 生物与生态系统 | Marine Habitats; Plankton |

现行的权威清单和要求仍是 GCOS-244（实施计划）和 GCOS-245（ECV 要求），两者均发布于 2022 年。GCOS-245 将生境 ECV 称为"Marine Habitat Properties" ([GCOS Marine Habitats](https://gcos.wmo.int/node/24907))。一个 **ECV 精简** 工作组在 2025 年第二至第三季度发布了清单 v2.0 供公众审查，并在 2025 年第四季度评估了反馈意见。该清单"仅在 2028 年发布新的 GCOS 实施计划时才会生效" ([GCOS ECV Rationalization](https://gcos.wmo.int/node/24967))。2026 年 6 月的 GCOS 幻灯片将这一变化描述为 **从 55 个 ECV 和 177 个产品变为 41 个 ECV 和 174 个量值**：22 个保持不变，19 个通过重新分组而新增，2 个被删除，另有跨领域 ECV ([van der Wel & Bombelli 2026](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf))。哪些生物类 ECV 会保留或被重新分组，未能查到。附有高优先级行动计划的 **2027 年状况报告** 正在编制中，其草案开放审查至 2026 年 11 月 27 日 **（来自搜索摘要）** ([UNFCCC EID 2026 slides](https://unfccc.int/sites/default/files/resource/GCOS_GOOS_EID%202026.pdf))。Martín Míguez et al. (2026) 称 GCOS-245 已于 2025 年更新，并且存在一项题为"update GCOS-245"的指导委员会决定；其中变更的数值未经核对 ([GCOS SC-31 decision](https://gcos.wmo.int/sites/default/files/dec_7.9.1_sc-31_update-gcos245.pdf))。

### 要求是数值化的、与技术无关的且分层的

每个 ECV 被拆分为 **产品**，每个产品在三个层级上有相应要求 ([GCOS Marine Habitats](https://gcos.wmo.int/node/24907))：

- **目标（Goal）**："一个理想要求，超过此要求便无需进一步改进"
- **突破（Breakthrough）**：一个中间水平，"将使目标应用得到显著改善"
- **阈值（Threshold）**："为确保数据有用而必须满足的最低要求"

这些层级涵盖水平和垂直分辨率、时间分辨率、时效性、2σ 的测量不确定性以及每十年的稳定性。这些要求与技术无关 ([GCOS-245 copy](https://oceanrep.geomar.de/id/eprint/57694/1/GCOS-245_2022_GCOS_ECVs_Requirements.pdf)，经由搜索摘要)。WMO OSCAR/Requirements 使其可被机器查询，尽管部分 GCOS 不确定性数值"与 OSCAR 单位不对应"而被留空 ([OSCAR requirement 1066](https://space.oscar.wmo.int/requirements/view/1066))。批评者指出，GCOS 没有区分随机不确定性和系统不确定性，而且 2022 年的某些要求用现有传感器无法满足 ([Buchwitz, ESA CCI](https://www.climate.esa.int/documents/1938/Buchwitz_GCOS-Atmos-breakout_v3.pdf))。ECV 的遴选依据是相关性、可行性和成本效益 ([Bojinski et al. 2014](https://doi.org/10.1175/BAMS-D-13-00047.1)，内容来自背景知识，未经核实)。

### 与生物多样性相关的 ECV 及示例要求

与生物多样性最相关的 ECV 分为三组：

- 陆地生物圈：Land Cover、LAI、FAPAR、Above-ground Biomass、Fire、Albedo、Land Surface Temperature、Soil Carbon
- 陆地水文和冰冻圈
- 海洋：SST、Ocean Colour、Oxygen、Nutrients、Sea Ice，以及两个生物类 ECV，即 **Plankton** 和 **Marine Habitats**

下表数值来自 GCOS 网页摘录，而非 GCOS-245 的 PDF，因此引用前请先核实。

| ECV 产品 | 目标 / 突破 / 阈值 | 来源 |
|---|---|---|
| Above-ground Biomass | 分辨率 10 m / 100 m / 1 km；不确定性 10% / 20% / 30%；稳定性每十年 5% / 10% / 20% | [GCOS AGB](https://gcos.wmo.int/node/24876)；目标值经 [CEOS LPV](https://lpvs.gsfc.nasa.gov/AGB/AGB_Collab.html) 确认 |
| Land Cover 地图 | 分辨率 100–300 m / 300 m–1 km / 大于 1 km；高分辨率产品小于 10 m / 10–30 m / 30–100 m；精度 5% / 15% / 25% | [GCOS Land Cover](https://gcos.wmo.int/node/24881) |
| Ocean Colour 叶绿素 a | 4 km；1 天（目标）至 7 天（阈值）；不确定性 30%；稳定性每十年 3% | [GCOS Ocean Colour](https://gcos.wmo.int/node/24904); [OSCAR 1066](https://space.oscar.wmo.int/requirements/view/1066) |
| Marine Habitats（红树林、海草、大型藻类冠层、硬珊瑚） | 红树林目标 30 m、阈值 50 m；海草目标 30 m、阈值 250 m；珊瑚目标 1 年、阈值 5–10 年；范围和覆盖度的不确定性目标为 10%；数值未明确对应到具体产品 | [GCOS Marine Habitats](https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables/marine-habitats) |

2022 年的数值相较 2016 年有很大变化：地上生物量的目标分辨率从 500 m–1 km 变为 10 m ([GCOS AGB](https://gcos.wmo.int/node/24876))。**推论：** 对于物种丰度工作而言，ECV 大多是 **协变量和驱动因子**，例如 SST、叶绿素、氧气、土地覆盖和火。浮游生物和海洋生境则是例外：它们是生物状态变量，与 EBV 类别中的物种种群和生态系统结构相重叠。

### 清单与空间架构

CEOS/CGMS 气候联合工作组维护着 **ECV 清单（ECV Inventory）**。其首个经过核实的版本可追溯到 2017 年，共有六个版本，CDR 清单由 v6.0 构建 ([CEOS](https://ceos.org/?p=26431))。搜索摘要称，它于 2025 年 12 月变为 CDR 清单并滚动更新，气候数据记录从启动时的 917 条增至 2025 年的 1,304 条 ([Space Agency Response v1.2](https://ceos.org/document_management/Working_Groups/WGClimate/Documents/Space_Agency_Response_GCOS-IP_2024_v1.2_May2026.pdf))。2024 年的空缺分析发现，37 个可由空间观测的 ECV 中有 35 个已有数据记录。2026 年 CEOS/CGMS/GEO 的一份提交材料报告为 42 个中有 40 个，分母有所不同 ([WGClimate gap analysis](https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_ECV-Inventory_Gap_Analysis_Report_V1.0.pdf); [CEOS/CGMS/GEO EID 2026](https://unfccc.int/sites/default/files/resource/CEOS_CGMS_GEO_EID%202026.pdf))。2024 年协调行动计划是对 GCOS-244 的回应 ([WGClimate CAP 2024](https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_CoordinatedActionPlan_2024_v2.pdf))。其底层的 *Architecture for Climate Monitoring from Space*（Dowell et al. 2013）定义了从传感，经基础气候数据记录和 ECV 气候数据记录，直至应用的链条 **（背景知识，未经核实）**。

### Copernicus 和 ESA CCI 提供 ECV 产品

ESA 的气候变化倡议（Climate Change Initiative）为大约 27–28 个 ECV 提供 100 多个数据集（各来源说法不一）。可通过 OpenSearch 和 THREDDS 获取，下一个项目阶段（2026–2029 年）的重点是 ECV 记录之间的一致性 ([ESA CCI](https://climate.esa.int/en/data/); [EGU26-18690](https://meetingorganizer.copernicus.org/EGU26/EGU26-18690.html))。哥白尼气候数据存储（C3S）于 2024 年 9 月 26 日迁移到新的基础设施，致使旧凭证失效 ([ECMWF forum](https://forum.ecmwf.int/t/decommissioning-of-cds-and-ads-on-september-26-2024-final/4877))。cdsapi 0.7.7 随后于 2025 年 9 月 30 日发布 ([CEMS news](https://global-flood.emergency.copernicus.eu/news/219-new-cdsapi-v077-and-advanced-api-packages-for-ewds-users/))。哥白尼海洋服务（CMEMS）工具箱于 2025 年 1 月 8 日发布 2.0.0 版，基于 xarray 和 dask ([Toolbox v2 guide](https://toolbox-docs.marine.copernicus.eu/en/v2.0.0/migration-guide/v2.html))。CMEMS 的海洋水色和生物地球化学产品以及哥白尼陆地监测服务提供了欧洲大部分 ECV 协变量。其在"数据集"一节中的分辨率和许可证信息来自背景知识 **（未经核实）**。

## GOOS EOV：36 个变量以及新近重新发布的 BioEco 规范表

### 按专家组列出的清单

GOOS 列有 **36 个 EOV**：13 个物理、8 个生物地球化学、12 个生物与生态系统（BioEco）和 3 个跨学科 ([GOOS EOVs](https://goosocean.org/what-we-do/framework/essential-ocean-variables/); [Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。EOV 依据影响（气候、业务服务、海洋健康）和可行性遴选，GOOS 指出"大多数 EOV 同时也是基本气候变量"。

| 专家组 | EOV | 试点 EOV |
|---|---|---|
| 物理（13） | Sea state; Ocean surface stress; Sea ice; Sea surface height; Sea surface temperature; Subsurface temperature; Surface currents; Subsurface currents; Sea surface salinity; Subsurface salinity; Ocean surface heat flux; Ocean bottom pressure; Turbulent diapycnal fluxes | Turbulent diapycnal fluxes |
| 生物地球化学（8） | Oxygen; Nutrients; Inorganic carbon; Transient tracers; Particulate matter; Nitrous oxide; Stable carbon isotopes; Dissolved organic carbon | 无 |
| 生物与生态系统（12） | Phytoplankton biomass and diversity; Zooplankton biomass and diversity; Fish abundance and distribution; Sea turtles abundance and distribution; Seabirds abundance and distribution; Marine mammal abundance and distribution; Coral cover and composition; Seagrass cover and composition; Macroalgal canopy cover and composition; Mangrove cover and composition; Microbe biomass and diversity; Benthic invertebrate abundance and distribution | Microbes; Benthic invertebrates |
| 跨学科（3） | Ocean sound; Ocean colour; Marine debris | Marine debris |

海洋底压在 2022 年被认定为成熟 ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。底栖无脊椎动物和微生物于 2018 年首次被确定为新兴 EOV ([Miloslavich et al. 2018](https://pubmed.ncbi.nlm.nih.gov/29623683/))。NERC 词汇服务器的 EXV 集合为每个 BioEco EOV 赋予标识符，例如海洋哺乳动物为 EXV062，底栖无脊椎动物为 EXV068，但似乎落后于 GOOS 清单 ([NVS EXV](https://vocab.nerc.ac.uk/collection/EXV/current/))。

### 规范表在 2026 年转向 GOOS–GCOS 模板

新模板与 GOOS 和 GCOS 的需求保持一致 ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。它涵盖：

- 所支持的现象
- 子变量（核心测量）、辅助变量（背景）和衍生产品
- 观测要求和数据质量指标
- 观测网络、技术和最佳实践
- 数据流和产品

2026 年的规范表还说明了各 EOV 对 CBD、SDG 和 EBV 的贡献，以及它如何与 ECV 和 EBV 整合 ([marine mammal draft v2.1](https://oceanexpert.org/downloadFile/63397))。GOOS 就 BioEco 规范表草案征求意见至 2025 年 8 月 10 日，欧盟 BioEcoOcean 项目协助更新了全部 12 份 ([CORDIS BioEcoOcean](https://cordis.europa.eu/project/id/101136748/reporting)，经由搜索摘要)。

| BioEco EOV 规范表 | 文件 | 发布时间 |
|---|---|---|
| 微生物生物量与多样性 | GOOS-318 | 2026 年 10 月 8 日 |
| 海鸟 | GOOS-319 | 2026 年 10 月 8 日 |
| 海草 | GOOS-322 | 2026 年 10 月 14 日 |
| 红树林 | GOOS-323 | 2026 年 10 月 8 日 |
| 珊瑚 | GOOS-325 | 2026 年 10 月 13 日 |
| 海龟 | GOOS-328 | 2026 年 11 月 10 日 |
| 大型藻类冠层 | GOOS-329 | 2026 年 11 月 11 日 |
| 海洋声音 | GOOS-330 | 2026 年 12 月 8 日 |
| 浮游植物 | GOOS-331 | 2026 年 11 月 23 日 |
| 底栖无脊椎动物 | GOOS-332 | 2026 年 12 月 8 日 |
| 浮游动物 | GOOS-333 | 2026 年 12 月 16 日 |
| 鱼类 | GOOS-334 | 2026 年 12 月 21 日 |
| 海洋哺乳动物 | Document 36266，草案 v2.1 | 草案，最后更新于 2026 年 9 月 29 日 |

来源：[OceanExpert doclist 168](https://oceanexpert.org/doclist/168); [document 36266](https://oceanexpert.org/document/36266)。相比之下，生物地球化学规范表仍是 2017 年 8 月的 v2.0，物理规范表为"v5.2 release – Draft"。

### 成熟度：概念、试点、成熟

Martín Míguez et al. (2026) 定义了三个成熟度层级 ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))：

- **概念（Concept）**：构想已被阐述、研究并经同行评审。
- **试点（Pilot）**：系统要素已经过测试，并为扩大规模做好准备。
- **成熟（Mature）**：这些要素已成为全球系统中持续的组成部分。

其底层的《海洋观测框架》（Framework for Ocean Observing，2012 年）采用九个层级，分为概念（1–3）、试点（4–6）和成熟（7–9）。它分别针对要求、观测以及数据和信息评估成熟度 **（摘自 FOO 文件的搜索摘要）** ([FOO 2012](https://www.jodc.go.jp/jodcweb/info/ioc_doc/INF/211260e.pdf))。BioEcoOcean 则改用技术成熟度术语，目标是推动 BioEco EOV 从概念阶段（TRL 1–3）走向试点和成熟阶段（TRL 5–7）。2016 年的一份专家组文件将浮游动物和珊瑚礁变量评为最适合在全球范围内实施 ([GOOS BioEco 2016](https://www.cbd.int/doc/meetings/mar/mcbom-2016-01/information/mcbom-2016-01-inf-05-en.pdf))。采纳一个 EOV 需要四个步骤：提案、专家组审查、公众审查，以及由 GOOS 指导委员会作出决定（该流程于 2024 年获批）。2026 年的审查建议每五年与 GCOS 同步重新评估 EOV ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。2026 年的海洋哺乳动物规范表没有说明成熟度级别，新规范表中也未找到各 EOV 的成熟度评分。

### 海洋哺乳动物规范表展示了丰度要求如何分层

海洋哺乳动物规范表草案将该 EOV 定义为"在物种层面评估的海洋哺乳动物种群规模和空间分布…" ([draft v2.1](https://oceanexpert.org/downloadFile/63397))。其子变量包括有/无、**含努力量的计数数据**，以及重复个体出现（追踪或重新目击）。其衍生产品包括种群规模和趋势、密度、生境图以及大规模死亡事件。需要探测的现象是 **三个世代内下降 50% 或以上**。

| 层级 | 空间采样 | 频率（有/无） | 频率（含努力量的计数） | 数据交付 |
|---|---|---|---|---|
| 理想 | 覆盖整个种群分布范围的多个区域 | 季节性 | 季节性 | 一年内（追踪：近实时） |
| 期望 | 两个或更多区域 | 每年 | 每年 | 一年内 |
| 最低 | 一个区域 | 每 5 年 | 每 3 年 | 一年内 |

推荐的方法包括样线和距离抽样、照片识别标记重捕、被动声学、生物遥测、遗传学和 eDNA、无人机以及公民观察。必备元数据包括调查方法和努力量、采样单元、目标分类单元，以及目视调查时的天气 ([draft v2.1](https://oceanexpert.org/downloadFile/63397))。鱼类、海鸟、海龟、浮游动物和底栖无脊椎动物规范表中的要求数值未曾查阅。

### OBIS 是数据骨干

2026 年的规范表规定，BioEco EOV 的数据必须直接或经由 GBIF 或 EMODnet 汇入 **OBIS**，才能计入 GOOS。监测计划通过 **GOOS BioEco Portal** 变得可发现，该门户由 EOV 元数据应用填充 ([draft v2.1](https://oceanexpert.org/downloadFile/63397))。数据管理指南允许使用 CC0、CC BY 和 CC BY-NC 许可，并指出 EMODnet Biology 经由 EurOBIS 汇入 OBIS ([EOV data management](https://iobis.github.io/eov-data-management/))。测量值使用带有 NERC 词汇标识符的 Darwin Core 扩展 MeasurementOrFact 表 ([OBIS manual](https://manual.obis.org/format_emof.html))。自 2016 年达成"界定 EOV/EBV 联系"的协议以来，BioEco 专家组和 OBIS 一直与 GEO BON 的海洋网络 MBON 合作 ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。GOOS 2025 年状况报告将该观测系统描述为"亚临界（subcritical）" **（经由搜索摘要）** ([WMO](https://wmo.int/media/news/global-ocean-observing-system-2025-status-report-released))。未确认存在公开的 BioEco Portal API。

## 交叉对照：观测共享，单位不匹配

### 五个重叠区和一个大空洞

三个框架在五处重叠。它们是水色与浮游植物、四类沿海生物成因生境、浮游生物、陆地植被结构与功能，以及海洋动物丰度。这种重叠是多对多的。GCOS 海洋生境 ECV 合并了四个 BioEco EOV，浮游生物 ECV 合并了两个 ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。EOV 将"鱼类"等整个类群打包，而 EBV 则按物种或生态系统类型来定义。Skidmore et al. (2021) 将生态系统结构和生态系统功能这两个 EBV 类别评为最适合从空间进行观测、最可行、最准确且最成熟的类别，而这两类直接由陆地 ECV 产品提供数据 ([Skidmore et al. 2021](https://doi.org/10.1038/s41559-021-01451-x))。Muller-Karger et al. (2018) 主张 EOV 和 EBV 应当是"同一套科学测量的不同用途" ([USGS record](https://www.usgs.gov/publications/advancing-marine-biological-observations-and-data-requirements-complementary-essential))。他们自己的对应表未能查阅。

下表将 Martín Míguez et al. (2026) 引用的对应关系记为 [MM26]；其余所有单元格均为推断。

| 主题 | GEO BON EBV（类别 → 名称） | GCOS ECV | GOOS EOV（状态） | 重叠的性质 |
|---|---|---|---|---|
| 海洋哺乳动物、海鸟和海龟丰度 | 物种种群 → Species abundances, Species distributions；物种性状 → Movement | 无 | 海洋哺乳动物、海鸟、海龟的丰度与分布（BioEco） | EOV 打包整个类群，而 EBV 按物种；遥测同时服务于 EOV 和运动 EBV |
| 鱼类丰度 | 物种种群 → Species abundances, Species distributions | 无 | 鱼类丰度与分布（BioEco；规范表 GOOS-334） | 同上；种群评估增加了生物量 |
| 底栖无脊椎动物 | 物种种群；群落组成 → Community abundance | 无 | 底栖无脊椎动物丰度与分布（BioEco，试点） | 该 EOV 仍处于试点阶段；EuropaBON 为淡水增加了 WFD EQR |
| 浮游动物 | 群落组成；物种种群 → Species abundances | Plankton（浮游动物部分）[MM26] | 浮游动物生物量与多样性（BioEco） | 同一套 CPR 和网采时间序列服务于三者 |
| 浮游植物与生产力 | 生态系统功能 → Primary productivity, Ecosystem phenology；群落组成 | Ocean Colour; Plankton [MM26] | Ocean colour（跨学科）；浮游植物生物量与多样性 [MM26] | 同一条卫星链；ECV 和 EOV 测量叶绿素，EBV 则推导速率、多样性和水华时间 |
| 沿海生物成因生境（海草、红树林、大型藻类、珊瑚） | 生态系统结构 → Ecosystem distribution, Live cover fraction | Marine Habitats [MM26] | 四个独立的覆盖度与组成 EOV [MM26] | 一个 ECV 涵盖四个 EOV；EBV 将范围与覆盖度分开 |
| 土地覆盖与生态系统类型 | 生态系统结构 → Ecosystem distribution | Land Cover | 无 | ECV 类别是外貌型的；EBV 需要 EUNIS 或 IUCN GET 等生态类型体系 |
| 冠层结构与功能 | 生态系统结构 → Ecosystem Vertical Profile, Live cover fraction；生态系统功能 → Primary productivity | LAI; FAPAR; Above-ground Biomass; Albedo; Land Surface Temperature | 无 | ECV 产品是遥感 EBV 的直接输入 |
| 干扰 | 生态系统功能 → Ecosystem disturbances | Fire | 海洋垃圾和海洋声音（压力型 EOV） | ECV 仅涵盖火；EBV 涵盖所有干扰类型 |
| 生境连通性 | 生态系统结构（EuropaBON 连通性 EBV） | 无 | 无 | 没有任何基本变量框架在全球层面定义连通性；GBF 使用 ProtConn 类指标 |
| 微生物 | 群落组成；遗传组成 | 无 | 微生物生物量与多样性（BioEco，试点） | 只有 EBV 设有遗传类别 |
| 淡水 | 生态系统结构 → Ecosystem distribution（淡水生境） | Lakes; River Discharge; Groundwater | 无 | 水文 ECV 是驱动因子，而非生物多样性状态 |
| 遗传、性状、相互作用 | 遗传组成；物种性状；Interaction diversity | 无 | 无 | 仅有 EBV |

**推论：** 由于各单位的粒度不同，交叉对照应当映射 **测得的子变量**，例如海草覆盖百分比或含努力量的分物种计数，而不是已命名的变量。对于物种丰度，起作用的是 EOV 与 EBV 这一对，GCOS 的要求并不适用。

### 治理方式的差异大于内容

| 方面 | GCOS ECV | GOOS EOV | GEO BON EBV |
|---|---|---|---|
| 发起方 | WMO、IOC-UNESCO、UNEP、ISC；服务于 UNFCCC | IOC-UNESCO GOOS，三个专家组 | GEO BON 工作组；服务于 CBD 和 IPBES |
| 遴选标准 | 相关性、可行性、成本效益 | 影响和可行性 | 政策相关性和可行性（EuropaBON 增加了"规范充分"） |
| 采纳流程 | 状况报告，然后实施计划，再到要求，周期约五年 | 提案、专家组审查、公众审查、指导委员会决定（2024 年的流程） | 未发现正式程序 |
| 规范单元 | ECV 产品（2028 年后将变为"量值"） | 含子变量和衍生产品的 EOV | EBV 数据集（按实体、指标和情景划分的立方体） |
| 2026 年 12 月的状态 | 55 个 ECV；精简为 41 个的调整待 2028 年实施 | 36 个 EOV；BioEco 规范表于 2026 年重新发布 | 6 个类别，21 个名称；60 个门户数据集 |

来源：[van der Wel & Bombelli 2026](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf); [GOOS EOVs](https://goosocean.org/what-we-do/framework/essential-ocean-variables/); [Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002); [GEO BON](https://geobon.org/ebvs/what-are-ebvs/)。

**推论：** 一对一的映射掩盖了性质上的不匹配。一方是经政府间协商确定的、承载要求的变量；另一方是概念性类别，只有通过具体的数据集和工作流程才变得具体。2026 年末对 GCOS 和 GOOS 而言都是过渡期，因此任何交叉对照表都应标注版本日期。

### 协调努力与面向政策的基本变量链

存在三条协调线索。在海洋方面，MBON、GOOS 和 OBIS 协调 EOV 与 EBV，GOOS 和 GCOS 现在共用一个规范模板 ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。在跨领域方面，Reyers et al. (2017) 提出了基本可持续发展目标变量（Essential SDG Variables），以应对"目标和指标的激增" ([Reyers et al. 2017](https://doi.org/10.1016/j.cosust.2017.05.003))。ERA-PLANET 的 GEOEssential 项目（2017–2020 年或 2021 年；各来源说法不一）产出了一批论文，将基本变量置于观测与政策指标之间 ([Masó et al. 2020](https://doi.org/10.1080/17538947.2019.1576787); [Lehmann et al. 2020](https://doi.org/10.1080/17538947.2019.1636490); [Giuliani et al. 2020](https://doi.org/10.3390/data5040100); [MfN](https://museumfuernaturkunde.berlin/en/science/geoessential))。在生物多样性方面，Gonzalez et al. (2023) 提议建立 **全球生物多样性观测系统（GBiOS）**，它将像全球观测系统支持 IPCC 那样支持 IPBES ([Gonzalez et al. 2023](https://doi.org/10.1038/s41559-023-02171-0))。研究笔记中未发现 GCOS–GOOS–GEO BON 的联合声明或正式的三方交叉对照。

**推论：** 共同的政策链条是从观测到基本变量，再到指标，最后到目标。ECV 为 WMO 全球气候指标和 UNFCCC 全球盘点提供输入；七项全球气候指标中有五项依赖 EOV ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。EOV 为 SDG 14 报告提供输入，而 EBV 为 SHI 等 GBF 指标提供输入。在 GBiOS 或 EBOCC 出现之前，EBV 缺少与 WMO 或 IOC 相当的政府间发起方，这在很大程度上解释了其要求规范较弱的原因。

## 监测空缺、要求与精度

### 表述"足够好"的三种方式

各框架表述要求和不确定性的方式有根本差异。GCOS 设定 **前瞻性目标**：观测系统必须达到的不确定性。GOOS 设定 **半定量的观测要求**（理想、期望、最低），并配有数据质量指标和最佳实践。GEO BON 则给出对数据集和模型实际具有的不确定性的 **回顾性描述**。EuropaBON 介于 GOOS 和 GEO BON 之间：其情况说明为每个 EBV 设定了所需的粒度、重访频率和分类范围，Santana et al. (2025) 则据此对空缺打分。

| 维度 | GCOS ECV | GOOS EOV（BioEco） | GEO BON EBV | EuropaBON EBV |
|---|---|---|---|---|
| 要求形式 | 每个产品的目标、突破、阈值 ([GCOS](https://gcos.wmo.int/node/24907)) | 每个子变量和现象的理想、期望、最低 ([draft v2.1](https://oceanexpert.org/downloadFile/63397)) | 无全球数值；范围和粒度由"可用证据和可接受的不确定性水平"决定 ([Jetz et al. 2019](https://doi.org/10.1038/s41559-019-0826-1)) | 每个 EBV 的空间和时间分辨率及分类范围 ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530)) |
| 不确定性概念 | 2σ 的测量不确定性和每十年的稳定性 | 要求表中的数据质量指标、不确定性和稳定性字段；最佳实践 | 描述性元数据（EML-EBV 规范）；模型不确定性留给各工作流程自行处理 ([EML-EBV](https://geobon.org/terms/eml-ebv-profile.html)) | 未作数值规定；空缺按每项标准以通过或不通过打分 |
| 成熟度 | 隐含地通过清单对要求的覆盖情况体现 | 明确：概念、试点、成熟（九个 FOO 层级）；BioEcoOcean 中采用 TRL | 临时性的：遥感 EBV 排序 ([Skidmore et al. 2021](https://doi.org/10.1038/s41559-021-01451-x))；BON in a Box 同行评审 | 由 KCBD 特设小组作可行性评级；空缺得分 G1–G6 |
| 空缺评估 | 状况报告；CEOS/CGMS 清单空缺分析 | OceanOPS 网络状态和 GOOS 报告卡；2026 年没有各 EOV 的空缺百分比 | 研究论文，而非由某个机构负责 | Santana et al. 2025；Morán-Ordóñez et al. 2026 |
| 审查周期 | 约五年；2027 年状况报告；2028 年精简调整 | 2026 年提议五年审查 | 未发现 | 以项目为单位；由 EBOCC 筹备行动延续至 2028 年 |

### 当前如何评估空缺

GCOS 运行着最系统的空缺流程：状况报告之后是实施计划行动，在空间方面则是上文所述的清单空缺分析。GOOS 通过 OceanOPS 跟踪 13 个成熟和 4 个新兴观测网络，但没有给出各 EOV 的定量空缺数字 ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。生物多样性的空缺评估是自下而上的。Proença et al. (2017) 将数据来源映射到 EBV ([Proença et al. 2017](https://doi.org/10.1016/j.biocon.2016.07.014))。Meyer et al. (2015) 将完整度定义为点记录所记载的预期物种丰富度的占比。他们发现，数据的汇集和共享比数据的采集更能限制完整度 ([Meyer et al. 2015](https://www.nature.com/articles/ncomms9221))。Hughes et al. (2021) 记录了分类和地理上的采样偏差 ([Hughes et al. 2021](https://doi.org/10.1111/ecog.05926)；内容来自背景知识，未经核实)。Map of Life 的物种（状况）信息指数评估出现记录在分类、空间和时间上的覆盖，并与 GBF 目标 21 挂钩。其页面同时使用"SII"和"SSII"两个名称，确切的名称和公式有待核对 ([Map of Life](https://www.mol.org/press-media/blog/map-of-life-indicators-adopted-in-un-biodiversity-framework))。

**推论：** 最重要的空缺是概念性的。没有任何框架为任何 EBV 或 BioEco EOV 发布过 GCOS 式的数值要求。因此，物种丰度的综合空缺分析必须把 EBV 的不确定性层（例如集合标准差或自助法变异系数）转换为以 GCOS 方式表述的阈值。一个例子是"在 2σ 置信度下可探测到三个世代内 50% 的下降"，这借用了 GOOS 的信号。

## 关于空缺分析、精度层级、连通性和监测估值的初步构想

以下四项构想是建立在所引证据之上的建议，没有一项是已发布的标准。

### 对照基本变量要求识别监测空缺

**建议：** 三层空缺方法。

- **要求层：** 从 EuropaBON 的 EBV 描述、2026 年 GOOS 规范表（例如海洋哺乳动物含努力量计数每三年至少覆盖一个区域的最低要求）以及用于协变量的 GCOS-245 中，获取所需的粒度、重访频率、分类范围和测量类型。
- **可用性层：** 针对每个单元和时期，计算带有目标类群努力量计数的出现记录立方体计数（采用更高分类阶元的计数，如 GBIF 立方体规范所建议） ([GBIF techdocs](https://techdocs.gbif.org/en/data-use/data-cubes))、Meyer et al. (2015) 意义上的完整度、带计数和努力量的结构化调查是否存在，以及卫星重访频率。
- **不足得分：** 在每个维度上以要求减去可用性，并以 Santana et al. (2025) 的空缺类型 G1–G6 作为评分用语。

随后应按 **信息价值** 对剩余的空缺排序。只有当填补某个空缺可能改变一项决策时，该空缺才重要，例如使良好环境状况或良好保护状况的评估越过阈值。Maxwell et al. (2015) 表明，新的种群统计信息对改进树袋熊管理作用不大，而当不清楚哪种行动成本效益最高时，信息价值最高 ([USGS record](https://pubs.usgs.gov/publication/70138833))。Bennett et al. (2018) 将信息价值框定为在预算有限的情况下选择监测策略的工具 ([Bennett et al. 2018 PDF](https://gilbert.eeb.utoronto.ca/files/2019/11/Bennett_et_al-2018-Journal_of_Applied_Ecology.pdf)；标题和 DOI 未经核实)。Bolam et al. (2019) 指出其在保护领域的应用"尚处于早期阶段" ([USGS record](https://pubs.usgs.gov/publication/70202936))。

### 按数据可用性分级的精度层级来计算基本变量

EBV 不存在类似 IPCC 的第 1–3 级（Tier 1–3）标准。业务化指标其实已经表现得像分级。生物多样性完整性指数（Biodiversity Intactness Index）基于土地利用压力，使用约 238 万条 PREDICTS 记录建模，其作者提醒，在远小于生物群系的尺度上它没有意义 ([Newbold et al. 2016](https://pubmed.ncbi.nlm.nih.gov/27418509/))。SHI 综合了专家分布范围、生境偏好、环境图层和出现点 ([Map of Life SHI](https://mapoflife.ai/org/indicators/shi))。OSPAR 的 M-3 规则把置信区间转化为"不确定"的状态 ([OSPAR M-3](https://oap.ospar.org/media/filer_public/dd/59/dd59c79f-437e-44d6-b7a0-840fb38ff1f6/p00847_m3_seal_abundance_qsr23.pdf))。

**建议：** 定义三个精度层级，并将每个单元的层级作为额外指标记录在 EBV 立方体中。

| 层级 | 数据基础 | 示例方法 | 报告的不确定性 | 允许的用途 |
|---|---|---|---|---|
| 1，模型或代理 | 没有本地生物多样性观测；压力或生境模型 | BII 类、SHI 类、没有近期点位的 SDM 适宜性 | 样本外模型误差 | 仅用于指示性制图和筛查 |
| 2，机会性数据 | 经偏差校正的出现记录立方体 | 目标类群努力量、占有–探测、整合式 SDM ([Isaac et al. 2020](https://doi.org/10.1016/j.tree.2019.08.006)) | 自助法或集合区间；每个单元的完整度 | 分布和相对趋势 |
| 3，结构化监测 | 设计的调查、含努力量的计数、遥测，并与第 2 级整合 | 距离抽样加密度表面模型、N-mixture、空间标记重捕 | 支持阈值检验的可信区间 | 对照法定阈值的状况和趋势评估 |

适用性阈值应按用途而非作为单一的全球精度数字来设定。例如：趋势在给定统计功效下的最小可探测变化，状况评估中区间不得跨越阈值（OSPAR 规则），以及地图每个类别的最低用户精度和生产者精度。**推论：** GOOS 的理想、期望和最低层级自然对应第 3 级和第 2 级，这将使单个立方体既能显示数据驱动的精度，又能显示与 GOOS 要求的符合程度。

### 将生境连通性作为分层的基本变量处理

连通性已有政策级的基准。Saura et al. (2018) 发现，7.5% 的陆地受到保护且相互连通，而受保护的比例为 14.7%，并提出了 ProtConn 系列指数 ([Saura et al. 2018](https://doi.org/10.1016/j.biocon.2017.12.020))。Ward et al. (2020) 发现，陆地保护区网络中只有 **9.7%** 通过完整的土地在结构上相互连通 ([Ward et al. 2020](https://doi.org/10.1038/s41467-020-18457-x))。Brennan et al. (2022) 构建了一个基于哺乳动物移动的功能性保护区隔离指数，并以 GPS 项圈数据对其进行了验证 ([CU Boulder VIVO](https://vivo.colorado.edu/display/pubid_327643))。ProtConn 是 GBF 目标 3 的组成指标，DOPA 以 10 km 的扩散距离提供各国数值 ([CBD Target 3](https://www.cbd.int/gbf/targets/3); [DOPA](https://dopa.jrc.ec.europa.eu/dopa/data-and-maps))。EEA 的有效网格尺寸是欧洲既定的破碎化指标 ([EEA Report 2/2011](https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download))。欧洲河流中至少有 120 万个河内障碍物，现有记录低估了约 61% ([Belletti et al. 2020](https://doi.org/10.1038/s41586-020-3005-2))。也有开放工具，例如用于电路理论连通性的 Omniscape.jl ([Landau et al. 2021](https://doi.org/10.21105/joss.02829))。EuropaBON 将"Connectivity of terrestrial ecosystem habitat types"置于生态系统结构类别下，紧邻陆地生境分布 EBV ([EuropaBON wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki/Terrestrial-Ecosystem-structure))。

**建议：** 分三层计算连通性，每一层都有各自的精度层级。

- **结构层：** 针对每种 EUNIS 生态系统类型，根据整个景观（而不仅是保护区）的生境分布 EBV 地图，计算等效连通面积、连通概率或有效网格尺寸（第 1 级）。
- **功能层：** 针对少数几个扩散类群，在多个扩散距离下计算同样的指标，另加电路理论的电流密度；不同扩散距离之间的敏感性即为不确定性区间（第 2 级）。
- **验证层：** 对照遥测或景观遗传学进行核查，正如 Brennan et al. 所做的那样（第 3 级）。

ProtConn 和保护区隔离指数随后成为派生的政策指标。海洋和河流方面的对应方法分别是：基于 CMEMS 海流的拉格朗日模拟所得的幼体连通性，以及使用 AMBER 障碍物数据的树状河流连通性指数。研究笔记中提到的这些工具来自背景知识 **（未经核实）**。

### 用 CAPTAIN 为监测估值

CAPTAIN 是一个用于空间保护优先排序的强化学习框架，它"持续优于现有最先进的软件" ([Silvestro et al. 2022](https://doi.org/10.1038/s41893-022-00851-6))。它把监测视为一种明确的政策选择：一次性或周期性，完整（出现和丰度）或简单的"公民科学"（仅出现），有或没有识别错误。与随机保护相比，完整的周期性监测多保护了约 **35%** 的物种，周期性公民科学监测约 **32%**，简单的一次性监测约 **22%**。高达 20% 的识别错误只有轻微影响 ([bioRxiv v2](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full))。在一次性监测下，CAPTAIN 在 96.8% 的模拟中优于 Marxan。部分差异来自两种工具的目标不同。最初的模拟器模拟后代扩散，因此针对的是树木和珊瑚等固着生物。其代码仍在活跃更新：captain-project 的 GitHub 组织包含 captain2（示例数据更新于 2026 年 2 月）和 **captain3**（版本 3 的预览，更新于 2026 年 12 月 12 日） ([GitHub](https://github.com/captain-project))。后续工作包括新西兰海洋空间规划的概念验证 ([OOS2025-857](https://meetingorganizer.copernicus.org/OOS2025/OOS2025-857.html))，以及在 NeurIPS 2026 上列出的一种分布式评论家 PPO 变体，其标识符有待核实 ([NeurIPS 2026](https://neurips.cc/virtual/2026/173500))。

**推论：** 35%、32% 和 22% 这几个数字是基于模拟的信息价值。从仅出现监测转向丰度监测只多出约 3 个百分点，而从一次性监测转向周期性监测则多出约 10 个百分点。在这一设定下，重访频率比测量内容的丰富程度更重要，这与 Santana et al. 关于时间采样是欧洲主要空缺之一的发现相呼应。

**建议：** 监测价值实验。

- 以丰度、生境范围和连通性的 EV 立方体为 CAPTAIN 景观提供输入，其中连通性决定扩散。
- 在与精度层级相对应的监测情景下训练和评估策略：无监测或一次性监测对应第 1 级，周期性仅出现监测对应第 2 级，周期性丰度监测对应第 3 级。
- 根据完整度地图，将监测限制在当前采样良好的单元，以加入空间空缺。
- 将监测价值计算为避免的物种损失（或 EV 派生指标）的变化量除以监测成本的变化量。
- 将结果与解析信息价值 (Bennett et al. 2018) 以及在不同层级数据上重新运行的静态优先排序工具（Marxan、Zonation、prioritizr）进行比较。

更进一步的做法是将监测的分配本身作为行动空间，让智能体选择在何处、何时开展调查。需要注意的是，CAPTAIN 的收益大多基于模拟，其模拟器是为固着物种构建的，并且版本 3 的接口仍是预览版。

## 公式与示例

本节写出上文讨论的丰度模型、指标、缺口评分、连通性度量和信息价值思路背后的核心公式，每个公式后附一个简短示例。Python 和 R 示例于 2026 年 12 月 21 日运行，所引用的是其打印输出。Python 示例仅使用 numpy、scipy 和 requests，R 示例使用 CRAN 软件包 unmarked 和 ebvcube。这些示例是使用玩具数据或少量实时输入的说明性示例，而非生产工作流。缺口和分级公式中的阈值是为说明而选取的**建议：**取值。

### 物种丰度 EBV 数据立方体的符号

物种丰度 EBV 数据立方体为每个空间单元 s、时间步 t 和物种 j 保存一个预测计数及其不确定性。立方体取值为给定观测值 y 和协变量 x 时的后验或预测均值，区间则来自同一预测分布：

$$\hat N_{s,t,j} = \mathbb{E}\left[N_{s,t,j} \mid \mathbf{y}, \mathbf{x}\right], \qquad \mathrm{CI}_{95}(N_{s,t,j}) = \left[q_{0.025},\ q_{0.975}\right]$$

拟议的指标 abundance_mean、abundance_sd、abundance_q025 和 abundance_q975 将这四个量分别存为独立的 EBVCube 指标。R 软件包 ebvcube 以相同方式读取任何此类指标，下面以该软件包自带的立方体为例。输出：类别与名称对为 "Community composition / Taxonomic and phylogenetic diversity"，单位为 "Percentage points"，共 7,650 个单元。

```r
library(ebvcube)
# Example EBVCube shipped with the package (community composition, global 1-degree subset)
file <- system.file("extdata/martins_comcom_subset.nc", package = "ebvcube")
print(ebv_datacubepaths(file))                   # one cube per metric (and per scenario, if any)
props <- ebv_properties(filepath = file, datacubepath = "metric_1/ebv_cube", verbose = FALSE)
print(props@general[c("ebv_class", "ebv_name")])  # mandatory EBV class/name pair
print(props@ebv_cube$units)
cube <- ebv_read(filepath = file, datacubepath = "metric_1/ebv_cube",
                 entity = 1, timestep = 1, type = "a")
cat("cells:", length(cube), "| mean:", round(mean(cube, na.rm = TRUE), 2), "\n")
# An abundance EBV would store abundance_mean, abundance_sd, abundance_q025 and abundance_q975
# as separate metrics, so that ebv_read() returns each uncertainty layer like any other metric.
```

EBV 数据门户（EBV Data Portal）的实时 API 给出了关键发现背后的清单，即不存在“Species abundances”立方体。2026 年 12 月 21 日的输出：在 60 个数据集中，17 个为 Ecosystem distribution，11 个为 Taxonomic and phylogenetic diversity，8 个为 Species distributions，1 个为 Community abundance，而 "Species abundances datasets: none"。

```python
import collections
import requests

r = requests.get("https://portal.geobon.org/api/v1/datasets", timeout=60)
r.raise_for_status()
datasets = r.json()["data"]
counts = collections.Counter((d["ebv"]["ebv_class"], d["ebv"]["ebv_name"]) for d in datasets)
for (ebv_class, ebv_name), n in counts.most_common():
    print(f"{n:3d}  {ebv_class} / {ebv_name}")
abundance = [d["title"] for d in datasets if d["ebv"]["ebv_name"] == "Species abundances"]
print("Species abundances datasets:", abundance or "none")
```

### 丰度模型将状态与观测分离

N-mixture 模型将样点 i 的真实丰度 N 视为潜在的泊松变量，将重复计数 y 视为检测概率为 p 的二项抽样（[Royle 2004](https://doi.org/10.1111/j.0006-341X.2004.00142.x)）：

$$N_i \sim \mathrm{Poisson}(\lambda_i), \qquad \log \lambda_i = \beta_0 + \boldsymbol{\beta}^{\top}\mathbf{x}_i, \qquad y_{ik} \mid N_i \sim \mathrm{Binomial}(N_i,\ p_{ik})$$

R 示例模拟了 150 个样点、每点三次访查，并用 unmarked 拟合该模型（[Fiske & Chandler 2011](https://doi.org/10.18637/jss.v043.i10)）。输出：估计检测概率 p = 0.43（真值 0.45），总丰度 468（真值 464）。

```r
library(unmarked)
set.seed(42)
M <- 150; J <- 3                                # sites, repeat visits
habitat <- rnorm(M)                             # site covariate, e.g. seagrass cover
N <- rpois(M, exp(1 + 0.6 * habitat))           # true abundance per site
y <- matrix(rbinom(M * J, rep(N, J), 0.45), M)  # counts with detection p = 0.45

umf <- unmarkedFramePCount(y = y, siteCovs = data.frame(habitat))
fit <- pcount(~ 1 ~ habitat, data = umf, K = 60)
print(coef(fit))                                 # lam(Int), lam(habitat), p(Int) on link scales
cat("detection p =", round(plogis(coef(fit)["p(Int)"]), 2),
    "| total N: true", sum(N), "estimated", round(sum(bup(ranef(fit), stat = "mean"))), "\n")
```

样线距离抽样根据沿总长度为 L 的样线上的 n 次探测、截断半宽 w 以及半正态探测函数 g 来估计密度 D（[Buckland et al. 2001](https://global.oup.com/academic/product/introduction-to-distance-sampling-9780198509271)）：

$$g(x) = \exp\left(-\frac{x^{2}}{2\sigma^{2}}\right), \qquad \hat p = \frac{1}{w}\int_{0}^{w} g(x)\,dx, \qquad \hat D = \frac{n}{2\,w\,L\,\hat p}$$

用于 SCANS 类鲸类地图的密度表面模型，将单一密度替换为每个面积为 a_j 的样线段 j 上协变量 z 的平滑函数（[Hedley & Buckland 2004](https://doi.org/10.1198/1085711043578)，DOI 未重新核实；[Miller et al. 2013](https://doi.org/10.1111/2041-210X.12105)）：

$$\mathbb{E}[n_j] = \hat p\; a_j \exp\Big(\beta_0 + \sum_{k} f_k(z_{jk})\Big)$$

Python 示例模拟了一条 60 km 的样线，真实密度为每 km² 2.0 只，并用最大似然法拟合半正态探测函数。输出：n = 43 次探测，sigma = 0.163 km，p = 0.41，D = 每 km² 1.75 只。

```python
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import erf

rng = np.random.default_rng(1)
w, L, sigma_true = 0.5, 60.0, 0.15            # truncation half-width (km), transect length (km), true scale
D_true = 2.0                                  # animals per km2
n_pop = rng.poisson(D_true * 2 * w * L)
x = rng.uniform(0, w, n_pop)                  # perpendicular distances of all animals in the strip
seen = rng.uniform(size=n_pop) < np.exp(-x**2 / (2 * sigma_true**2))
x = x[seen]

# Half-normal detection g(x) = exp(-x^2 / 2 sigma^2); maximise the likelihood of the observed distances.
def nll(log_sigma):
    s = np.exp(log_sigma)
    mu = s * np.sqrt(np.pi / 2) * erf(w / (s * np.sqrt(2)))   # effective strip half-width
    return -np.sum(-x**2 / (2 * s**2) - np.log(mu))

s_hat = np.exp(minimize_scalar(nll, bounds=(-6, 1), method="bounded").x)
p_hat = s_hat * np.sqrt(np.pi / 2) * erf(w / (s_hat * np.sqrt(2))) / w
D_hat = len(x) / (2 * w * L * p_hat)
print(f"n = {len(x)}, sigma = {s_hat:.3f} km, p = {p_hat:.2f}, D = {D_hat:.2f} per km2 (true {D_true})")
```

对于海豹上岸栖息计数等时间序列，状态空间模型将过程噪声与观测误差分离。上岸比例 c 将计数 y 换算为丰度 N：

$$\log N_t = \log N_{t-1} + r + \varepsilon_t,\ \ \varepsilon_t \sim \mathcal{N}(0, \sigma_p^{2}); \qquad \log y_t = \log N_t + \log c + \eta_t,\ \ \eta_t \sim \mathcal{N}(0, \sigma_o^{2})$$

集成 SDM 将强度表面 λ(s) 与多种数据类型联系起来。调查区域 A_i 中的计数服从以积分强度为参数的泊松分布，仅存在记录则服从经抽样偏差表面 b(s) 稀疏化后的强度（[Isaac et al. 2020](https://doi.org/10.1016/j.tree.2019.08.006)）：

$$\lambda(\mathbf{s}) = \exp\big(\alpha + \boldsymbol{\beta}^{\top}\mathbf{x}(\mathbf{s})\big), \qquad y_i^{\mathrm{count}} \sim \mathrm{Poisson}\Big(\int_{A_i} \lambda(\mathbf{s})\,d\mathbf{s}\Big), \qquad \lambda_{\mathrm{PO}}(\mathbf{s}) = \lambda(\mathbf{s})\,b(\mathbf{s})$$

### 指标将丰度汇总为趋势

地球生命力指数（Living Planet Index）将各种群 i 的年均对数变化率逐年链式连接（[Collen et al. 2009](https://doi.org/10.1111/j.1523-1739.2008.01117.x)，DOI 未重新核实）。欧洲鸟类和蝴蝶指数等多物种指标取物种指数的几何平均值（[Gregory et al. 2005](https://doi.org/10.1098/rstb.2004.1602)）：

$$d_{it} = \log_{10}\frac{N_{it}}{N_{i,t-1}}, \qquad \bar d_t = \frac{1}{n_t}\sum_{i} d_{it}, \qquad I_t = I_{t-1}\,10^{\bar d_t},\ \ I_0 = 1$$

$$\mathrm{MSI}_t = \exp\Big(\frac{1}{S}\sum_{j=1}^{S} \ln \frac{I_{jt}}{I_{j0}}\Big)$$

该示例通过对数线性插值填补三个玩具序列的缺口并计算两种指数。输出：两者均给出 1.000、0.992、0.925、0.891、0.856 和 0.815。二者一致，是因为所有缺口填补之后，链式连接平均对数变化率等同于序列的几何平均值。实际中，二者会因缺口填补、加权以及序列起始年份不同而出现差异，而这些正是 Leung et al. (2020) 和 Buschke et al. (2021) 所批评的环节。

```python
import numpy as np

# Toy population time series (rows = populations, columns = years); NaN = not surveyed.
N = np.array([[120, 118, np.nan, 100, 95, 90],
              [40, 42, 45, 47, 50, 52],
              [900, 850, 700, 650, np.nan, 500]], dtype=float)

# 1. Fill gaps by log-linear interpolation, 2. annual log10 rates, 3. mean rate, 4. chain the index.
logN = np.log10(N)
for row in logN:
    ok = ~np.isnan(row)
    row[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), row[ok])
d = np.diff(logN, axis=1)          # d_it = log10(N_it / N_i,t-1)
d_bar = d.mean(axis=0)             # mean over populations
index = np.concatenate([[1.0], 10 ** np.cumsum(d_bar)])
print("LPI-style index:", np.round(index, 3))

# Multi-species indicator (MSI): geometric mean of the gap-filled species indices (first year = 1).
msi = 10 ** (logN - logN[:, [0]]).mean(axis=0)
print("Geometric-mean MSI:", np.round(msi, 3))
```

### 以公式表示的需求、缺口与精度分级

GCOS 式的需求核查将所观测产品的不确定性 u（或分辨率、重访周期）与某一需求维度的目标（Goal）值、突破（Breakthrough）值和阈值（Threshold）进行比较（[GCOS ECV requirements](https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables)）：

$$\mathrm{level}(u) = \begin{cases} \text{goal} & u \le u_G \\ \text{breakthrough} & u_G < u \le u_B \\ \text{threshold} & u_B < u \le u_T \\ \text{not met} & u > u_T \end{cases}$$

**建议：**单元 c 在维度 d 上的缺口，以对数尺度比较需求 R_d 与可得性 A_{c,d}，单元取其最差维度。完整性 C 使用 Chao1 丰富度估计量，其中 f_1 和 f_2 分别为仅出现一次和两次的物种数（[Chao 1984](https://www.jstor.org/stable/4615964)）：

$$G_{c,d} = \max\Big(0,\ \frac{\log(R_d + 1) - \log(A_{c,d} + 1)}{\log(R_d + 1)}\Big), \qquad G_c = \max_d G_{c,d}, \qquad C = \frac{S_{\mathrm{obs}}}{S_{\mathrm{obs}} + f_1^{2}/(2 f_2)}$$

**建议：**对前述分级表中每个单元精度分级的说明性规则，其阈值应按用途设定：

$$\mathrm{Tier}(c) = \begin{cases} 3 & \text{structured counts with effort and } \mathrm{CV}(\hat N_c) \le 0.3 \\ 2 & C_c \ge 0.7 \text{ with bias-corrected opportunistic data} \\ 1 & \text{otherwise (model or proxy only)} \end{cases}$$

该实时示例针对 2015 年以来东北大西洋 OBIS 中海洋哺乳动物记录的可得性维度评分，说明性需求为每个 geohash-3 单元（约 150 km）50 条记录。2026 年 12 月 21 日的输出：257 个单元有记录，其中 117 个低于需求，平均缺口为 0.19。无任何记录的单元不会出现在 API 响应中，属于完全缺口。

```python
import math
import requests

# Record density per geohash-3 cell (~150 km) for marine mammals since 2015, North-East Atlantic.
params = {"scientificname": "Mammalia", "startdate": "2015-01-01",
          "geometry": "POLYGON((-15 43,13 43,13 62,-15 62,-15 43))"}
grid = requests.get("https://api.obis.org/v3/occurrence/grid/3", params=params, timeout=120).json()
counts = [f["properties"]["n"] for f in grid["features"]]

# Availability score A in [0, 1] on a log scale; requirement R = 50 records per cell (illustrative).
R = 50
shortfall = [max(0.0, (math.log10(R + 1) - math.log10(n + 1)) / math.log10(R + 1)) for n in counts]
print(f"{len(counts)} cells with records; "
      f"{sum(s > 0 for s in shortfall)} below the requirement; mean shortfall {sum(shortfall) / len(shortfall):.2f}")
# Cells with no record at all are absent from the response: they are full gaps (shortfall = 1).
```

ECV 作为协变量进入丰度模型。该示例无需账户，即从 NOAA CoastWatch ERDDAP 上的 MUR L4 分析数据中读取海表温度（GCOS ECV）（[JPL MUR MEaSUREs Project 2015](https://doi.org/10.5067/GHGMR-4FJ04)）。2026 年 12 月 20 日的输出：南部北海 94 个海洋单元，SST 为 6.9 至 10.5 °C。

```python
import csv
import io
import requests

# SST (a GCOS ECV) from the MUR L4 analysis on NOAA CoastWatch ERDDAP: a 0.5-degree sample over the
# southern North Sea for the latest day, e.g. as a covariate for an abundance model.
base = "https://coastwatch.pfeg.noaa.gov/erddap/griddap/jplMURSST41.csv"
query = "analysed_sst[(last)][(52.0):50:(56.0)][(2.0):50:(8.0)]"   # every 50th 0.01-degree cell
rows = list(csv.DictReader(io.StringIO(requests.get(f"{base}?{query}", timeout=120).text)))[1:]  # skip units row
sst = [float(r["analysed_sst"]) for r in rows if r["analysed_sst"] not in ("", "NaN")]
print(f"{rows[0]['time']}: {len(sst)} ocean cells, SST {min(sst):.1f}-{max(sst):.1f} degC")
```

### 连通性度量

连通概率（PC）和等效连通面积（ECA）对斑块面积 a_i 与 a_j 的乘积求和，并以最佳路径扩散概率 p*_ij 加权。其中 p_ij 随距离 d_ij 衰减，在扩散中位距离 d_50 处等于 0.5（[Saura & Pascual-Hortal 2007](https://doi.org/10.1016/j.landurbplan.2007.03.005)，DOI 未重新核实）：

$$p_{ij} = e^{-k d_{ij}},\ \ k = \frac{\ln 2}{d_{50}}, \qquad \mathrm{PC} = \frac{\sum_{i}\sum_{j} a_i a_j p^{*}_{ij}}{A_L^{2}}, \qquad \mathrm{ECA} = \sqrt{\sum_{i}\sum_{j} a_i a_j p^{*}_{ij}}$$

ProtConn 将 ECA 应用于面积为 A_L 的国家内的保护区（[Saura et al. 2018](https://doi.org/10.1016/j.biocon.2017.12.020)）。有效网格尺寸（effective mesh size）将斑块面积 A_i 的平方对总面积 A_t 求和（[Jaeger 2000](https://doi.org/10.1023/A:1008129329289)，DOI 未重新核实）。斑块重要性 dPC_k 为移除斑块 k 时 PC 的百分比损失：

$$\mathrm{ProtConn} = 100\,\frac{\mathrm{ECA}}{A_L}, \qquad m_{\mathrm{eff}} = \frac{1}{A_t}\sum_{i} A_i^{2}, \qquad \mathrm{dPC}_k = 100\,\frac{\mathrm{PC} - \mathrm{PC}_{-k}}{\mathrm{PC}}$$

该示例针对扩散中位距离为 10 km 的五个生境斑块计算这些度量。输出：ECA = 292.7 km²（占生境面积的 66%），PC = 8.57e-04，ProtConn 式取值为 2.93%，m_eff = 6.17 km²，而最大且位置最佳的斑块 4 的 dPC = 56.3%。

```python
import numpy as np
from scipy.sparse.csgraph import shortest_path

# Habitat patches: areas a_i (km2), centroids (km); landscape area A_L (km2); median dispersal d50 (km).
a = np.array([120.0, 40.0, 75.0, 10.0, 200.0])
xy = np.array([[0, 0], [8, 3], [15, -2], [30, 10], [45, 0]], dtype=float)
A_L, d50 = 10_000.0, 10.0

d = np.linalg.norm(xy[:, None] - xy[None], axis=-1)
k = np.log(2) / d50                         # p_ij = 0.5 at the median dispersal distance
p = np.exp(-k * d)
# p*_ij: maximum-product probability over all paths = shortest path on -log(p).
p_star = np.exp(-shortest_path(-np.log(p), method="D"))

ECA = np.sqrt(a @ p_star @ a)               # equivalent connected area
PC = ECA**2 / A_L**2                        # probability of connectivity
m_eff = (a**2).sum() / A_L                  # effective mesh size (patches only)
print(f"ECA = {ECA:.1f} km2 ({100 * ECA / a.sum():.0f}% of habitat), PC = {PC:.2e}, "
      f"ProtConn-style = {100 * ECA / A_L:.2f}%, m_eff = {m_eff:.2f} km2")

# Importance of each patch: dPC_k = percentage loss of PC when patch k is removed.
for i in range(len(a)):
    keep = np.arange(len(a)) != i
    sub = np.exp(-shortest_path(-np.log(p[np.ix_(keep, keep)]), method="D"))
    print(f"patch {i}: dPC = {100 * (1 - (a[keep] @ sub @ a[keep]) / ECA**2):.1f}%")
```

### 信息价值与监测价值

完美信息期望价值（EVPI）和样本信息期望价值（EVSI）衡量的是：一旦不确定状态 θ 被精确获知，或通过调查数据 y 获知，效用为 U 的决策 a 可以改善多少（[Bolam et al. 2019](https://pubs.usgs.gov/publication/70202936)）：

$$\mathrm{EVPI} = \mathbb{E}_{\theta}\Big[\max_a U(a, \theta)\Big] - \max_a \mathbb{E}_{\theta}\big[U(a, \theta)\big], \qquad \mathrm{EVSI} = \mathbb{E}_{y}\Big[\max_a \mathbb{E}_{\theta \mid y}\, U(a, \theta)\Big] - \max_a \mathbb{E}_{\theta}\big[U(a, \theta)\big]$$

**建议：**在 CAPTAIN 实验中，监测方案 m 相对于基线 m_0 的价值，是每单位额外监测成本 C 所多避免的损失。根据已发表的模拟，完整的持续监测（比随机保护多保护 35% 的物种）相对于简单的一次性监测（22%），分子为 13 个百分点（[Silvestro et al. 2022](https://doi.org/10.1038/s41893-022-00851-6)）：

$$\mathrm{VoM}_m = \frac{\mathbb{E}[\text{loss avoided} \mid m] - \mathbb{E}[\text{loss avoided} \mid m_0]}{C_m - C_{m_0}}$$

该示例针对在三种丰度状态下保护站点 A 或站点 B 的玩具选择，计算 EVPI 和 EVSI。输出：EVPI = 1.60，对于以 0.60、0.80 和 0.95 的概率报告真实状态的调查，EVSI 分别为 0.36、0.98 和 1.45。廉价但不可靠的调查价值很小，这与 CAPTAIN 模拟传达的信息相同。

```python
import numpy as np

# Two actions (protect site A or site B) and an unknown abundance state; monitoring reveals the state.
prior = np.array([0.5, 0.3, 0.2])                 # P(state): B-rich, balanced, A-rich
utility = np.array([[2.0, 5.0, 9.0],              # protect A: species-years saved in each state
                    [8.0, 5.0, 1.0]])             # protect B
best_now = (utility @ prior).max()               # act on current knowledge
perfect = (utility.max(axis=0) * prior).sum()    # act after learning the state
evpi = perfect - best_now
print(f"Expected utility now {best_now:.2f}, with perfect information {perfect:.2f}, EVPI = {evpi:.2f}")

# Imperfect monitoring: a survey reports the true state with probability q (else a random other state).
for q in (0.6, 0.8, 0.95):
    lik = np.full((3, 3), (1 - q) / 2) + np.eye(3) * (q - (1 - q) / 2)   # P(signal | state)
    p_signal = lik @ prior
    post = lik * prior / p_signal[:, None]                               # P(state | signal)
    evsi = (p_signal * (post @ utility.T).max(axis=1)).sum() - best_now
    print(f"survey accuracy {q:.2f}: EVSI = {evsi:.2f}")
```

## 结论与未决问题

三个框架正在趋向于共享的分级词汇，但尚未趋向于共享的数值。GCOS 有数值但不涉及生物多样性。GOOS 现已有生物多样性分级，但仅为半定量。GEO BON 有生物多样性概念但没有分级。物种丰度恰好处于各框架无法衔接之处：它没有 ECV，其 EOV 按类群打包，其 EBV 位置则空缺。然而，它却是与 MSFD 种群丰度、Art. 17 种群规模和 OSPAR 海豹状况等法律检验联系最直接的变量。欧洲选择通过 EBOCC 筹备行动将少数与报告相关的 EBV 付诸实施（BMD 的优先事项与之高度吻合），这使当下成为发布首批带有明确精度分级的物种丰度 EBV 立方体的时机。海洋哺乳动物是有力的候选对象，因为基于设计的密度表面和新的 GOOS 最低要求均已具备。

若干问题仍未解决：

- 哪些 ECV 能在 2028 年 GCOS 精简中保留，Plankton 和 Marine Habitats 是否会被重新归组？
- 2026 年 GOOS 针对鱼类、海鸟、海龟和底栖无脊椎动物的规范表设定了哪些需求值，海洋哺乳动物规范表在最终发布前是否会变动？
- GEO BON 或 EBOCC 是否会为 EBV 采用数值需求或成熟度量表？
- 如果有的话，哪份公开的 BMD 文件界定了其五个优先 EBV？
- 丰度 EBV 必须服务的、经核实的 NRR 第 5 条和第 11 条规定以及 MSFD D1C2 标准是什么？
- CAPTAIN 的模拟器能否适用于移动性海洋物种，从而评估海洋丰度监测的价值？

## 缩略语

| 缩略语 | 含义 |
|---|---|
| AGB | 地上生物量（Above-ground biomass） |
| AOPC | 气候大气观测专家组（Atmospheric Observation Panel for Climate） |
| BII | 生物多样性完整性指数（Biodiversity Intactness Index） |
| BioEco | GOOS 生物与生态系统专家组（GOOS Biology and Ecosystems panel） |
| BMD | Biodiversity Meets Data（地平线欧洲项目） |
| C3S | 哥白尼气候变化服务（Copernicus Climate Change Service） |
| CAPTAIN | 基于人工智能的保护区优先排序（Conservation Area Prioritization Through Artificial Intelligence） |
| CBD | 生物多样性公约（Convention on Biological Diversity） |
| CDR | 气候数据记录（Climate data record） |
| CDS | 气候数据存储库（Climate Data Store） |
| CEOS | 地球观测卫星委员会（Committee on Earth Observation Satellites） |
| CGMS | 气象卫星协调组（Coordination Group for Meteorological Satellites） |
| CLMS | 哥白尼陆地监测服务（Copernicus Land Monitoring Service） |
| CMEMS | 哥白尼海洋环境监测服务（Copernicus Marine Environment Monitoring Service） |
| CPR | 连续浮游生物记录仪（Continuous Plankton Recorder） |
| DOPA | 保护区数字观测站（Digital Observatory for Protected Areas，JRC） |
| EBOCC | 欧洲生物多样性观测协调中心（European Biodiversity Observation Coordination Centre） |
| EBV | 基本生物多样性变量（Essential Biodiversity Variable） |
| ECV | 基本气候变量（Essential Climate Variable） |
| EEA | 欧洲环境署（European Environment Agency） |
| eMoF | 扩展的测量或事实（Extended MeasurementOrFact，Darwin Core 扩展） |
| EMODnet | 欧洲海洋观测与数据网络（European Marine Observation and Data Network） |
| EOV | 基本海洋变量（Essential Ocean Variable） |
| EQR | 生态质量比（Ecological Quality Ratio） |
| ESA CCI | 欧洲航天局气候变化倡议（European Space Agency Climate Change Initiative） |
| EUNIS | 欧洲自然信息系统（European Nature Information System） |
| FAPAR | 被吸收的光合有效辐射比例（Fraction of absorbed photosynthetically active radiation） |
| FOO | 海洋观测框架（Framework for Ocean Observing） |
| GBF | 昆明－蒙特利尔全球生物多样性框架（Kunming-Montreal Global Biodiversity Framework） |
| GBIF | 全球生物多样性信息设施（Global Biodiversity Information Facility） |
| GBiOS | 全球生物多样性观测系统（Global Biodiversity Observing System） |
| GCOS | 全球气候观测系统（Global Climate Observing System） |
| GEO BON | 地球观测组织生物多样性观测网络（Group on Earth Observations Biodiversity Observation Network） |
| GOOS | 全球海洋观测系统（Global Ocean Observing System） |
| HMSC | 物种群落分层建模（Hierarchical Modelling of Species Communities） |
| IOC | 政府间海洋学委员会（Intergovernmental Oceanographic Commission，联合国教科文组织） |
| ISC | 国际科学理事会（International Science Council） |
| KCBD | 生物多样性知识中心（Knowledge Centre for Biodiversity） |
| LAI | 叶面积指数（Leaf area index） |
| LPI | 地球生命力指数（Living Planet Index） |
| MBON | 海洋生物多样性观测网络（Marine Biodiversity Observation Network） |
| MSFD | 海洋战略框架指令（Marine Strategy Framework Directive） |
| NRR | 自然恢复条例（Nature Restoration Regulation，欧盟）2024/1991 |
| NVS | NERC 词汇服务器（NERC Vocabulary Server） |
| OBIS | 海洋生物多样性信息系统（Ocean Biodiversity Information System） |
| OOPC | 海洋观测物理与气候专家组（Ocean Observations Physics and Climate Panel） |
| OSCAR | WMO 观测系统能力分析与评估工具（WMO Observing Systems Capability Analysis and Review tool） |
| OSPAR | 保护东北大西洋海洋环境公约（Convention for the Protection of the Marine Environment of the North-East Atlantic） |
| PARC | 保护区代表性与连通性指数（Protected Area Representativeness and Connectedness indices） |
| PECBMS | 泛欧常见鸟类监测计划（Pan-European Common Bird Monitoring Scheme） |
| ProtConn | 保护区连通指数（Protected Connected index） |
| SCANS | 欧洲大西洋水域和北海小型鲸类调查（Small Cetaceans in European Atlantic waters and the North Sea） |
| SDM | 物种分布模型（Species distribution model） |
| SHI | 物种生境指数（Species Habitat Index） |
| SST | 海表温度（Sea surface temperature） |
| TOPC | 气候陆地观测专家组（Terrestrial Observation Panel for Climate） |
| TRL | 技术成熟度等级（Technology readiness level） |
| UNEP | 联合国环境规划署（United Nations Environment Programme） |
| UNFCCC | 联合国气候变化框架公约（United Nations Framework Convention on Climate Change） |
| VRE | 虚拟研究环境（Virtual Research Environment） |
| WFD | 水框架指令（Water Framework Directive） |
| WMO | 世界气象组织（World Meteorological Organization） |

## 数据集

| 数据集 | 提供方 | 内容与覆盖范围 | 访问网址 | 许可 |
|---|---|---|---|---|
| EBV Data Portal datasets | GEO BON / iDiv | 截至 2026 年 12 月 21 日共 60 个 EBVCube netCDF 数据集；无一归入“物种丰度” | https://portal.geobon.org/datasets | 多数为 CC BY 4.0；部分为 CC BY-NC 或 CC BY-NC-SA |
| Nocturnal bird migration across western Europe (portal id 42) | GEO BON EBV Data Portal | 基于雷达的鸟类迁徙数据，2018 年；归入群落丰度类 | https://portal.geobon.org/datasets | CC BY 4.0 |
| eBird Status and Trends, Data Version 2023 | Cornell Lab of Ornithology | 全球鸟类每周相对丰度，约 3 km 分辨率；趋势数据仍为 2022 年版 | https://science.ebird.org/es/status-and-trends/data-access/ebird-status-data-version-2023 | 需访问密钥；非商业条款（未经核实） |
| EU Common Bird Index | PECBMS / EEA | 168 种欧盟常见鸟类，1990–2023 年，另有 1990–2024 年数据集（2026 年 6 月） | https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe | EEA 再利用条款（未经核实） |
| EU Grassland Butterfly Index | eBMS / Butterfly Conservation Europe | 17 种草地蝴蝶，22 个国家，1991–2024 年 | https://zenodo.org/records/18414228 | 未检查 |
| Living Planet Index database | ZSL / WWF | 脊椎动物种群时间序列，1970–2020 年 | https://www.livingplanetindex.org (unverified URL) | 非商业条款（未经核实） |
| BioTIME 2.0 | University of St Andrews | 约 1200 万条记录，708 项研究，56,400 个分类单元 | https://biotime.st-andrews.ac.uk (unverified URL) | 论文为 CC BY；各研究数据许可不一（未经核实） |
| RAM Legacy Stock Assessment Database v4.66 | RAM Legacy | 全球已评估鱼类种群 | https://zenodo.org/records/14043031 | CC BY 4.0 |
| ICES DATRAS | ICES | 东北大西洋拖网调查 | https://datras.ices.dk (unverified URL) | ICES 数据政策（未经核实） |
| SCANS-IV estimates and density models | SCANS-IV consortium / TiHo Hannover | 鲸类丰度与密度，欧洲大西洋海域，2022 年夏季 | https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022 | 报告；数据需申请（未经核实） |
| OSPAR Common Indicator M-3 | OSPAR Commission | 灰海豹与斑海豹的丰度和分布，QSR 2023 | https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/ | OSPAR 条款（未经核实） |
| CPR zooplankton (DASSH) | Marine Biological Association | 约 240 万条出现记录，299 个分类单元，1958 年以来的北大西洋 | https://obis.org/dataset/10134dbd-457e-4a97-9a89-b4e9f81482ca | 大西洋数据许可未检查；太平洋 CPR 为 CC BY-NC 4.0 |
| EMODnet gridded copepod abundance | EMODnet Biology | 网格化 CPR 桡足类丰度，东北大西洋 | https://emodnet.ec.europa.eu/en/use-case/operational-zooplankton-data-service-long-term-monitoring-programme | EMODnet 开放条款（未经核实） |
| GBIF and B-Cubed occurrence cubes | GBIF / B-Cubed | 分类单元 × 网格 × 时间的计数，可附带更高分类阶元的调查努力量计数 | https://www.gbif.org/occurrence-cubes | 记录许可为 CC0、CC BY、CC BY-NC |
| OBIS occurrences with eMoF | OBIS (IOC-UNESCO IODE) | 海洋出现记录及关联的丰度、生物量和调查努力量测量数据 | https://obis.org | 按数据集分别为 CC0、CC BY、CC BY-NC |
| EuropaBON EBV descriptions | EuropaBON | 按领域和类别划分的 84 项 EBV 定义与说明表 | https://github.com/EuropaBON/EBV-Descriptions/wiki | 未检查 |
| EuropaBON D4.1 table | EuropaBON | 70 项 EBV，含指标、分辨率、范围和政策标签 | https://doi.org/10.3897/arphapreprints.e102530 | 开放预印本 |
| EuropaBON EBV workflow templates | EuropaBON | 297 页，涵盖各 EBV 的数据与建模工作流 | https://zenodo.org/records/10680436 | 按 Zenodo 记录 |
| Santana et al. 2025 supplement | Santana et al. | 48 项 EBV × 各项举措 × 各国缺口评分 | https://doi.org/10.1111/conl.13134 | CC BY |
| GCOS ECV Requirements 2022 (GCOS-245) | GCOS / WMO | 各 ECV 产品的目标值、突破值、阈值 | https://oceanrep.geomar.de/id/eprint/57694/1/GCOS-245_2022_GCOS_ECVs_Requirements.pdf | WMO 出版物条款 |
| CEOS/CGMS CDR Inventory | CEOS/CGMS WGClimate | 1,304 个气候数据记录（2025 年）及缺口分析 | https://climatemonitoring.info/ecvinventory/ | 开放 |
| ESA CCI datasets (land cover, biomass, fire, ocean colour, SST, soil moisture) | ESA CCI / C3S | 全球 ECV 气候数据记录 | https://climate.esa.int/en/data/ | 多数为 CC BY 4.0（未经核实） |
| Copernicus Marine ocean colour and biogeochemistry | CMEMS | 叶绿素、氧、营养盐和浮游生物产品，全球与欧洲范围 | https://marine.copernicus.eu | Copernicus Marine 许可，免费（未经核实） |
| GOOS EOV specification sheets 2026 | GOOS | 各 EOV 的要求（GOOS-318 至 GOOS-334，海洋哺乳动物为草案） | https://oceanexpert.org/doclist/168 | 未说明 |
| GOOS BioEco Portal | GOOS / OBIS | 按 EOV 标注的持续性生物监测项目元数据 | https://bioeco.goosocean.org/ | 开放 |
| Map of Life indicators | Map of Life | 各物种和各国的 SHI、SPI 及物种信息指数 | https://mapoflife.ai/org/indicators/shi | Map of Life 条款 |
| JRC DOPA ProtConn | JRC | 各国保护地连通性，10 km 扩散距离 | https://dopa.jrc.ec.europa.eu/dopa/data-and-maps | 开放，DOPA 条款 |
| Ward et al. 2020 connectivity data | Ward et al. | 通过完整陆地实现的保护地结构连通性 | https://doi.org/10.1038/s41467-020-18457-x | CC BY 4.0 |
| Brennan et al. 2022 connectivity data | Brennan et al. | 面向哺乳动物的保护地功能连通性 | https://zenodo.org/record/6473365 | 按 Zenodo 记录 |
| AMBER Barrier Atlas | AMBER consortium | 36 个欧洲国家至少 120 万处河道内障碍物 | https://doi.org/10.1038/s41586-020-3005-2 | 门户网址和许可未经核实 |
| MUR SST L4 analysis (GHRSST) | NASA JPL | 每日全球海表温度，0.01 度分辨率，2002 年至今 | https://doi.org/10.5067/GHGMR-4FJ04 | 开放（NASA 数据政策） |
| EMODnet seagrass EOV composite | EMODnet Seabed Habitats | 由调查数据和 UNEP-WCMC 数据合并而成的泛欧海草多边形与点数据 | https://emodnet.ec.europa.eu/en/seabed-habitats | 开放（按各来源条款） |
| JRC Global Surface Water | European Commission JRC | 地表水出现情况 1984–2021 年，30 m 分辨率 | https://global-surface-water.appspot.com/ | 开放，注明来源后可自由使用 |

## 网址与数据门户

| 门户 | 提供内容 | 网址 |
|---|---|---|
| GEO BON EBVs | 官方 EBV 类别、名称与定义 | https://geobon.org/ebvs/what-are-ebvs/ |
| GEO BON EBV Data Portal | EBVCube 数据集、检索与下载 | https://portal.geobon.org/ |
| BON in a Box | 从数据到 EBV 和指标的开放流水线 | https://boninabox.geobon.org/ |
| EuropaBON EBV Descriptions | 84 项欧洲 EBV 的主清单 | https://github.com/EuropaBON/EBV-Descriptions |
| EBOCC Preparatory Action (INBO) | 2026–2028 年试点的范围与 EBV | https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo |
| BMD on CORDIS | 项目事实与目标 | https://cordis.europa.eu/project/id/101181294 |
| CBD GBF indicators | 主要指标、组成指标和补充指标的元数据 | https://www.gbf-indicators.org/ |
| EEA BISE State of Nature | 《栖息地指令》第 17 条评估结果 | https://biodiversity.europa.eu/europes-biodiversity/state-of-nature |
| GCOS ECVs | ECV 清单与要求页面 | https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables |
| GCOS ECV Rationalization | 2028 年清单修订的进展 | https://gcos.wmo.int/node/24967 |
| WMO OSCAR | 观测要求与卫星能力 | https://space.oscar.wmo.int/ |
| CEOS/CGMS ECV and CDR Inventory | 气候数据记录与缺口分析 | https://climatemonitoring.info/ecvinventory/ |
| ESA CCI Open Data Portal | 卫星 ECV 气候数据记录 | https://climate.esa.int/en/data/ |
| Copernicus Climate Data Store | C3S ECV 产品 | https://cds.climate.copernicus.eu |
| Copernicus Marine Data Store | CMEMS 海洋产品 | https://data.marine.copernicus.eu |
| Copernicus Land Monitoring Service | 土地覆盖、植被和水体图层 | https://land.copernicus.eu |
| GOOS EOVs | EOV 清单与专家组 | https://goosocean.org/what-we-do/framework/essential-ocean-variables/ |
| OceanExpert EOV sheets | GOOS 规范说明表 | https://oceanexpert.org/doclist/168 |
| GOOS BioEco Portal | 生物监测项目元数据 | https://bioeco.goosocean.org/ |
| EOV Metadata Application | 提交 BioEco 项目元数据 | https://eovmetadata.obis.org/ |
| OBIS | 海洋生物多样性数据、制图工具与手册 | https://obis.org |
| EOV data-management guide | 如何向 OBIS 发布 EOV 数据 | https://iobis.github.io/eov-data-management/ |
| OceanOPS GOOS report | 观测网络状态 | https://www.ocean-ops.org/goosreport/ |
| Ocean Best Practices | 可检索的方法库，含按 EOV 检索 | https://search.oceanbestpractices.org/ |
| EMODnet Biology | 欧洲海洋生物多样性数据与网格化产品 | https://emodnet.ec.europa.eu/en/biology |
| Map of Life | 生物多样性指标，含 SHI 和 SPI | https://mol.org/indicators |
| JRC DOPA | 保护地指标，含 ProtConn | https://dopa.jrc.ec.europa.eu/dopa/data-and-maps |
| CAPTAIN project | 代码、论文与教程 | https://github.com/captain-project |

## API 与网络服务

| 服务 | 端点 | 返回内容 | 访问与许可 |
|---|---|---|---|
| GEO BON EBV Data Portal API | `https://portal.geobon.org/api/v1/datasets` | EBV 数据集的 JSON 列表，含类别、名称、覆盖范围和许可（2026 年 12 月 21 日共 60 个） | 开放，无需密钥；已核实 |
| GEO BON EBV classes | `https://portal.geobon.org/api/v1/ebv` | EBV 类别与名称的 JSON 列表 | 开放 |
| ebvcube (R) | `ebv_download()`, `ebv_read()` | 下载、读取和写入 EBVCube netCDF | CRAN，开源 |
| ebirdst (R) | `ebirdst_download_status()` | eBird 相对丰度栅格 | 免费访问密钥 |
| GBIF occurrence API | `https://api.gbif.org/v1/occurrence/search` | JSON 格式的出现记录与分面计数 | 开放；适用记录许可（端点未经核实） |
| GBIF occurrence-cube SQL download | `https://api.gbif.org/v1/occurrence/download/request/sql` | 分类单元 × 网格 × 时间立方体 CSV | 需免费 GBIF 账户（路径未经核实） |
| OBIS API v3 | `https://api.obis.org/v3/occurrence` (also `/checklist`, `/dataset`, `/mof`) | JSON 格式的海洋出现记录，可附带 eMoF | 开放，无需密钥（参数未经核实） |
| OBIS occurrence grid | `https://api.obis.org/v3/occurrence/grid/{precision}?scientificname=…&startdate=…&geometry=…` | 带记录数 n 的 GeoJSON geohash 网格单元 | 开放，无需密钥；2026 年 12 月 21 日已核实（用于地图和缺口示例） |
| NOAA CoastWatch ERDDAP, MUR SST | `https://coastwatch.pfeg.noaa.gov/erddap/griddap/jplMURSST41.csv?analysed_sst[(last)][(52.0):50:(56.0)][(2.0):50:(8.0)]` | 每日 0.01 度 SST 分析的 CSV（或 netCDF、JSON）子集 | 开放，无需密钥；2026 年 12 月 21 日已核实 |
| NASA GIBS WMTS | `https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/{layer}/default/{time}/{tileMatrixSet}/{z}/{y}/{x}.png` | 卫星 ECV 产品（SST、叶绿素、海冰、土地覆盖、LAI、NDVI）的地图瓦片 | 开放，无需密钥；2026 年 12 月 21 日已核实（用于地图） |
| GBIF maps API | `https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}@1x.png?taxonKey=…&style=…` | 按分类单元生成的出现密度地图瓦片 | 开放，无需密钥；2026 年 12 月 21 日已核实（用于地图） |
| EMODnet Seabed Habitats WMS | `https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wms` | 海草 EOV 合成图层与 EUSeaMap 栖息地图层 | 开放；2026 年 12 月 21 日已核实（用于地图） |
| EMODnet Biology / VLIZ WMS | `https://geo.vliz.be/geoserver/wms` | 网格化底栖生物丰度产品与 Marine Regions 边界 | 开放；2026 年 12 月 21 日已核实（用于地图） |
| EEA Natura 2000 WMS | `https://bio.discomap.eea.europa.eu/arcgis/services/ProtectedSites/Natura2000Sites/MapServer/WMSServer` | Natura 2000 站点边界 | 开放；2026 年 12 月 21 日已核实（用于地图） |
| NERC Vocabulary Server | `https://vocab.nerc.ac.uk/collection/EXV/current/` | 基本变量的 SKOS 术语，含 EOV 标识符 | 开放（许可未经核实） |
| EMODnet Biology ERDDAP | `https://erddap.emodnet.eu/erddap/` | 网格化和表格化的生物学产品 | 开放（未经核实） |
| ICES DATRAS web service | `https://datras.ices.dk/WebServices/DATRASWebService.asmx` | 拖网捕捞、体长和年龄记录 | 开放，ICES 数据政策（未经核实） |
| Copernicus Climate Data Store API | `https://cds.climate.copernicus.eu/api` via cdsapi 0.7.7 or later | GRIB、NetCDF 或 zip 格式的 ECV 产品 | 需 ECMWF 账户和令牌；须接受数据集许可（路径未经核实） |
| Copernicus Marine Toolbox | `copernicusmarine` v2 (`subset`, `open_dataset`, `get`, `describe`) | CMEMS 产品的 NetCDF 或 Zarr 子集 | 免费注册 |
| ESA CCI OpenSearch and THREDDS | `https://archive.opensearch.ceda.ac.uk/opensearch/`; `https://data.cci.ceda.ac.uk/thredds/` | 数据集检索；WMS、WCS 和 OPeNDAP 访问 | 开放（端点未经核实） |
| WMO OSCAR requirements | `https://space.oscar.wmo.int/requirements/view/{id}` | 各变量的目标值、突破值、阈值表 | 开放网页视图；编程 API 未经核实 |
| JRC DOPA REST | `https://rest-services.jrc.ec.europa.eu/services/d6dopa/dopa_42/get_dopa_country_all_inds?format=json` | 各国指标，含 protconn | 开放；版本段会变化（未经核实） |
| Zenodo REST | `https://zenodo.org/api/records/14043031` and `https://zenodo.org/api/records/10680436` | 记录元数据与文件（RAM Legacy、EuropaBON 模板） | 开放；按记录许可 |
| GOOS BioEco Portal | 未确认 | 不适用 | 未发现公开 API |

## 参考文献

- Belletti, B. et al. (2020). More than one million barriers fragment Europe's rivers. *Nature* 588: 436–441. https://doi.org/10.1038/s41586-020-3005-2
- Bennett, J.R. et al. (2018). Value of information for monitoring decisions under limited budgets. *Journal of Applied Ecology*. https://gilbert.eeb.utoronto.ca/files/2019/11/Bennett_et_al-2018-Journal_of_Applied_Ecology.pdf （标题和 DOI 10.1111/1365-2664.13132 未经核实）
- Bojinski, S., Verstraete, M., Peterson, T.C., Richter, C., Simmons, A., Zemp, M. (2014). The concept of Essential Climate Variables in support of climate research, applications, and policy. *Bulletin of the American Meteorological Society* 95(9): 1431–1443. https://doi.org/10.1175/BAMS-D-13-00047.1
- Bolam, F.C. et al. (2019). Using the value of information to improve conservation decision making. *Biological Reviews*. https://pubs.usgs.gov/publication/70202936
- Brennan, A., Naidoo, R., Greenstreet, L., Mehrabi, Z., Ramankutty, N., Kremen, C. (2022). Functional connectivity of the world's protected areas. *Science* 376(6597). https://vivo.colorado.edu/display/pubid_327643
- Buchwitz, M. (n.d.). GCOS atmosphere breakout v3 (presentation, ESA CCI). https://www.climate.esa.int/documents/1938/Buchwitz_GCOS-Atmos-breakout_v3.pdf
- Buckland, S.T., Anderson, D.R., Burnham, K.P., Laake, J.L., Borchers, D.L., Thomas, L. (2001). *Introduction to Distance Sampling: Estimating Abundance of Biological Populations*. Oxford University Press. https://global.oup.com/academic/product/introduction-to-distance-sampling-9780198509271
- Buschke, F.T., Hagan, J.G., Santini, L., Coetzee, B.W.T. (2021). Random population fluctuations bias the Living Planet Index. *Nature Ecology & Evolution* 5: 1145–1152. https://doi.org/10.1038/s41559-021-01494-0
- CBD (2025). Decision 16/31: Monitoring framework for the Kunming-Montreal Global Biodiversity Framework. CBD/COP/DEC/16/31, adopted 27 February 2025, reissued 3 June 2025. https://www.cbd.int/doc/decisions/cop-16/cop-16-dec-31-en.pdf
- CBD (n.d.). GBF Target 3. https://www.cbd.int/gbf/targets/3
- CEOS/CGMS (2026). Space Agencies' Response to the 2022 GCOS Implementation Plan, v1.2 (May 2026). https://ceos.org/document_management/Working_Groups/WGClimate/Documents/Space_Agency_Response_GCOS-IP_2024_v1.2_May2026.pdf
- CEOS/CGMS WGClimate (2024). Coordinated Action Plan 2024 v2. https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_CoordinatedActionPlan_2024_v2.pdf
- CEOS/CGMS WGClimate (2024). ECV-Inventory Gap Analysis Report V1.0. https://ceos.org/document_management/Working_Groups/WGClimate/Documents/WGClimate_ECV-Inventory_Gap_Analysis_Report_V1.0.pdf
- CEOS/CGMS/GEO (2026). Submission to UNFCCC Earth Information Day 2026. https://unfccc.int/sites/default/files/resource/CEOS_CGMS_GEO_EID%202026.pdf
- Chao, A. (1984). Nonparametric estimation of the number of classes in a population. *Scandinavian Journal of Statistics* 11(4): 265–270. https://www.jstor.org/stable/4615964
- Collen, B., Loh, J., Whitmee, S., McRae, L., Amin, R., Baillie, J.E.M. (2009). Monitoring change in vertebrate abundance: the Living Planet Index. *Conservation Biology* 23(2): 317–327. https://doi.org/10.1111/j.1523-1739.2008.01117.x （DOI 未重新核实）
- Cornell Lab of Ornithology: Fink, D. et al. (2025). eBird Status and Trends, Data Version 2023. https://doi.org/10.2173/WZTW8903
- van der Wel, N., Bombelli, A. (2026). The Global Climate Observing System (GCOS) and the Global Cryosphere Watch (GCW). WGMS General Assembly, Zurich, 18 June 2026 (slides). https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf
- Dornelas, M. et al. (2025). BioTIME 2.0: expanding and improving a database of biodiversity time series. *Global Ecology and Biogeography* 34(5): e70003. https://doi.org/10.1111/geb.70003
- EEA (2026). Common bird index in Europe (indicator). https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe
- EEA and FOEN (2011). Landscape fragmentation in Europe. EEA Report 2/2011. https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download
- EuropaBON (2024). EBV workflow templates (EBV workflow workshop, 22–24 February 2023). Zenodo. https://doi.org/10.5281/zenodo.10680436
- EuropaBON (2024). EBV-Descriptions wiki, Master EBV List. https://github.com/EuropaBON/EBV-Descriptions/wiki
- European Commission (2017). Commission Decision (EU) 2017/848 on good environmental status criteria （未获取全文）. https://eur-lex.europa.eu/eli/dec/2017/848/oj
- European Commission (2025). Implementing Regulation (EU) 2025/912 on the format of national restoration plans. https://eur-lex.europa.eu/eli/reg_impl/2025/912/oj/eng
- European Union (2024). Regulation (EU) 2024/1991 of 24 June 2024 on nature restoration. https://eur-lex.europa.eu/eli/reg/2024/1991/oj
- Fernández, N., Ferrier, S. et al. (2020). Essential Biodiversity Variables: integrating in-situ observations and remote sensing through modeling. In Cavender-Bares, J., Gamon, J.A., Townsend, P.A. (eds), *Remote Sensing of Plant Biodiversity*. Springer, 485–501. https://doi.org/10.1007/978-3-030-33157-3_18
- Fink, D. et al. (2023). A double machine learning trend model for citizen science data. *Methods in Ecology and Evolution*. https://doi.org/10.1111/2041-210X.14186
- Fiske, I., Chandler, R. (2011). unmarked: an R package for fitting hierarchical models of wildlife occurrence and abundance. *Journal of Statistical Software* 43(10): 1–23. https://doi.org/10.18637/jss.v043.i10
- GCOS (2022). The 2022 GCOS ECVs Requirements (GCOS-245). WMO, Geneva. https://oceanrep.geomar.de/id/eprint/57694/1/GCOS-245_2022_GCOS_ECVs_Requirements.pdf
- GCOS (2022). The 2022 GCOS Implementation Plan (GCOS-244). WMO, Geneva. https://library.wmo.int/records/item/58104 （记录 ID 未经核实）
- GCOS (2025). Decision 7.9.1 of SC-31: update of GCOS-245. https://gcos.wmo.int/sites/default/files/dec_7.9.1_sc-31_update-gcos245.pdf
- GCOS (2026). ECV Rationalization (web page, updated 29 November 2026). https://gcos.wmo.int/node/24967
- GCOS (2026). Essential Climate Variables and ECV requirement pages. https://gcos.wmo.int/site/global-climate-observing-system-gcos/essential-climate-variables
- GCOS and GOOS (2026). Earth Information Day 2026 presentation. https://unfccc.int/sites/default/files/resource/GCOS_GOOS_EID%202026.pdf
- GEO BON (accessed 21 December 2026). What are EBVs? https://geobon.org/ebvs/what-are-ebvs/
- GEO BON (n.d.). EML-EBV metadata profile. https://geobon.org/terms/eml-ebv-profile.html
- GEO BON (n.d., c. 2021–2022). GEO BON indicators for the post-2020 global biodiversity framework. CBD information document. https://www.cbd.int/doc/c/815b/9afa/941a22fc6c8760acbf3ab6a3/geobon-headline-indicators-en.pdf
- Gilles, A. et al. (2023). Estimates of cetacean abundance in European Atlantic waters in summer 2022 from the SCANS-IV aerial and shipboard surveys. Final report. https://tethys.pnnl.gov/publications/estimates-cetacean-abundance-european-atlantic-waters-summer-2022-scans-iv-aerial
- Gilles, A. et al. (2025). Spatial models of cetacean density in European Atlantic waters based on SCANS-IV, summer 2022. https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022
- Giuliani, G. et al. (2020). Essential Variables for Environmental Monitoring: What Are the Possible Contributions of Earth Observation Data Cubes? *Data* 5(4): 100. https://doi.org/10.3390/data5040100
- Gonzalez, A. et al. (2023). A global biodiversity observing system to unite monitoring and guide action. *Nature Ecology & Evolution* 7: 1947–1952. https://doi.org/10.1038/s41559-023-02171-0
- Gonzalez, A. et al. (2026). BON in a Box: an open and collaborative platform for biodiversity monitoring, indicator calculation, and reporting. *BioScience* 76(4): 345–358. https://academic.oup.com/bioscience/article/76/4/345/8424339
- GOOS (2016). GOOS Biology and Ecosystems panel information document for CBD MCBOM-2016. https://www.cbd.int/doc/meetings/mar/mcbom-2016-01/information/mcbom-2016-01-inf-05-en.pdf
- GOOS (2026). EOV Specification Sheet: Marine Mammal Abundance and Distribution, draft v2.1 (June 2026). Sutaria, D., Simmons, S. et al. (eds). https://oceanexpert.org/document/36266
- GOOS (2026). EOV Specification Sheets collection, GOOS-318 to GOOS-334. OceanExpert. https://oceanexpert.org/doclist/168
- GOOS (2026). Essential Ocean Variables (web page). https://goosocean.org/what-we-do/framework/essential-ocean-variables/
- Gregory, R.D. et al. (2005). Developing indicators for European birds. *Philosophical Transactions of the Royal Society B* 360: 269–288. https://doi.org/10.1098/rstb.2004.1602 （DOI 未重新核实）
- Hedley, S.L., Buckland, S.T. (2004). Spatial models for line transect sampling. *Journal of Agricultural, Biological, and Environmental Statistics* 9(2): 181–199. https://doi.org/10.1198/1085711043578 （DOI 未重新核实）
- Hughes, A.C. et al. (2021). Sampling biases shape our view of the natural world. *Ecography* 44: 1259–1269. https://doi.org/10.1111/ecog.05926
- INBO (2026). Preparatory Action project for an EU Biodiversity Observation Coordination Centre (EBOCC), EC-ENV/2025/OP/0021. https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo
- INBO (n.d.). Design of data and indicator robustness measures. https://www.vlaanderen.be/inbo/publicaties/design-of-data-and-indicator-robustness-measures
- Isaac, N.J.B. et al. (2020). Data integration for large-scale models of species distributions. *Trends in Ecology & Evolution* 35(1): 56–67. https://doi.org/10.1016/j.tree.2019.08.006
- Jaeger, J.A.G. (2000). Landscape division, splitting index, and effective mesh size: new measures of landscape fragmentation. *Landscape Ecology* 15: 115–130. https://doi.org/10.1023/A:1008129329289 （DOI 未重新核实）
- Jetz, W., McGeoch, M.A., Guralnick, R. et al. (2019). Essential biodiversity variables for mapping and monitoring species populations. *Nature Ecology & Evolution* 3: 539–551. https://doi.org/10.1038/s41559-019-0826-1
- JPL MUR MEaSUREs Project (2015). GHRSST Level 4 MUR Global Foundation Sea Surface Temperature Analysis, version 4.1. PO.DAAC. https://doi.org/10.5067/GHGMR-4FJ04
- Junker, J., Beja, P., Brotons, L. et al. (2023). D4.1 List and specifications of EBVs and EESVs for a European wide biodiversity observation network. *ARPHA Preprints* 4: e102530. https://doi.org/10.3897/arphapreprints.e102530
- Kissling, W.D. et al. (2026). Building the backbone for Europe's biodiversity monitoring. *Nature Reviews Biodiversity*. https://doi.org/10.1038/s44358-026-00140-6
- Kissling, W.D., Ahumada, J.A., Bowser, A. et al. (2018). Building essential biodiversity variables (EBVs) of species distribution and abundance at a global scale. *Biological Reviews* 93(1): 600–625. https://doi.org/10.1111/brv.12359
- Landau, V.A., Shah, V.B., Anantharaman, R., Hall, K.R. (2021). Omniscape.jl: Software to compute omnidirectional landscape connectivity. *Journal of Open Source Software* 6(57): 2829. https://doi.org/10.21105/joss.02829
- Lehmann, A. et al. (2020). Towards integrated essential variables for sustainability. *International Journal of Digital Earth* 13(2): 158–165. https://doi.org/10.1080/17538947.2019.1636490
- Leung, B., Hargreaves, A.L., Greenberg, D.A. et al. (2020). Clustered versus catastrophic global vertebrate declines. *Nature* 588: 267–271. https://doi.org/10.1038/s41586-020-2920-6
- Lindstrom, E., Gunn, J., Fischer, A., McCurdy, A., Glover, L.K. (2012). A Framework for Ocean Observing. UNESCO, IOC/INF-1284. https://www.jodc.go.jp/jodcweb/info/ioc_doc/INF/211260e.pdf
- Map of Life (2022). Map of Life indicators adopted in UN biodiversity framework (blog). https://www.mol.org/press-media/blog/map-of-life-indicators-adopted-in-un-biodiversity-framework
- Martín Míguez, B., Heslop, E., Bax, N. et al. (2026). GOOS Essential Ocean Variables: the backbone of a sustained and evolving global ocean observing system. *Frontiers in Marine Science* 13: 1737002. https://doi.org/10.3389/fmars.2026.1737002
- Masó, J., Serral, I., Domingo-Marimon, C., Zabala, A. (2020). Earth observations for sustainable development goals monitoring based on essential variables and driver-pressure-state-impact-response indicators. *International Journal of Digital Earth* 13(2): 217–235. https://doi.org/10.1080/17538947.2019.1576787
- Maxwell, S.L. et al. (2015). How much is new information worth? Evaluating the financial benefit of resolving management uncertainty. *Journal of Applied Ecology* 52: 12–20. https://pubs.usgs.gov/publication/70138833
- Meyer, C., Kreft, H., Guralnick, R., Jetz, W. (2015). Global priorities for an effective information basis of biodiversity distributions. *Nature Communications* 6: 8221. https://doi.org/10.1038/ncomms9221
- Miller, D.L. et al. (2013). Spatial models for distance sampling data: recent developments and future directions. *Methods in Ecology and Evolution* 4: 1001–1010. https://doi.org/10.1111/2041-210X.12105 （DOI 未重新核实）
- Miloslavich, P., Bax, N.J., Simmons, S.E. et al. (2018). Essential ocean variables for global sustained observations of biodiversity and ecosystem changes. *Global Change Biology* 24(6): 2416–2433. https://doi.org/10.1111/gcb.14108
- Moersberger, H. et al. (2024). Biodiversity monitoring in Europe: User and policy needs. *Conservation Letters* 17(5): e13038. https://doi.org/10.1111/conl.13038
- Morán-Ordóñez, A., Blasi, M., Santana, J., Beja, P. et al. (2026). Europe's bottlenecks to the operationalisation of Essential Biodiversity Variables for Environmental Policy Support. Springer Nature journal (ISSN 2731-4243). https://doi.org/10.1038/s44185-026-00147-4 (JRC147547: https://publications.jrc.ec.europa.eu/repository/handle/JRC147547)
- Muller-Karger, F.E., Miloslavich, P., Bax, N.J. et al. (2018). Advancing marine biological observations and data requirements of the complementary Essential Ocean Variables (EOVs) and Essential Biodiversity Variables (EBVs) frameworks. *Frontiers in Marine Science* 5: 211. https://doi.org/10.3389/fmars.2018.00211
- Navarro, L.M. et al. (2017). Monitoring biodiversity change through effective global coordination. *Current Opinion in Environmental Sustainability* 29: 158–169. https://doi.org/10.1016/j.cosust.2018.02.005
- Newbold, T. et al. (2016). Has land use pushed terrestrial biodiversity beyond the planetary boundary? A global assessment. *Science* 353: 288–291. https://doi.org/10.1126/science.aaf2201
- OSPAR Commission (2023). Seal abundance and distribution (Common Indicator M-3), Quality Status Report 2023. https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/
- Ovaskainen, O. et al. (2017). How to make more out of community data? A conceptual framework and its implementation as models and software. *Ecology Letters* 20: 561–576. https://doi.org/10.1111/ele.12757 （DOI 未重新核实）
- Pereira, H.M., Ferrier, S., Walters, M. et al. (2013). Essential Biodiversity Variables. *Science* 339(6117): 277–278. https://doi.org/10.1126/science.1229931
- Proença, V. et al. (2017). Global biodiversity monitoring: From data sources to Essential Biodiversity Variables. *Biological Conservation* 213: 256–263. https://doi.org/10.1016/j.biocon.2016.07.014
- RAM Legacy Stock Assessment Database (2024). Version 4.66, assessment-only. Zenodo. https://doi.org/10.5281/zenodo.14043031
- Reyers, B. et al. (2017). Essential Variables help to focus Sustainable Development Goals monitoring. *Current Opinion in Environmental Sustainability* 26–27: 97–105. https://doi.org/10.1016/j.cosust.2017.05.003
- Royle, J.A. (2004). N-mixture models for estimating population size from spatially replicated counts. *Biometrics* 60: 108–115. https://doi.org/10.1111/j.0006-341X.2004.00142.x （DOI 未重新核实）
- Santana, J., Porto, M., Morán-Ordóñez, A. et al. (2025). Large Biodiversity Monitoring Gaps Remain Across Europe. *Conservation Letters* 18(5): e13134. https://doi.org/10.1111/conl.13134
- Saura, S., Bertzky, B., Bastin, L., Battistella, L., Mandrici, A., Dubois, G. (2018). Protected area connectivity: Shortfalls in global targets and country-level priorities. *Biological Conservation* 219: 53–67. https://doi.org/10.1016/j.biocon.2017.12.020
- Saura, S., Pascual-Hortal, L. (2007). A new habitat availability index to integrate connectivity in landscape conservation planning: comparison with existing indices and application to a case study. *Landscape and Urban Planning* 83(2–3): 91–103. https://doi.org/10.1016/j.landurbplan.2007.03.005 （DOI 未重新核实）
- Schmeller, D.S. et al. (2017). An operational definition of essential biodiversity variables. *Biodiversity and Conservation* 26: 2967–2972. https://doi.org/10.1007/s10531-017-1386-9
- Schmucki, R. et al. (2016). A regionally informed abundance index for supporting integrative analyses across butterfly monitoring schemes. *Journal of Applied Ecology* 53: 501–510. https://doi.org/10.1111/1365-2664.12561 （DOI 未重新核实）
- Silvestro, D., Goria, S., Sterner, T., Antonelli, A. (2022). Improving biodiversity protection through artificial intelligence. *Nature Sustainability* 5: 415–424. https://doi.org/10.1038/s41893-022-00851-6 (含监测结果的预印本：https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full )
- Skidmore, A.K. et al. (2021). Priority list of biodiversity metrics to observe from space. *Nature Ecology & Evolution* 5: 896–906. https://doi.org/10.1038/s41559-021-01451-x
- van Swaay, C. et al. (2025, 2026). EU Grassland Butterfly Index 1991–2023 and 1991–2024, technical reports. Zenodo. https://zenodo.org/records/17174718 and https://zenodo.org/records/18414228
- Umweltbundesamt (2026). EU Biodiversity Observation Coordination Center (EBOCC), news of 10 February 2026. https://www.umweltbundesamt.at/en/news260210-eu-biodiversity-observation-coordination-center
- Ward, M. et al. (2020). Just ten percent of the global terrestrial protected area network is structurally connected via intact land. *Nature Communications* 11: 4563. https://doi.org/10.1038/s41467-020-18457-x
- WWF (2024). Living Planet Report 2024 press release: wildlife population sizes decline 73% on average. https://www.worldwildlife.org/news/press-releases/wildlife-population-sizes-decline-73-on-average-but-tiger-elephant-turtle-and-tuna-recoveries-offer-hope/
