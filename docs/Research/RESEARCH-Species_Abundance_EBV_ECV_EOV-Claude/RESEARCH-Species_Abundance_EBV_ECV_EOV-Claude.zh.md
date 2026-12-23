# 物种丰度仍是生物多样性缺失的基本变量

截至 2026 年 12 月 21 日，GEO BON 的物种丰度 EBV 已有明确定义，但仍然是空白：对 EBV 数据门户的实时查询返回 **60 个数据集，没有一个归入"物种丰度（Species abundances）"** ([EBV Data Portal API](https://portal.geobon.org/api/v1/datasets))。个别类群的丰度本身已有较好的测量。欧盟农田鸟类在 **1990 年至 2023 年间下降了 42%** ([EEA](https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe))，SCANS-IV 在 2022 年统计到欧洲大西洋水域约有 **140 万头鲸豚类** ([TiHo](https://www.tiho-hannover.de/en/universitaet/aktuelles-veroeffentlichungen/news/detail/aktuelle-zaehlungen-14-millionen-wale-delfine-und-schweinswale-im-europaeischen-atlantik))。这些数字以指标和调查估算的形式存在，而不是网格化、经空缺填补的 EBV 数据立方体。三个基本变量框架在性质上并不一致。GCOS 为 **55 个 ECV** 设定了数值化的目标（Goal）、突破（Breakthrough）和阈值（Threshold）要求，其中没有一个涵盖动物丰度。GOOS 有 **36 个 EOV**，并于 2026 年末重新发布了生物学规范表，分为理想、期望和最低三个层级。GEO BON 有 **6 个类别和 21 个 EBV 名称**，但没有设定数值化的精度目标。欧洲正在把优先排序转化为实践。EuropaBON 的清单从 **70 个增至 84 个 EBV**。2025 年的一篇空缺分析论文发现，**48 个基于实地数据的 EBV 中有 79%** 的跨国数据覆盖的国家不足 70% ([Santana et al. 2025](https://doi.org/10.1111/conl.13134))。一项欧盟筹备行动（2026–2028 年）目前正在落实一小组 EBV，涉及陆地生境、淡水底栖无脊椎动物、淡水生境、海草、海洋哺乳动物和传粉者 ([INBO](https://www.vlaanderen.be/inbo/en-GB/projects/ebocc-evinbo))。这一组与生物多样性遇见数据（Biodiversity Meets Data，BMD）的优先事项高度吻合。由此带来的实际后果是：物种丰度的监测空缺分析必须首先在三种表述需求的方式之间进行转换。本报告提出了具体做法：三层空缺分析方法、随可用数据分级的精度层级、将连通性作为分层的基本变量处理，以及采用 CAPTAIN 式模拟来评估监测的价值。

## 如何阅读本报告

本报告基于 2026 年 12 月 21 日整理的六份研究笔记以及此前一项海洋哺乳动物 EBV 研究。带有行内引用的陈述是经所引来源核实的事实。以 **推论：** 开头的段落或句子是作者基于这些事实的推理。以 **建议：** 开头的段落是新的构想，并非已发布的标准。标有 **（未经核实）** 的条目来自背景知识或搜索摘要，研究笔记无法对照一手来源加以确认；再次使用前请先核对。凡来源之间存在冲突，则同时给出两个数值。

物种目录于 2026 年 12 月 23 日新增，依据另外四份研究笔记，分别涉及海洋哺乳动物和海龟、鸟类、鱼类和海洋无脊椎动物，以及陆地和淡水物种。其中部分来源仅查阅了摘要、机构网页或新闻稿；笔记中注明了具体是哪些。

## 主要发现

- 物种丰度 EBV 被定义为"针对某一物种类群的全球范围、在连续的空间和时间单元上预测的个体数量"，该定义至 2026 年 12 月 21 日未变 ([GEO BON](https://geobon.org/ebvs/what-are-ebvs/))。
- EBV 数据门户上没有任何数据集使用"Species abundances"这一 EBV 名称。唯一属于丰度类型的立方体，即西欧夜间鸟类迁徙，被归入群落丰度（Community abundance） ([EBV Data Portal API](https://portal.geobon.org/api/v1/datasets))。
- EuropaBON 在 2023 年指定了 70 个 EBV，到 2024–2026 年增至 84 个。2026 年路线图以鸟类丰度为例，并提议设立欧洲生物多样性观测协调中心（EBOCC） ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530); [Kissling et al. 2026](https://doi.org/10.1038/s44358-026-00140-6))。
- EuropaBON 仅将海洋哺乳动物指定为分布类 EBV（10–50 km，每 3 年或 6 年一次），因此海洋哺乳动物丰度产品将扩展欧洲现有的规范 ([Junker et al. 2023](https://doi.org/10.3897/arphapreprints.e102530))。
- GCOS 在 GCOS-244/245（2022 年）下仍使用 55 个 ECV。将其精简为 41 个 ECV 和 174 个量值的调整，要到 2028 年实施计划才生效 ([GCOS ECV Rationalization](https://gcos.wmo.int/node/24967); [van der Wel & Bombelli 2026](https://wgms.ch/downloads/09-03_wgms_ga-ch_international-organizations_WMO-GCOS-GCW.pdf))。
- GOOS 列有 36 个 EOV，其中 12 个属于生物与生态系统类。12 份 BioEco 规范表中有 11 份已于 2026 年 10 月至 12 月发布；海洋哺乳动物规范表仍是草案（v2.1，2026 年 6 月） ([OceanExpert doclist 168](https://oceanexpert.org/doclist/168))。
- GCOS 的海洋生境 ECV 是四个 BioEco EOV 的并集，浮游生物 ECV 则合并了两个。动物丰度没有对应的 ECV ([Martín Míguez et al. 2026](https://doi.org/10.3389/fmars.2026.1737002))。
- 没有任何框架为任何 EBV 或 BioEco EOV 的丰度变量发布 GCOS 式的数值要求。这种缺失本身就是监测空缺方面的主要发现。
- 物种目录以 14 张表涵盖 174 个物种，从鲸豚类和鱼类种群到蝙蝠和蝴蝶。只有少数物种（主要是欧洲鲸豚类和地中海红海龟）具有带不确定性的模型化密度；其他大多数只有全国总数、种群生物量或指数值 ([SCANS-IV](https://www.tiho-hannover.de/fileadmin/57_79_terr_aqua_Wildtierforschung/79_Buesum/downloads/Berichte/20230928_SCANS-IV_Report_FINAL.pdf); [DiMatteo et al. 2022](https://doi.org/10.3389/fmars.2022.930412))。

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
| 海豹 | OSPAR Common Indicator M-3 | 灰海豹总体上升；大北海的港海豹结果不一；冰岛/北极水域两者均在下降 ([OSPAR QSR 2023](https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/)) | 每个评估单元的上岸点计数和幼崽产量 | 以评估单元为单位，而非网格 |
| 浮游生物 | 通过 DASSH/OBIS 获取的连续浮游生物记录器；EMODnet 网格化桡足类图层 | 约 240 万条出现记录，299 个分类单元 ([OBIS](https://obis.org/dataset/10134dbd-457e-4a97-9a89-b4e9f81482ca)) | 样本丰度和网格化平均值 | 网格化图层较接近 |

鸟类和蝴蝶的序列还表明，头条数据在多大程度上取决于基准年：农田鸟类的下降幅度在连续几版中先后报告为 −36%、−40%，再到 −42% ([EEA](https://www.eea.europa.eu/en/analysis/indicators/common-bird-index-in-europe))。**推论：** EBV 元数据必须明确记录基准年。海洋方面的例子（SCANS 密度表面、CPR 网格化图层）是首批海洋物种丰度 EBV 立方体的天然候选。

本表按类群汇总。[物种目录](#species-catalogue-which-important-species-are-counted-and-in)列出了 174 个单独物种及其最新估算值。

### 近期的基础设施仍缺少丰度流程

BON in a Box 于 2026 年成为正式发布的平台。其流程将原始数据转化为 EBV 和指标，并且必须开放、由 API 驱动且可审计 ([Gonzalez et al. 2026](https://academic.oup.com/bioscience/article/76/4/345/8424339))。其 SDM 流程为物种栖息地指数提供输入，但研究笔记中未发现丰度流程。BioDT（2022–2025 年）构建了十个原型数字孪生，包括实时鸟类监测 ([PMC12864969](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12864969/))。EuropaBON 的工作流模板涵盖湿地、陆地和迁徙鸟类、商业和洄游鱼类、部分哺乳动物、蝴蝶、媒介生物和害虫的丰度，但不包括海洋哺乳动物 ([Zenodo 10680436](https://zenodo.org/records/10680436))。

## 物种目录：哪些重要物种得到了计数，使用何种单位

没有任何一份名录界定了“重要物种”。本目录采用一条明确的规则：凡列入欧盟自然、渔业或入侵物种法规，用于 OSPAR、HELCOM 或欧盟指标，由 ICES 或 NAMMCO 等常设机构评估，或在全球范围内被广泛用作丰度监测旗舰物种的物种，均予收录。结果共有 174 个物种：选择面较广，但并非完整清单。所有来源均于 2026 年 12 月 23 日查阅；完整笔记见 `research_notes/species_*.md` 文件，其中包含更多种群、相互冲突的数值和未经核实的条目。

以下三条规则适用于下面的每一张表：

- **单位绝不混用。** 个体数、成熟个体数、繁殖对数、巢数、幼崽数、吨数和指数值不能相加，也不能相互比较。
- **不同区域的数值不构成趋势。** 同一物种的两个数字通常描述的是不同的种群、季节或调查区域。
- **带链接的学名会在[地图](#map-viewer)上打开该物种。** 地图显示的是已报告的记录，而不是丰度。

| 类群 | 收录物种数 | 通常测量的内容 | 主要计划 | 与 EBV 立方体的距离 |
|---|---|---|---|---|
| [鲸、海豚和鼠海豚](#whales-dolphins-and-porpoises-close-to-the-ebv-definition-in) | 19 | 带不确定性的个体数 | SCANS、ACCOBAMS 调查、NASS | 接近：已有密度表面 |
| [海豹及其他海洋哺乳动物](#seals-and-other-marine-mammals-counts-pups-and-individuals-a) | 10 | 计数、幼崽数或模型估算的个体数 | SMRU、瓦登海、HELCOM、WGHARP | 中等：以评估单元为单位，而非网格 |
| [海龟](#sea-turtles-mostly-nests-with-one-open-density-grid) | 5 | 巢数或筑巢雌龟数 | 各国海滩监测计划 | 中等：有一个开放的密度网格 |
| [鸟类](#birds-the-best-documented-group) | 45 | 成熟个体数、繁殖对数或指数 | PECBMS、第 12 条报告、水鸟计数、海鸟普查 | 在欧洲为中等；eBird 更接近 |
| [鱼类](#fish-well-assessed-but-in-tonnes-per-stock) | 27 | 产卵群体生物量、补充量或指数 | ICES、ICCAT | 较远：以种群为单位，按吨计 |
| [海底动物、海草和浮游生物](#seabed-animals-seagrasses-and-plankton-area-and-density-repl) | 15 | 密度、面积、盖度或生物量 | ICES、CPR、OSPAR、CCAMLR | 不一：浮游生物接近，礁体较远 |
| [陆地和淡水物种](#land-and-freshwater-animals-numbers-for-large-mammals-indice) | 53 | 大型哺乳动物为个体数；其余为指数 | 第 17 条报告、LCIE、蝴蝶和蝙蝠监测计划 | 较远，计数有抽样设计的情况除外 |

### 鲸、海豚和鼠海豚：在欧洲接近 EBV 的定义

SCANS-IV 的数字来自 [2022 年调查报告](https://www.tiho-hannover.de/fileadmin/57_79_terr_aqua_Wildtierforschung/79_Buesum/downloads/Berichte/20230928_SCANS-IV_Report_FINAL.pdf)；该调查未覆盖苏格兰以西以及爱尔兰以西和以南的水域。地中海的数字来自 2018 年 ACCOBAMS 调查 ([Panigada et al. 2024](https://doi.org/10.3389/fmars.2023.1270513))，除非另有说明，均未对漏计的动物进行校正。冰岛和法罗群岛的数字来自 [NAMMCO 工作簿](https://nammco.no/wp-content/uploads/2021/03/best-abundance-estimate_all-species-_all-surveys_updated140321-gd.xlsx)。所有数字均为个体数；括号内为变异系数（CV）或 95% 区间。所有鲸豚类均列入《栖息地指令》附件 IV。

| 物种 | 欧洲大西洋，SCANS-IV 2022 | 其他区域和种群 | 趋势 | 其他政策关联 |
|---|---|---|---|---|
| 港湾鼠海豚（*Phocoena phocoena*） | 409,244 (298,194–578,505)；北海 338,918 | 贝尔特海 14,403 (9,555–21,769)；波罗的海主体海域 491 (71–1,105)，2011–2013 年 ([Amundin et al. 2022](https://doi.org/10.1002/ece3.8554))；黑海 93,808 或 114,637，因方法而异 ([Paiu et al. 2024](https://doi.org/10.3389/fmars.2024.1248950)) | 北海：自 1994 年以来无变化。贝尔特海：每年 −2.7%，下降概率为 90.5% ([Owen et al. 2024](https://doi.org/10.3389/fmars.2024.1289808)) | 《栖息地指令》附件 II；OSPAR 名录；HELCOM |
| 宽吻海豚（*Tursiops truncatus*） | 126,489 (80,626–198,440) | 地中海 63,333 (45,331–88,484)；黑海 22,720 或 28,583，因方法而异 | 无明确趋势；分布区边缘可能已移动 | 《栖息地指令》附件 II；OSPAR M-4 |
| 短吻真海豚（*Delphinus delphis*） | 439,212 (309,153–623,987) | 地中海 65,359 或 66,359，同一篇论文中印出的数字不一致；黑海 105,867 或 108,283，因方法而异 | 与 2005/07 年和 2016 年相近 | OSPAR M-4 |
| 条纹原海豚（*Stenella coeruleoalba*） | 186,825 (94,244–370,355) | 地中海 426,744 (327,944–555,310) | 各次调查之间差异很大 | OSPAR M-4 |
| 白喙斑纹海豚（*Lagenorhynchus albirostris*） | 67,138 (33,978–119,349) | 冰岛和法罗群岛 159,000 (49,957–506,054)，2015 年 | 北海：自 1994 年以来无变化 | OSPAR M-4 |
| 大西洋斑纹海豚（*Leucopleurus acutus*） | 3,504 (940–7,495) | 冰岛和法罗群岛 131,022 (35,251–486,981)，2015 年 | 与 2016 年不可比 | ASCOBANS |
| 里氏海豚（灰海豚）（*Grampus griseus*） | 13,854 (4,887–27,867) | 地中海 26,006 (14,851–45,540) | 与 2016 年相近 | ASCOBANS |
| 长肢领航鲸（*Globicephala melas*） | 3,314 (1,456–7,541) | 冰岛和法罗群岛 262,387 (134,027–513,681)，2024 年 ([NAMMCO 2026](https://nammco.no/wp-content/uploads/2026/03/14_nass-2024-updates_nammco33-2026.pdf))；地中海 5,540 | 冰岛和法罗群岛与 2015 年相当 | NAMMCO |
| 虎鲸（*Orcinus orca*） | 无总数 | 伊比利亚亚种群 37，2023 年 ([Esteban et al. 2026](https://doi.org/10.1111/mms.70088))；冰岛、法罗群岛和挪威 22,100 (15,282–32,023)，2015 年 | 伊比利亚：稳定在极低数量 | ACCOBAMS |
| 抹香鲸（*Physeter macrocephalus*） | 148 (102–786)，仅比斯开湾和伊比利亚 | 地中海 2,673 (1,739–4,105)，来自拖曳水听器 ([Boisseau et al. 2024](https://doi.org/10.3389/fmars.2024.1164026))；全球 844,761 (CV 0.21) ([Whitehead and Shin 2022](https://doi.org/10.1038/s41598-022-24107-7)) | 全球缓慢恢复 | CITES 附录 I；ACCOBAMS |
| 柯氏喙鲸（*Ziphius cavirostris*） | 仅有所有喙鲸的合计：4,809 (3,178–7,278) | 地中海 2,929，未校正；1990–2016 年校正后为 5,799 ([Cañadas et al. 2018](https://doi.org/10.1016/j.ecolind.2017.10.021)) | 未估算 | ACCOBAMS |
| 小须鲸（*Balaenoptera acutorostrata*） | 12,417 (7,038–26,943) | 东北大西洋 149,722 (CV 0.15)，2014–2019 年 ([NAMMCO](https://nammco.no/common-minke-whale/)) | 北海：自 1989 年以来无变化 | CITES 附录 I；IWC |
| 长须鲸（*Balaenoptera physalus*） | 12,764 (8,875–18,357) | 地中海 3,282，已校正；冰岛和法罗群岛 36,773 (25,811–52,392)，2015 年 | 各次调查的覆盖范围不同 | CITES 附录 I；IWC |
| 座头鲸（*Megaptera novaeangliae*） | 无总数 | 冰岛和法罗群岛 9,867 (4,854–20,058)，2015 年；挪威海和巴伦支海 10,708 (4,906–23,370)，2014–2018 年 | 挪威：超过 1996–2001 年水平的两倍 | CITES 附录 I；IWC |
| 蓝鲸（*Balaenoptera musculus*） | 无总数 | 冰岛和法罗群岛 3,000 (1,377–6,534)，2015 年；全球 5,000–15,000 头成熟个体 ([NAMMCO](https://nammco.no/blue-whale/)) | 上升 | OSPAR 名录；CITES 附录 I |
| 北大西洋露脊鲸（*Eubalaena glacialis*） | 无总数 | 整个物种 384 (375–394)，2024 年初 ([NOAA 2025](https://repository.library.noaa.gov/view/noaa/72014))；据[新闻报道](https://wbur.org/news/2026/11/16/engandered-north-atlantic-right-whale-population-drops)，2025 年为 382 | 2020 年后缓慢增长，随后小幅下降 | OSPAR 名录；CITES 附录 I |
| 弓头鲸（*Balaena mysticetus*） | 无总数 | 东格陵兰至巴伦支海 343 (136–862)，2015 年；西北极 15,229，2019 年 ([NOAA 2026](https://www.fisheries.noaa.gov/s3/2026-04/bowhead_whale_westernarctic_apr2026.pdf)) | 上升 | OSPAR 名录；CITES 附录 I |
| 白鲸（*Delphinapterus leucas*） | 无总数 | 斯瓦尔巴 549 (436–723)，2018 年；西格陵兰 9,072 (4,895–16,815)，2012 年 | 西格陵兰：有恢复迹象 | CITES 附录 II；NAMMCO |
| 独角鲸（*Monodon monoceros*） | 无总数 | 巴芬湾 141,909，2013 年 ([COSEWIC 2024](https://www.canada.ca/en/environment-climate-change/services/species-risk-public-registry/cosewic-assessments-status-reports/narwhal-northern-hudson-bay-baffin-bay-subpop-2024.html))；东格陵兰三个区域分别为 173、138 和 3，2024 年 ([NAMMCO](https://nammco.no/narwhal/)) | 东格陵兰：严重下降 | CITES 附录 II；NAMMCO |

领航鲸一行说明了覆盖范围会如何造成误解：3,314 和 262,387 都是有效数字，但对应不同的水域和年份。**推论：** 鲸豚类 EBV 立方体必须将未调查的单元标记为缺失，绝不能标为零。

### 海豹及其他海洋哺乳动物：计数、幼崽数和个体数是不同的单位

| 物种 | 区域和年份 | 最新估算值和单位 | 趋势 | 政策关联 |
|---|---|---|---|---|
| 港海豹（*Phoca vitulina*） | 英国，多为 2019–2023 年；瓦登海，2025 年 | 36,956 头个体 (30,236–49,274) ([SCOS 2025](https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf))；计数到 23,954 头 ([CWSS 2025](https://doi.org/10.5281/zenodo.17601011)) | 瓦登海换毛期计数自 2020 年以来每年约 −4% | 《栖息地指令》附件 II 和 V；OSPAR M-3；HELCOM |
| 灰海豹（*Halichoerus grypus*） | 英国，多为 2019–2023 年；波罗的海，2021 年 | 160,012 头个体 (138,435–187,613) ([SCOS 2025](https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf))；约 60,000 头个体，由 42,000 头的计数推算 ([HELCOM](https://indicators.helcom.fi/indicator/grey-seal-abundance/)) | 波罗的海每年 +5.1%（2003–2021 年） | 《栖息地指令》附件 II 和 V；OSPAR M-3 和 M-5；HELCOM |
| 环斑海豹（*Pusa hispida*） | 波的尼亚湾北部，2016–2021 年；塞马湖，2026 年 | 计数到 14,602 头，估计超过 20,000 头 ([HELCOM](https://indicators.helcom.fi/indicator/ringed-seal-abundance/))；约 545 头个体 ([Metsähallitus](https://www.metsa.fi/en/nature-and-heritage/species/saimaa-ringed-seal/)) | 波的尼亚湾北部 2012 年后无法评估；塞马湖上升 | 《栖息地指令》附件 II 和 V；HELCOM：状态不佳 |
| 格陵兰海豹（竖琴海豹）（*Pagophilus groenlandicus*） | 巴伦支海和白海，2023 年；西北大西洋，2024 年 | 1,361,993 头个体 (456,582–4,161,381) ([WGHARP 2023](https://nammco.no/wp-content/uploads/2023/10/wgharp2023.pdf))；440 万头（365 万–535 万） ([DFO 2025](https://publications.gc.ca/site/eng/9.956359/publication.html)) | 两个区域均在下降 | 《栖息地指令》附件 V；NAMMCO |
| 冠海豹（*Cystophora cristata*） | 格陵兰海，2023 年 | 76,832 头个体 (60,262–98,009) ([WGHARP 2023](https://nammco.no/wp-content/uploads/2023/10/wgharp2023.pdf)) | 低于 2011 年的 85,790 | 《栖息地指令》附件 V；NAMMCO |
| 地中海僧海豹（*Monachus monachus*） | 全球，2024 年发布 | 815–997 头个体，由幼崽计数推算 ([MMC](https://www.mmc.gov/priority-topics/species-of-concern/mediterranean-monk-seal/)) | 上升；2023 年由濒危调整为易危 | 《栖息地指令》附件 II（优先物种）和 IV；《巴塞罗那公约》 |
| 海象（*Odobenus rosmarus*） | 斯瓦尔巴，2018 年；太平洋，2013–2017 年 | 5,503 头个体 (5,031–6,036) ([NAMMCO](https://nammco.no/atlantic-walrus/))；257,193 (171,138–366,366) ([Beatty et al. 2022](https://doi.org/10.3354/meps14131)) | 斯瓦尔巴高于 2012 年的 3,886 | CITES 附录 III |
| 北极熊（*Ursus maritimus*） | 全球，2016 年；东格陵兰，2023 年 | 26,000 头个体 (22,000–31,000) ([PBSG 2024](https://iucn-pbsg.org/wp-content/uploads/2024/11/PBSG-Status-Criteria-and-Report_Final_2024Oct7.pdf))；2,364 (1,400–3,991) ([Range States 2026](https://polarbearagreement.org/resources/meeting-documents/pbrs-mop/2025-2026-virtual-greenland/2025-2026-mop-presentations/07-country-research-reports)) | 因亚种群而异；若干亚种群缺乏数据 | CITES 附录 II |
| 海獭（*Enhydra lutris*） | 阿拉斯加东南部，2022 年；加利福尼亚，2019 年 | 22,359 只个体 (19,595–25,290) ([USFWS 2023](https://www.fws.gov/sites/default/files/documents/Northern-Sea-Otter-Stock-Assessment-Report-Southeast-Alaska-2023.pdf))；2,962 ([MMC](https://www.mmc.gov/priority-topics/species-of-concern/southern-sea-otter/)) | 加利福尼亚自 2016 年以来下降 | CITES 附录 II |
| 儒艮（*Dugong dugon*） | 仅澳大利亚，2025 年评估 | 约 166,000 头个体（标准误 21,500） ([CMS 2025](https://researchonline.jcu.edu.au/86161/1/A%20Global%20Assessment%20of%20Dugong%20Executive%20Summary.pdf)) | 区域性下降；未找到全球总数 | CMS |

### 海龟：大多为巢数，有一个开放的密度网格

| 物种 | 区域和年份 | 最新估算值和单位 | 趋势 | 政策关联 |
|---|---|---|---|---|
| 红海龟（蠵龟）（*Caretta caretta*） | 地中海，2003–2018 年 | 海上 1,201,845 只个体 (838,864–1,548,280) ([DiMatteo et al. 2022](https://doi.org/10.3389/fmars.2022.930412))；每年超过 8,000 个巢 ([IUCN 2022](https://iucn.org/sites/default/files/2022-06/conservation_of_mediterranean_turtles_in_the_mediterranean_sea_en.pdf)) | 巢数上升 | 《栖息地指令》附件 II（优先物种）和 IV；OSPAR 名录 |
| 绿海龟（*Chelonia mydas*） | 土耳其阿克亚坦海滩，2012–2021 年 | 平均每年 387 个巢 (201–559) ([Yılmaz et al. 2022](https://doi.org/10.6620/zs.2022.61-53)) | 略有上升，不显著；未找到当前的地中海总数 | 《栖息地指令》附件 II（优先物种）和 IV |
| 棱皮龟（*Dermochelys coriacea*） | 西北大西洋，2013–2017 年 | 每年约 23,000 个巢 ([COSEWIC 2022](https://www.canada.ca/en/environment-climate-change/services/species-risk-public-registry/cosewic-assessments-status-reports/leatherback-sea-turtle-atlantic-2022.html)) | 每年 −4.21%（1990–2017 年） | 《栖息地指令》附件 IV；OSPAR 名录 |
| 玳瑁（*Eretmochelys imbricata*） | 全球 88 个地点，2013 年综述 | 每年 22,004–29,035 只筑巢雌龟 ([NMFS 2013](https://repository.library.noaa.gov/view/noaa/17041/noaa_17041_DS1.pdf)) | 41 个地点中有 28 个下降 | 《栖息地指令》附件 IV |
| 肯氏丽龟（*Lepidochelys kempii*） | 墨西哥，2022 年 | 每年约 17,000 个巢 ([Hays et al. 2025](https://repository.library.noaa.gov/view/noaa/67176/noaa_67176_DS1.pdf)) | 高于 1985 年的 702 个巢 | 《栖息地指令》附件 IV |

[地中海红海龟模型](https://seamap.env.duke.edu/models/NUWC/Med/)提供可下载的 5 km 密度和 CV 网格。在针对海洋哺乳动物和海龟的检索中，它是唯一带有单元级不确定性的开放网格化丰度产品，不过其许可未予说明。

### 鱼类：评估充分，但以每个种群的吨数表示

商业种群的数值为 2025 年产卵群体生物量（SSB），来自 [ICES Stock Assessment Database](https://sag.ices.dk/SAG_API/api/StockList?year=2026)，括号内为区间；2026 年的数值往往是预测值。低于 Blim 时，种群的繁殖能力受损。低于 MSY Btrigger 时，建议捕捞量会下调。生物量不是个体计数，因此这些数值按现状都不是物种丰度 EBV。

#### 商业海洋鱼类

| 物种 | 种群 | 2025 年 SSB 或指数 | 最新建议中的状态 | 政策关联 |
|---|---|---|---|---|
| 大西洋鳕（*Gadus morhua*） | 北部陆架，三个亚种群 | 8,741 t；26,779 t；18,216 t | 三个亚种群中有两个低于 Blim；建议 2027 年零捕捞 ([ICES 2026](https://doi.org/10.17895/ices.advice.30932018)) | CFP；MSFD D3；OSPAR 名录 |
| 大西洋鳕（*Gadus morhua*） | 波罗的海西部 | 相对 SSB 0.12 (0.07–0.19) | 低于 Blim；建议零捕捞 ([ICES 2025](https://doi.org/10.17895/ices.advice.27202560)) | CFP；HELCOM 红色名录 |
| 大西洋鲱（*Clupea harengus*） | 北海秋季产卵群体 | 1,682,294 t (1,403,761–2,016,094) | 高于 MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.32133961)) | CFP；MSFD D3 |
| 大西洋鲱（*Clupea harengus*） | 波罗的海西部春季产卵群体 | 110,526 t (85,439–142,978) | 低于 Blim ([ICES 2026](https://doi.org/10.17895/ices.advice.32133847)) | CFP；MSFD D3 |
| 黍鲱（*Sprattus sprattus*） | 波罗的海 | 620,553 t (523,975–734,932) | 高于 MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932426)) | CFP；MSFD D3 |
| 黑线鳕（*Melanogrammus aeglefinus*） | 北海和苏格兰以西 | 751,318 t (642,260–878,896) | 高于 MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932057)) | CFP；MSFD D3 |
| 牙鳕（*Merlangius merlangus*） | 北海 | 341,967 t (274,264–426,381) | 高于 MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932456)) | CFP；MSFD D3 |
| 欧鲽（*Pleuronectes platessa*） | 北海和斯卡格拉克海峡 | 1,043,184 t (869,436–1,251,654) | 高于 MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932264)) | CFP；MSFD D3 |
| 欧洲鳎（*Solea solea*） | 北海 | 69,198 t (61,614–76,782) | 高于 MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932402)) | CFP；MSFD D3 |
| 大西洋鲭（*Scomber scombrus*） | 东北大西洋 | 3,072,051 t (2,391,464–3,946,328) | 低于 MSY Btrigger；峰值为 2014 年的 1340 万 t ([ICES 2026](https://doi.org/10.17895/ices.advice.30932144)) | 沿岸国管理；MSFD D3 |
| 欧洲无须鳕（*Merluccius merluccius*） | 北部种群 | 109,006 t (88,461–134,322) | 高于 MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932108)) | CFP；MSFD D3 |
| 欧洲鳀（*Engraulis encrasicolus*） | 比斯开湾 | 122,047 t (69,722–174,372) | 高于 Bpa 和 Blim ([ICES 2026](https://doi.org/10.17895/ices.advice.30931934)) | CFP；MSFD D3 |
| 欧洲沙丁鱼（*Sardina pilchardus*） | 伊比利亚大西洋海域 | 一龄及以上 528,202 t (379,726–676,678) | 高于 MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932258)) | CFP；MSFD D3 |
| 海生玉筋鱼（*Ammodytes marinus*） | 北海 3r 区 | 91,332 t (55,901–149,219) | 2026 年的数值为 35,045 t，低于 Blim，为 1987 年以来最低 ([ICES 2026](https://doi.org/10.17895/ices.advice.31430314)) | CFP；海鸟的关键猎物 |
| 欧洲鲈（*Dicentrarchus labrax*） | 北海至凯尔特海 | 25,743 t (20,671–31,418) | 高于 MSY Btrigger；低点为 2017 年的 14,648 t ([ICES 2026](https://doi.org/10.17895/ices.advice.30931973)) | CFP；MSFD D3 |
| 大西洋蓝鳍金枪鱼（*Thunnus thynnus*） | 东大西洋和地中海 | 所读文本中没有绝对生物量 | 未发生过度捕捞；生物量状态未确定 ([ICCAT](https://www.iccat.int/Documents/SCRS/ExecSum/BFT_E_ENG.pdf)) | ICCAT；OSPAR 名录 |

#### 鲨类、鳐类和洄游鱼类

| 物种 | 区域 | 最新估算值和单位 | 状态或趋势 | 政策关联 |
|---|---|---|---|---|
| 白斑角鲨（*Squalus acanthias*） | 东北大西洋，2025 年 | 总生物量 652,023 t (517,935–786,111) | 正从 2004 年的 193,963 t 恢复 ([ICES 2026](https://doi.org/10.17895/ices.advice.30932039)) | CFP；OSPAR 名录 |
| 背棘鳐（*Raja clavata*） | 北海，2025 年 | MSY 生物量的 1.216 倍 (0.775–1.909) | 高于 MSY Btrigger ([ICES 2025](https://doi.org/10.17895/ices.advice.27202827)) | CFP；OSPAR 名录 |
| 大青鲨（*Prionace glauca*） | 北大西洋，2021 年 | MSY 生物量的 1.00 倍 (0.75–1.31) | 处于资源型过度捕捞状态的概率为 50.1% ([ICCAT](https://www.iccat.int/Documents/SCRS/ExecSum/BSH_ENG.pdf)) | ICCAT |
| 鼠鲨（*Lamna nasus*） | 东北大西洋，2026 年 | 无可用估算值 | ICES 于 2026 年撤回了基于模型的状态评估 ([ICES 2026](https://doi.org/10.17895/ices.advice.30932303)) | OSPAR 名录 |
| 姥鲨（*Cetorhinus maximus*） | 马尔岛、科尔岛和泰里岛周边水域 | 2010 年有 985 尾个体出现 (494–1,683)；2011 年为 201 尾 | 短期局地聚集，不构成趋势；无区域估算值 ([Gore et al. 2016](https://doi.org/10.1371/journal.pone.0150160)) | OSPAR 名录；CITES 附录 II |
| 扁鲨（*Squatina squatina*） | 科西嘉，2025 年论文 | 有效种群大小 290 (209–453)，这是遗传学指标，而非计数 | 已从 90% 的历史分布区消失 ([Faure et al. 2025](https://doi.org/10.1002/ece3.72275)) | OSPAR 名录 |
| 中间长吻鳐（*Dipturus intermedius*） | 苏格兰的一个保护区，2019 年 | 两个部分分别有 848 和 524 尾定居个体 | 高于 403（2016 年）和 355（2018 年） ([Marine Directorate 2024](https://blogs.gov.scot/marine-scotland/2024/05/02/targeted-protection-for-critically-endangered-flapper-skate-proves-effective/)) | OSPAR 名录 |
| 欧洲鳗鲡（*Anguilla anguilla*） | 整个分布区，2025 年 | 玻璃鳗补充量为 1960–1979 年均值的 1.4%（北海）和 12.1%（其他区域） | 危急；建议零捕捞 ([ICES 2026](https://doi.org/10.17895/ices.advice.30932042)) | 欧盟《鳗鱼条例》；CITES 附录 II |
| 大西洋鲑（*Salmo salar*） | 东北大西洋北部和南部，2025 年 | 311,000 和 468,000 尾产卵个体（中位数，预测值） | 低于 2019 年的 393,000 和 559,000 ([ICES 2026](https://doi.org/10.17895/ices.advice.31026064)) | 《栖息地指令》附件 II 和 V；NASCO |
| 海鳟（*Salmo trutta*） | 波罗的海 | 无单一数字；每 100 m² 的幼鱼数 | 波的尼亚湾北部状态不佳 ([HELCOM](https://indicators.helcom.fi/indicator/trout-abundance/)) | HELCOM |
| 欧洲鲟（*Acipenser sturio*） | 吉伦特河口、加龙河和多尔多涅河 | 野生成熟个体少于 800 尾；不存在详细估算 ([NOAA](https://www.fisheries.noaa.gov/species/european-sturgeon)) | 最后一次自然产卵在 1994 年；已增殖放流 | 《栖息地指令》附件 II 和 IV；CITES 附录 I |
| 西鲱（*Alosa alosa*） | 加龙河和多尔多涅河，2019 年 | 仅有鱼道计数 | 自 1980 年代以来下降超过 99.5% ([Boussinet et al. 2024](https://doi.org/10.1111/jfb.15647)) | 《栖息地指令》附件 II 和 V；OSPAR 名录 |
| 海七鳃鳗（*Petromyzon marinus*） | 加龙河和多尔多涅河，2019 年 | 仅有鱼道计数 | 从数万尾降至几乎为零 ([Boulêtreau et al. 2020](https://doi.org/10.1038/s41598-020-62916-w)) | 《栖息地指令》附件 II；OSPAR 名录 |

### 海底动物、海草和浮游生物：以面积和密度代替计数

| 物种 | 区域和年份 | 最新估算值和单位 | 状态或趋势 | 政策关联 |
|---|---|---|---|---|
| 挪威海螯虾（*Nephrops norvegicus*） | 弗拉登渔场，2025 年 | 48.3 亿只个体（40.3 亿–56.3 亿），来自洞穴的水下视频 | 高于 MSY Btrigger ([ICES 2026](https://doi.org/10.17895/ices.advice.30932240)) | CFP；MSFD D3 |
| 北方长额虾（*Pandalus borealis*） | 斯卡格拉克海峡和挪威海槽，2025 年 | MSY 生物量的 0.375 倍 (0.289–0.485) | 低于 Blim ([ICES 2026](https://doi.org/10.17895/ices.advice.30932306)) | CFP；MSFD D3 |
| 褐虾（*Crangon crangon*） | 北海，2025 年 | 无丰度估算值；上岸量 25,627 t | 单位努力量渔获量在 2023 年降至低点 ([ICES WGCRAN 2026](https://doi.org/10.17895/ices.pub.34981849)) | MSFD D3 |
| 欧洲平牡蛎（*Ostrea edulis*） | 斯特兰福德湾，2005 年 | 少于 600,000 只个体 ([Ulster Wildlife 2023](https://www.ulsterwildlife.org/sites/default/files/2023-03/Ulster%20Wildlife%20Strangford%20Lough%20Native%20Oyster%20Assessment%202021-22%20Final.pdf)) | 低于 2003 年的 120 万只以上；近期无大范围估算 | OSPAR 名录 |
| 蓝贻贝（*Mytilus edulis*） | 荷兰瓦登海潮滩，2025 年 | 约 7,000 ha 贻贝床 ([WUR](https://www.wur.nl/en/longread/counting-shellfish-fishermen-and-birds)) | 高于此前的约 2,000 ha | OSPAR 名录 |
| 大江珧（*Pinna nobilis*） | 托潟湖，2024 年 | 记录到 1,931 只活体 ([Foulquié et al. 2024](https://doi.org/10.3354/esr01357)) | 开阔海域种群因疾病灭绝 | 《栖息地指令》附件 IV；《巴塞罗那公约》 |
| 冰岛鸟蛤（北极蛤）（*Arctica islandica*） | 北海东南部，2003 年论文 | 每 100 m² 有 7 只成体 ([MarLIN](https://www.marlin.ac.uk/species/detail/1519)) | 在荷兰水域的分布区缩小 | OSPAR 名录 |
| 冷水珊瑚（*Desmophyllum pertusum*） | 达尔文丘，2019 年 | 活珊瑚盖度在西部丘体为 1.0%，在东部丘体为 0.1% ([Bett et al. 2025](https://doi.org/10.1016/j.scitotenv.2025.180118)) | 停止拖网 16 年后仍未恢复 | 《栖息地指令》附件 I（礁）；OSPAR 名录 |
| 红珊瑚（*Corallium rubrum*） | 科西嘉斯康多拉，2018 年 | 每 m² 22 个群体 ([Gómez-Gras et al. 2021](https://doi.org/10.1098/rspb.2021.2384)) | 2003 年为每 m² 67 个，当时尚未发生反复的热浪 | 《栖息地指令》附件 V；《巴塞罗那公约》 |
| 大叶藻（鳗草）（*Zostera marina*） | 欧洲，66 个地点，1869–2016 年 | 净变化 −22,206 ha ([de los Santos et al. 2019](https://doi.org/10.1038/s41467-019-11340-4)) | 汇编所得最大面积的 57% 已丧失 | OSPAR 名录；WFD |
| 大洋波喜荡草（*Posidonia oceanica*） | 地中海，2015 年 | 已制图 1,224,707 ha ([Telesca et al. 2015](https://doi.org/10.1038/srep12505)) | 各来源的损失估算不同 | 《栖息地指令》附件 I；WFD |
| 飞马哲水蚤（*Calanus finmarchicus*，冷水性桡足类） | 大北海 | 来自浮游生物记录器的生物量指数 | 1960 年代至 2010 年代之间 −70% ([ICES](https://www.ices.dk/advice/ESD/Pages/Greater-North-Sea-Pelagic-habitat.aspx)) | MSFD D1 和 D4 |
| 海岛哲水蚤（*Calanus helgolandicus*，暖水性较强的桡足类） | 普利茅斯 L4 站，25 年 | 平均丰度的年际差异达四倍 ([Maud et al. 2015](https://plymsea.ac.uk/id/eprint/6779/)) | 发生时间无长期变化 | MSFD D1 和 D4 |
| 夜光藻（*Noctiluca scintillans*） | 黑尔戈兰，1962–2020 年 | 年最大值为每升 80–22,500 个细胞 | 1990 年代以来的丰度为此前的 1.65 倍 ([Kordubel et al. 2024](https://doi.org/10.1016/j.hal.2024.102699)) | MSFD D5 |
| 南极磷虾（*Euphausia superba*） | 西南大西洋扇区，2018–19 年 | 6260 万 t（抽样 CV 13%） ([Krafft et al. 2021](https://doi.org/10.1093/jcbiol/ruab046)) | 2000 年为 6030 万 t，但调查区域不同 | CCAMLR |

未列入水母，因为没有找到注明单位的现行数据序列。

### 鸟类：资料最完备的类群

除非另附其他来源链接，欧洲种群规模均为[《2021 年欧洲鸟类红色名录》](https://doi.org/10.2779/148326)中的成熟个体数，主要基于 2013–2018 年的数据，括号内为范围。标注 PECBMS 的百分比是截至 2025 年的 [PECBMS](https://pecbms.info/trends-and-indicators/species-trends/) 指数变化，而非种群规模。不列颠和爱尔兰的计数来自[海鸟监测计划报告](https://www.bto.org/sites/default/files/bto-jncc-rspb-seabird-montoring-programme-annual-report-2024.pdf)，以表观占用的巢、巢位、洞穴或领域为单位。[水鸟种群门户](https://wpp.wetlands.org/explore)的迁徙路线总数在页面上未注明单位，此处按个体数理解。

#### 海鸟和海鸭

| 物种 | 欧洲种群（范围） | 趋势和近期计数 | 政策关联 |
|---|---|---|---|
| 北极海鹦（*Fratercula arctica*） | 7,820,000（7,400,000–8,240,000），下降 | 1998–2002 年至 2015–2021 年间，不列颠和爱尔兰可比地点的洞穴数 −24% | OSPAR B1；AEWA |
| 三趾鸥（*Rissa tridactyla*） | 3,330,000（3,250,000–3,450,000），下降 | 不列颠和爱尔兰有 241,321 个巢（2015–2021 年），自 1998–2002 年以来 −42% | OSPAR B1：在所有已评估区域均低于阈值；AEWA |
| 崖海鸦（*Uria aalge*） | 3,660,000（2,990,000–4,430,000），上升 | 不列颠和爱尔兰繁殖群有 1,449,589 只个体（2015–2021 年），自 1998–2002 年以来 −8% | OSPAR B1 达标；HELCOM 状态良好 |
| 刀嘴海雀（*Alca torda*） | 763,000（519,000–1,070,000），上升 | 不列颠和爱尔兰繁殖群有 258,629 只个体（2015–2021 年），自 1998–2002 年以来 +18% | OSPAR B1 达标；HELCOM 状态良好 |
| 北鲣鸟（*Morus bassanus*） | 822,000（821,000–823,000），上升 | 不列颠和爱尔兰有 360,748 个巢位或巢（2015–2021 年）；禽流感之后，英国 13 个地点 −25% ([RSPB 2024](https://files.pca-cpa.org/pcadocs/2024-45/2.%20The%20United%20Kingdom%27s%20Written%20Submission%20-%20Exhibits/Exhibit%20R-0113.pdf)) | OSPAR B1 达标，基于截至 2020 年的数据 |
| 暴风鹱（*Fulmarus glacialis*） | 6,790,000（6,350,000–7,660,000），下降 | 不列颠和爱尔兰有 352,995 个巢位（2015–2021 年），自 1998–2002 年以来 −35% | OSPAR B1：在所有已评估区域均低于阈值 |
| 巴利阿里鹱（*Puffinus mauretanicus*） | 5,800（5,800–5,900），下降 | 按繁殖群统计约 3,000 个繁殖对，另一种估算为 7,200 对或更多；种群统计模型显示每年 −14% ([OSPAR 2022](https://oap.ospar.org/en/versions/2212-en-1-0-0-balearic-shearwater/)) | 《鸟类指令》附件 I；OSPAR |
| 暴风海燕（*Hydrobates pelagicus*） | 825,000（810,000–848,000），趋势未知 | 不列颠和爱尔兰有 147,578 个巢位（2015–2021 年）；历次普查的方法有变化 | 《鸟类指令》附件 I；OSPAR B1 |
| 北贼鸥（*Stercorarius skua*） | 27,600（25,800–30,000），上升 | 不列颠和爱尔兰有 10,971 个领域（2015–2021 年）；此后英国 356 个地点 −76%，到 2023 年从 9,088 个领域降至 2,160 个 ([RSPB 2024](https://files.pca-cpa.org/pcadocs/2024-45/2.%20The%20United%20Kingdom%27s%20Written%20Submission%20-%20Exhibits/Exhibit%20R-0113.pdf)) | OSPAR B1 达标，基于截至 2020 年的数据 |
| 北极燕鸥（*Sterna paradisaea*） | 1,220,000（1,060,000–1,510,000），稳定 | 不列颠和爱尔兰有 33,215 个巢（2015–2021 年），自 1998–2002 年以来 −35% | 《鸟类指令》附件 I；HELCOM 状态良好 |
| 白额燕鸥（*Sternula albifrons*） | 81,600（66,800–101,000），下降 | 英国有 1,403 个巢（2015–2021 年） | 《鸟类指令》附件 I；OSPAR B1 达标；HELCOM 状态良好 |
| 白嘴端凤头燕鸥（*Thalasseus sandvicensis*） | 258,000（160,000–320,000），上升 | 2022 年在欧洲西北部发现 20,531 只成鸟死亡，占繁殖种群的 17% 以上 ([Knief et al. 2024](https://doi.org/10.1017/S0959270923000400)) | 《鸟类指令》附件 I；OSPAR B1 达标；HELCOM 状态良好 |
| 银鸥（*Larus argentatus*） | 1,130,000（1,060,000–1,220,000），下降 | 不列颠和爱尔兰有 74,926 个自然环境中的巢（2015–2021 年），自 1998–2002 年以来 −41% | OSPAR B1；HELCOM 状态良好 |
| 欧绒鸭（*Somateria mollissima*） | 1,410,000（1,220,000–1,630,000），下降 | 瓦登海略低于 185,000 只，而 1990 年代超过 282,000 只 ([Kleefstra et al. 2025](https://stats.sovon.nl/static/publicaties/2025_Migratory_bird_trends.pdf)) | OSPAR B1 未达标；HELCOM 指数 0.196，状态不佳 |
| 丝绒海番鸭（*Melanitta fusca*） | 57,100（36,800–80,300），下降 | 迁徙路线种群 220,000–410,000，门户标注为"上升？"；来源之间不一致 | HELCOM 指数 0.499，状态不佳 |
| 长尾鸭（*Clangula hyemalis*） | 越冬 1,120,000（865,000–1,610,000），下降 | 迁徙路线种群 1,600,000，门户标注为稳定 | AEWA |
| 帝企鹅（*Aptenodytes forsteri*） | 全球：500,000（450,000–520,000），见 [2026 年评估草案](https://forums.birdlife.org/wp-content/uploads/2026/02/Emperor-Penguin.pdf) | 根据卫星影像计数，南极一个扇区自 2009 年以来 −22% ([Fretwell et al. 2025](https://doi.org/10.1038/s43247-025-02345-7))；区间包含零 | 不在欧盟法律范围内 |
| 漂泊信天翁（*Diomedea exulans*） | 全球：每年约 9,616 个繁殖对 | 2023/24 年南乔治亚岛有 1,278 对 ([ESR 57](https://doi.org/10.3354/esr01427)) | ACAP |

[OSPAR 鸟类指标](https://oap.ospar.org/en/versions/2361-en-1-0-0-marine-bird-abundance/)的数据止于 2016 年至 2020 年之间，早于 2021–2022 年的禽流感暴发。因此，北贼鸥、北鲣鸟和白嘴端凤头燕鸥仍通过了阈值，而 2023 年英国受调查地点的计数已不再支持这一结论。**推论：** 与不确定性一样，发布时效也是丰度 EBV 的一项质量属性。

#### 鸻鹬类、雁类和鹤类

| 物种 | 欧洲种群（范围） | 趋势和近期计数 | 政策关联 |
|---|---|---|---|
| 黑尾塍鹬（*Limosa limosa*） | 300,000（272,000–334,000） | PECBMS −68%（1984–2025 年）。西欧迁徙路线种群（63,000–99,000）在下降，冰岛迁徙路线种群（143,000–204,000）在上升 | 《鸟类指令》附件 II；AEWA；NRR 农田鸟类名录 |
| 白腰杓鹬（*Numenius arquata*） | 470,000（405,000–553,000），下降 | PECBMS −33%（1980–2025 年）；迁徙路线种群 610,000–830,000 | 《鸟类指令》附件 II；AEWA；NRR 农田鸟类名录 |
| 蛎鹬（*Haematopus ostralegus*） | 598,000（526,000–692,000），下降 | PECBMS −30%（1980–2025 年）；瓦登海约 325,000 只，而 1987–1995 年为 650,000 只 ([Kleefstra et al. 2025](https://stats.sovon.nl/static/publicaties/2025_Migratory_bird_trends.pdf)) | 《鸟类指令》附件 II；AEWA；HELCOM 状态良好 |
| 红腹滨鹬（*Calidris canutus*） | 越冬 296,000（268,000–325,000），下降 | 迁徙路线种群：*islandica* 310,000–390,000，*canutus* 250,000，均在下降 | 《鸟类指令》附件 II；AEWA |
| 斑尾塍鹬（*Limosa lapponica*） | 越冬 108,000（98,600–119,000），稳定 | 迁徙路线种群：*lapponica* 150,000–180,000，稳定；*taymyrensis* 500,000，下降 | 《鸟类指令》附件 I；AEWA |
| 白颊黑雁（*Branta leucopsis*） | 越冬 939,000（877,000–1,010,000），上升 | 2024 年 7 月一个管理单元内约 160 万只；2026 年 3 月斯瓦尔巴种群 65,516 只（55,558–76,459） ([EGMP 2026](https://pure.au.dk/ws/portalfiles/portal/479524047/EGMP_Population_Status_Assessment_Report_2026.pdf)) | 《鸟类指令》附件 I；AEWA 雁类平台 |
| 灰雁（*Anser anser*） | 越冬 866,000（797,000–975,000），上升 | 2025 年 1 月欧洲西北部越冬 802,320 只 ([EGMP 2026](https://pure.au.dk/ws/portalfiles/portal/479524047/EGMP_Population_Status_Assessment_Report_2026.pdf)) | 《鸟类指令》附件 II；AEWA 雁类平台 |
| 白额雁（*Anser albifrons*） | 越冬 1,420,000（1,180,000–1,970,000），稳定 | 波罗的海和北海迁徙路线种群 1,000,000–1,400,000，稳定；格陵兰种群 15,000，下降 | 《鸟类指令》附件 II；AEWA |
| 小白额雁（*Anser erythropus*） | 420（340–530），下降 | 芬诺斯堪的亚种群 105–120，上升 | 《鸟类指令》附件 I；AEWA |
| 灰鹤（*Grus grus*） | 362,000（309,000–423,000），上升 | PECBMS +581%（1984–2025 年） | 《鸟类指令》附件 I；AEWA |

#### 农田鸟类、森林鸟类和猛禽

| 物种 | 欧洲种群（范围） | 趋势和近期计数 | 政策关联 |
|---|---|---|---|
| 云雀（*Alauda arvensis*） | 1.06 亿（8,780 万–1.32 亿），下降 | PECBMS −60%（1980–2025 年） | 23 个成员国的 NRR 农田鸟类名录 |
| 欧斑鸠（*Streptopelia turtur*） | 6,900,000（5,020,000–9,510,000），下降 | PECBMS −87%（1980–2025 年）。2024 年西部迁徙路线种群为 213 万对，暂停狩猎后自 2021 年以来 +40.5% ([TFRB 2025](https://operationturtledove.org/wp-content/uploads/2025/03/TFRB-25-03-02-Technical-recommendation-2025.pdf))；英国 −98%（1995–2024 年） ([JNCC 2025](https://jncc.gov.uk/our-work/official-statistic-on-turtle-dove-population-trends)) | 《鸟类指令》附件 II；NRR 农田鸟类名录 |
| 灰山鹑（*Perdix perdix*） | 2,820,000（2,290,000–3,750,000），下降 | PECBMS −92%（1980–2025 年） | 《鸟类指令》附件 II；NRR 农田鸟类名录 |
| 凤头麦鸡（*Vanellus vanellus*） | 3,820,000（3,180,000–4,590,000），下降 | PECBMS −72%（1980–2025 年） | 《鸟类指令》附件 II；AEWA；NRR 农田鸟类名录 |
| 黍鹀（*Emberiza calandra*） | 5,210 万（4,220 万–6,780 万），下降 | PECBMS −71%（1980–2025 年） | NRR 农田鸟类名录 |
| 圃鹀（*Emberiza hortulana*） | 8,940,000（7,220,000–11,300,000），下降 | PECBMS −96%（1980–2025 年） | 《鸟类指令》附件 I；NRR 农田鸟类名录 |
| 黄鹀（*Emberiza citrinella*） | 4,550 万（3,900 万–5,400 万），下降 | PECBMS −57%（1980–2025 年） | NRR 农田鸟类名录 |
| 家麻雀（*Passer domesticus*） | 3.16 亿（2.70 亿–3.78 亿），下降 | PECBMS −40%（1980–2025 年） | NRR 农田鸟类名录 |
| 家燕（*Hirundo rustica*） | 6,650 万（5,190 万–8,950 万），下降 | PECBMS −19%（1980–2025 年） | NRR 农田鸟类名录 |
| 普通雨燕（*Apus apus*） | 4,170 万（3,220 万–5,670 万），下降 | PECBMS −36%（1980–2025 年） | 仅《鸟类指令》第 12 条 |
| 褐头山雀（*Poecile montanus*） | 1,880 万（1,400 万–2,540 万），下降 | PECBMS −75%（1980–2025 年） | PECBMS 森林物种 |
| 西方松鸡（*Tetrao urogallus*） | 2,110,000（1,590,000–3,420,000），下降 | 未找到百分比 | 《鸟类指令》附件 I |
| 小鸨（*Tetrax tetrax*） | 228,000（194,000–280,000），下降 | PECBMS −86%（1998–2025 年） | 《鸟类指令》附件 I；NRR 农田鸟类名录（西班牙） |
| 白鹳（*Ciconia ciconia*） | 530,000（502,000–563,000），上升 | PECBMS +92%（1980–2025 年） | 《鸟类指令》附件 I；NRR 农田鸟类名录 |
| 白尾海雕（*Haliaeetus albicilla*） | 24,500（20,900–29,200），上升 | 未找到百分比 | 《鸟类指令》附件 I |
| 赤鸢（*Milvus milvus*） | 70,300（65,100–76,600），上升 | 未找到百分比 | 《鸟类指令》附件 I |
| 西域兀鹫（*Gyps fulvus*） | 75,700（69,600–89,400），上升 | 未找到百分比 | 《鸟类指令》附件 I |

### 陆地和淡水动物：大型哺乳动物有数量，其余多为指数

数量代码：N 为种群规模，D 为密度，IDX 为相对指数，BAG 为狩猎或防控捕获量，OCC 或 DIST 为占有率或分布。OCC、DIST 和 BAG 不是丰度，仅在找不到更好的数据时列出。

#### 大型哺乳动物

| 物种 | 地区和年份 | 最新估算 | 类型 | 趋势 | 政策关联 |
|---|---|---|---|---|---|
| 灰狼（*Canis lupus*） | 欧洲 34 个国家或地区，2023 年；欧盟，2023 年 | 约 23,000 ([欧盟委员会](https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en))；欧盟境内约 20,300 ([欧盟委员会分析 2023](https://www.euromontana.org/wp-content/uploads/2024/01/2023-12-EC-situationofthewolf.pdf)) | N | 自 2016 年以来 +35% | 《栖息地指令》附件 V，由 [指令 (EU) 2025/1237](https://eur-lex.europa.eu/eli/dir/2025/1237/oj/eng) 从附件 IV 移入 |
| 棕熊（*Ursus arctos*） | 欧洲，2023 年 | 20,500 ([欧盟委员会](https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en)) | N | 自 2016 年以来 +17% | 《栖息地指令》附件 II 和 IV |
| 欧亚猞猁（*Lynx lynx*） | 欧洲，2023 年 | 约 9,400 ([欧盟委员会](https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en)) | N | 自 2016 年以来 +12%，但也被描述为变化不大 | 《栖息地指令》附件 II 和 IV |
| 伊比利亚猞猁（*Lynx pardinus*） | 西班牙和葡萄牙，2025 年 | 2,663，其中 542 只为繁殖或占有领域的雌性 ([MITECO 2026](https://www.miteco.gob.es/content/dam/miteco/es/prensa/junio-2026/Informe%20censo%20lince%202025_para%20web.pdf)) | N | 上升 | 《栖息地指令》附件 II 和 IV |
| 貂熊（*Gulo gulo*） | 挪威、瑞典、芬兰，2023 年 | 约 1,300 ([欧盟委员会](https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en)) | N | 自 2016 年以来 +16%，但也被描述为稳定 | 《栖息地指令》附件 II |
| 亚洲胡狼（金豺）（*Canis aureus*） | 欧洲，2023 年 | 至少 150,000；来源称无法作出可靠估算 ([欧盟委员会](https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en)) | N，依据薄弱 | 上升 | 《栖息地指令》附件 V |
| 欧洲野牛（*Bison bonasus*） | 全球，2022 年底 | 10,536，其中野生 8,225 ([Danila 2024](https://mail.technicalgeography.org/pdf/1_2024/10_danila.pdf)) | N | 一年前为 9,554 | 《栖息地指令》附件 II 和 IV |
| 野猪（*Sus scrofa*） | 19 个研究区，主要在东欧 | 每 km² 0.35–15.25 头 ([ENETWILD 2022](https://doi.org/10.2903/sp.efsa.2022.en-7214)) | D | 密度无趋势数据；30 个国家每年猎杀超过 330 万头 ([FACE 2025](https://www.face.eu/wp-content/uploads/2025/07/FACE-ungulate-harvest-report-2025_687f7566.pdf)) | 动物卫生法，而非自然保护法 |
| 马鹿（*Cervus elaphus*） | 欧洲，2000 年代初 | 170 万 ([FACE 2025](https://www.face.eu/wp-content/uploads/2025/07/FACE-ungulate-harvest-report-2025_687f7566.pdf)) | N，较旧 | 1984 年为 110 万 | 《伯尔尼公约》附录 III |
| 西方狍（*Capreolus capreolus*） | 欧洲，2000 年代初 | 950 万，实际数量可能约为其 1.5 倍 ([Burbaitė and Csányi 2009](https://doi.org/10.3176/eco.2009.3.02)) | N，较旧 | 1984 年为 620 万 | 《伯尔尼公约》附录 III |
| 阿尔卑斯羱羊（*Capra ibex*） | 阿尔卑斯山，2015 年 | 55,297（95% CrI 51,157–62,710） ([Brambilla et al. 2020](https://doi.org/10.1111/mam.12194)) | N | 约十年间略有上升 | 《栖息地指令》附件 V |
| 臆羚（岩羚羊）（*Rupicapra rupicapra*） | 阿尔卑斯山及邻近山脉，约 2016 年 | 约 440,000 ([施维茨州](https://www.sz.ch/public/upload/assets/60335/Die_Gaemse_in_der_Schweiz.pdf?fp=1)) | N，依据薄弱 | 瑞士狩猎量从近 20,000（1994 年）降至 11,650（2015 年） | 《栖息地指令》附件 V |
| 非洲草原象（*Loxodonta africana*） | 18 个国家，2014–2015 年 | 352,271（95% CI 334,464–370,078） ([Chase et al. 2016](https://doi.org/10.7717/peerj.2354)) | N | 当时每年约 −8% | CITES 附录 I 和 II |
| 虎（*Panthera tigris*） | 印度，2022 年；全球，2026 年 | 印度 3,682（3,167–3,925） ([PIB 2023](https://www.pib.gov.in/PressReleaseIframePage.aspx?PRID=1943922))；全球约 5,711 ([PIB 2026](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/jul/doc2026728934401.pdf)) | N | 印度每年 +6.1% | CITES 附录 I |
| 山地大猩猩（*Gorilla beringei beringei*） | 维龙加 2015–16 年和布温迪 2018 年 | 至少 1,063 ([大猩猩基金会](https://gorillafund.org/bwindi-census/)) | N | 两个地区均上升 | CITES 附录 I |

#### 小型哺乳动物和蝙蝠

| 物种 | 地区和年份 | 最新估算 | 类型 | 趋势 | 政策关联 |
|---|---|---|---|---|---|
| 欧亚水獭（*Lutra lutra*） | 荷兰，2019/20 年冬季 | 约 450 ([瓦赫宁根](https://edepot.wur.nl/645860)) | N | 自 2002 年重引入以来持续增长 | 《栖息地指令》附件 II 和 IV |
| 欧亚河狸（*Castor fiber*） | 欧亚大陆，2020 年 | 至少约 150 万 ([Halley et al. 2021](https://doi.org/10.1111/mam.12216)) | N | 超过 1998 年数值的三倍 | 《栖息地指令》附件 II 和 IV |
| 原仓鼠（*Cricetus cricetus*） | 阿尔萨斯，2025 年 | 557 个洞穴 ([大区政府 2025](https://www.prefectures-regions.gouv.fr/irecontenu/telechargement/131694/967059/file/CP-ComptageHamsters-091025.pdf)) | IDX | 2024 年为 1,155 个洞穴 | 《栖息地指令》附件 IV |
| 榛睡鼠（*Muscardinus avellanarius*） | 大不列颠，2022 年 | 仅有指数 ([PTES 2023](https://ptes.org/press-release-hazel-dormice-have-declined-by-70-since-2000-new-report-finds/)) | IDX | −70%（2000–2022 年） | 《栖息地指令》附件 IV |
| 花园睡鼠（*Eliomys quercinus*） | 欧洲 | 无种群规模数据 ([综述 2026](https://link.springer.com/article/10.1007/s10344-026-02063-1)) | DIST | 30 年间可能已从多达一半的分布区消失 | 《伯尔尼公约》附录 III |
| 西欧刺猬（*Erinaceus europaeus*） | 大不列颠，2019 年 | 仅有指数 ([刺猬报告 2022](https://www.britishhedgehogs.org.uk/wp-content/uploads/2022/02/SoBH-2022-Final.pdf)) | IDX | 乡村 −50%（1981–2019 年）；城市稳定 | 《伯尔尼公约》附录 III |
| 欧洲水貂（*Mustela lutreola*） | 法国，2014 年；西班牙 | 法国不足 250；西班牙数百只 ([EJWR 2023](https://link.springer.com/article/10.1007/s10344-023-01657-3)) | N，依据薄弱 | 未量化 | 《栖息地指令》附件 II 和 IV |
| 伏翼（*Pipistrellus pipistrellus*） | 大不列颠，2024 年 | 仅有指数 ([JNCC 2026](https://jncc.gov.uk/our-work/bat-monitoring-official-statistics/)) | IDX | +78.2%（1999–2024 年） | 《栖息地指令》附件 IV |
| 小菊头蝠（*Rhinolophus hipposideros*） | 大不列颠，2024 年 | 仅有指数 ([JNCC 2026](https://jncc.gov.uk/our-work/bat-monitoring-official-statistics/)) | IDX | +130.7%（1999–2024 年） | 《栖息地指令》附件 II 和 IV |
| 大鼠耳蝠（*Myotis myotis*） | 欧洲，1,748 个越冬栖息点 | 仅有指数，与另一物种合并统计 ([EEA 2013](https://www.eea.europa.eu/en/analysis/publications/european-bat-population-trends-2013)) | IDX | 每年 +2%（1993–2011 年） | 《栖息地指令》附件 II 和 IV |
| 宽耳蝠（*Barbastella barbastellus*） | 欧洲，973 个越冬栖息点 | 仅有指数 ([EEA 2013](https://www.eea.europa.eu/en/analysis/publications/european-bat-population-trends-2013)) | IDX | 每年 +4%（1993–2011 年） | 《栖息地指令》附件 II 和 IV |

#### 两栖动物和爬行动物

| 物种 | 地区和年份 | 最新估算 | 类型 | 趋势 | 政策关联 |
|---|---|---|---|---|---|
| 大冠蝾螈（*Triturus cristatus*） | 英国，1989–2018 年 | 22,280 个被占用的 1 km 网格单元 ([JNCC 第 17 条报告](https://hub.jncc.gov.uk/jncc-assets/Art17/S1166-UK-Habitats-Directive-Art17-2019.pdf)) | DIST | 报告为稳定 | 《栖息地指令》附件 II 和 IV |
| 大蟾蜍（普通蟾蜍）（*Bufo bufo*） | 荷兰，2025 年 | 仅有指数 ([RAVON 2025](https://www.ivn.nl/app/uploads/sites/22/2025/12/Balans-2025-los.pdf)) | IDX | 约 −40%（2008–2025 年） | 《伯尔尼公约》附录 III |
| 黄条背蟾蜍（*Epidalea calamita*） | 爱尔兰，2018 年 | 8,250 只成体（所有假设下为 6,597–25,597） ([Reyne et al. 2019](https://www.npws.ie/sites/default/files/publications/pdf/IWM107.pdf)) | N | 2016 年为 9,914，2017 年为 4,458；作者建议不要依赖总数 | 《栖息地指令》附件 IV |
| 火蝾螈（*Salamandra salamandra*） | 荷兰 | 仅有指数 ([EID 2016](https://doi.org/10.3201/eid2207.160109)) | IDX | *Bsal* 真菌传入后七年内 −99.9% | 《伯尔尼公约》附录 III |
| 欧洲泽龟（*Emys orbicularis*） | 威尼斯附近的一处湿地 | 1,009 ± 365 ([标记重捕 2021](https://doi.org/10.1080/03949370.2020.1870567)) | N，单一地点 | 无 | 《栖息地指令》附件 II 和 IV |
| 捷蜥蜴（*Lacerta agilis*） | 荷兰，2025 年 | 指数 126（117–136），1994 年 = 100 ([CBS 2026](https://www.cbs.nl/nl-nl/nieuws/2026/45/5-van-de-7-reptielensoorten-gaan-achteruit-alleen-muurhagedis-neemt-toe)) | IDX | 高于 1994 年，但仅为 2014 年峰值 256 的一半 | 《栖息地指令》附件 IV |

#### 昆虫和淡水无脊椎动物

英国蝴蝶趋势的时段为 1976 年（嘎霾灰蝶为 1983 年，金堇蛱蝶为 1981 年）至 2025 年 ([JNCC 2026](https://jncc.gov.uk/our-work/official-statistic-on-abundance-of-uk-butterflies/))。欧盟的变化率是从[草地蝴蝶指数报告](https://doi.org/10.5281/zenodo.18414228)的图中读取的，因此为近似值。

| 物种 | 地区和年份 | 最新估算 | 类型 | 趋势 | 政策关联 |
|---|---|---|---|---|---|
| 普蓝眼灰蝶（*Polyommatus icarus*） | 欧盟，2024 年；英国，2025 年 | 仅有指数 | IDX | 欧盟每年约 −1.6%；英国 −28%，不显著 | NRR 草地蝴蝶指数 |
| 嘎霾灰蝶（大蓝蝶）（*Phengaris arion*） | 欧盟，2024 年；英国，2025 年 | 仅有指数 | IDX | 欧盟每年约 −4%；英国重引入后 +1,866% | 《栖息地指令》附件 IV；NRR 指数 |
| 金堇蛱蝶（*Euphydryas aurinia*） | 欧盟，2024 年；英国，2025 年 | 仅有指数 | IDX | 欧盟不确定；英国 +2%；英格兰 −55% | 《栖息地指令》附件 II；NRR 指数 |
| 墙眼蝶（*Lasiommata megera*） | 欧盟，2024 年；英国，2025 年 | 仅有指数 | IDX | 欧盟每年约 −4.5%；英国 −83% | NRR 指数 |
| 莽眼蝶（*Maniola jurtina*） | 欧盟，2024 年；英国，2025 年 | 仅有指数 | IDX | 欧盟稳定；英国 −1% | NRR 指数 |
| 荨麻蛱蝶（*Aglais urticae*） | 英国，2025 年 | 仅有指数 | IDX | −87%（1976–2025 年） | 无；未纳入欧盟指数 |
| 帝王蝶（黑脉金斑蝶）（*Danaus plexippus*） | 墨西哥，2025–26 年冬季 | 占据森林 2.93 ha ([Monarch Watch 2026](https://monarchwatch.org/blog/2026/03/17/monarch-population-status-55/)) | IDX（面积） | 一年前为 1.79 ha | 不在欧盟法律范围内 |
| 欧洲熊蜂（地熊蜂）（*Bombus terrestris*） | 大不列颠，2025 年 | 步行每公里约 1.8 只，从图中读取 ([BeeWalk 2026](https://www.bumblebeeconservation.org/wp-content/uploads/2026/03/BeeWalk-Annual-Report-2026-02.26.pdf)) | IDX | 无明显趋势（2010–2025 年） | NRR 传粉者目标 |
| 藓状熊蜂（*Bombus muscorum*） | 大不列颠，2025 年 | 步行每公里约 0.4 只，从图中读取 ([BeeWalk 2026](https://www.bumblebeeconservation.org/wp-content/uploads/2026/03/BeeWalk-Annual-Report-2026-02.26.pdf)) | IDX，依据薄弱 | 低于 2010–2013 年水平；未作检验 | NRR 传粉者目标 |
| 黑带食蚜蝇（*Episyrphus balteatus*） | 不列颠南部 | 每年迁徙个体多达 40 亿只，两个物种合并统计 ([埃克塞特大学 2019](https://news-archive.exeter.ac.uk/2019/june/title_720384_en.html)) | N（通量） | 约十年间相当稳定 | NRR 传粉者目标 |
| 欧洲深山锹甲（*Lucanus cervus*） | 14 个欧洲国家 | 尚无估算；148 条样线 ([Insects 2021](https://doi.org/10.3390/insects12090813)) | 监测计划 | 未发布 | 《栖息地指令》附件 II |
| 黄翅赤蜻（*Sympetrum flaveolum*） | 德国，1980–2016 年 | 被占用网格单元 × 0.01 ([Bowler et al. 2021](https://doi.org/10.1111/ddi.13274)) | OCC | 德国蜻蜓中降幅最大 | 无 |
| 珍珠蚌（欧洲淡水珍珠贝）（*Margaritifera margaritifera*） | 瑞典，1990 年代 | 约 300 万或约 800 万 ([欧洲委员会](https://rm.coe.int/168074690e)) | N，较旧 | 未量化 | 《栖息地指令》附件 II 和 V |
| 厚壳珠蚌（*Unio crassus*） | 德国一个联邦州，2007 年 | 约 150 万 ([Zettler and Jueg 2007](https://www.io-warnemuende.de/files/bio/ag-benthische-organismen/pdf/zettler_und_jueg-2007-unio-crassus.pdf)) | N，较旧 | 德国种群已丧失约 90% | 《栖息地指令》附件 II 和 IV |
| 贵族螯虾（*Astacus astacus*） | 瑞典，2025 年 | 无种群规模数据 ([SLU 2025](https://www.slu.se/en/news/2025/07/the-noble-crayfish-in-danger/)) | 种群占比 | 自 1900 年代初以来 98% 的种群已消失 | 《栖息地指令》附件 V |
| 白爪螯虾（*Austropotamobius pallipes*） | 英国，1994–2018 年 | 933 个被占用的 1 km 网格单元 ([JNCC 第 17 条报告](https://hub.jncc.gov.uk/jncc-assets/Art17/S1092-UK-Habitats-Directive-Art17-2019.pdf)) | DIST | 下降 | 《栖息地指令》附件 II 和 V |

#### 入侵物种和植物

| 物种 | 地区和年份 | 最新估算 | 类型 | 趋势 | 政策关联 |
|---|---|---|---|---|---|
| 麝鼠（*Ondatra zibethicus*） | 荷兰，2025 年 | 捕获 84,438 只 ([NL Times 2026](https://nltimes.nl/2026/01/30/dutch-water-boards-capture-84438-muskrats-2025-invasive-rodents-threaten-dikes)) | BAG | 比 2024 年高出 28% 以上 | 欧盟入侵物种名录 |
| 貉（*Nyctereutes procyonoides*） | 下萨克森州，2023/24 年 | 4,193 只被猎杀或发现死亡 ([狩猎报告](https://www.ml.niedersachsen.de/download/211767/Landesjagdbericht_2023_2024.pdf)) | BAG | 最高值为 2019 年的 4,715 | 欧盟入侵物种名录 |
| 黄脚胡蜂（*Vespa velutina*） | 英国，截至 2025 年 9 月 | 72 个巢 ([APHA 2025](https://aphascience.blog.gov.uk/2025/09/01/tracking-technology-taking-on-the-yellow-legged-hornet/)) | 发现记录 | 2024 年为 24 个巢 | 欧盟入侵物种名录 |
| 通讯螯虾（*Pacifastacus leniusculus*） | 英格兰北部的一条溪流 | 每 m² 20.5–110.4 只 ([Chadwick et al. 2020](https://doi.org/10.1111/1365-2664.13758)) | D，单一地点 | 无；仅 2.3% 的个体大到可被标准诱捕笼捕获 | 欧盟入侵物种名录 |
| 杓兰（*Cypripedium calceolus*） | 英国，2018 年 | 至少 2 株原生植株 ([JNCC 第 17 条报告](https://hub.jncc.gov.uk/jncc-assets/Art17/S1902-UK-Habitats-Directive-Art17-2019.pdf)) | N | 稳定（2007–2018 年） | 《栖息地指令》附件 II |

是否列入欧盟入侵物种名录，依据的是 2016 年和 2017 年的条例。2025 年 7 月的更新是否改变了名录，未作核对（未经核实）。

### 本目录对物种丰度 EBV 的意义

- **接近该定义的物种很少。** 欧洲鲸豚类和地中海红海龟（蠵龟）有带不确定性的模型化密度。对于其他大多数物种，已发布的产品是全国总数、种群资源生物量或指数。
- **不确定性的提供参差不齐。** 鲸豚类、鱼类种群和大多数鸟类的规模数据有区间。狼、熊、猞猁和貂熊的欧洲总数在所查阅的页面上没有区间。
- **报告单位掩盖了占有率。** 英国第 17 条报告中大冠蝾螈和白爪螯虾的"种群"数值，是被占用的 1 km 网格单元数，属于分布而非丰度。
- **单一的物种级趋势可能掩盖走向相反的种群。** 黑尾塍鹬在西欧迁徙路线上下降，在冰岛迁徙路线上则上升。嘎霾灰蝶在欧盟下降，在英国则在恢复。
- **冲击快于报告。** 禽流感使英国受调查地点的北贼鸥减少了 76%，而基于截至 2020 年数据的指标仍显示达标。

**建议：** 从计数、努力量和空间模型已经齐备的物种入手，建立物种级 EBV 立方体：港湾鼠海豚和短吻真海豚（SCANS）、红海龟（蠵龟）（开放的 5 km 网格），以及常见农田鸟类和草地蝴蝶（按标准规程进行的样点计数）。鱼类生物量应作为带有自身单位的独立指标存储，而不是换算为个体数。对于狼、猞猁和水獭，应先按报告单位发布带区间的总数，仅在标记重捕数据允许时再增加网格。

**本目录的空缺：** 《鸟类指令》第 12 条 2019–2024 年的结果、GFCM 评估的地中海鱼类种群、2021–2023 年的爱尔兰鲸豚类调查，以及波罗的海主体海域鼠海豚的新估算，均无法获得或无法打开。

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
| ACCOBAMS | 《关于养护黑海、地中海和毗连大西洋海域鲸目动物的协定》（Agreement on cetaceans of the Black Sea, Mediterranean Sea and contiguous Atlantic area） |
| AEWA | 《非洲-欧亚迁徙水鸟协定》（African-Eurasian Migratory Waterbird Agreement） |
| AGB | 地上生物量（Above-ground biomass） |
| AOPC | 气候大气观测专家组（Atmospheric Observation Panel for Climate） |
| BII | 生物多样性完整性指数（Biodiversity Intactness Index） |
| BioEco | GOOS 生物与生态系统专家组（GOOS Biology and Ecosystems panel） |
| BMD | Biodiversity Meets Data（地平线欧洲项目） |
| C3S | 哥白尼气候变化服务（Copernicus Climate Change Service） |
| CAPTAIN | 基于人工智能的保护区优先排序（Conservation Area Prioritization Through Artificial Intelligence） |
| CBD | 生物多样性公约（Convention on Biological Diversity） |
| CCAMLR | 南极海洋生物资源养护委员会（Commission for the Conservation of Antarctic Marine Living Resources） |
| CDR | 气候数据记录（Climate data record） |
| CDS | 气候数据存储库（Climate Data Store） |
| CEOS | 地球观测卫星委员会（Committee on Earth Observation Satellites） |
| CGMS | 气象卫星协调组（Coordination Group for Meteorological Satellites） |
| CFP | 欧盟共同渔业政策（EU Common Fisheries Policy） |
| CITES | 《濒危野生动植物种国际贸易公约》（Convention on International Trade in Endangered Species of Wild Fauna and Flora） |
| CLMS | 哥白尼陆地监测服务（Copernicus Land Monitoring Service） |
| CMEMS | 哥白尼海洋环境监测服务（Copernicus Marine Environment Monitoring Service） |
| CV | 变异系数（Coefficient of variation） |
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
| HELCOM | 波罗的海海洋环境保护委员会（Baltic Marine Environment Protection Commission） |
| HMSC | 物种群落分层建模（Hierarchical Modelling of Species Communities） |
| ICCAT | 国际大西洋金枪鱼养护委员会（International Commission for the Conservation of Atlantic Tunas） |
| ICES | 国际海洋考察理事会（International Council for the Exploration of the Sea） |
| IOC | 政府间海洋学委员会（Intergovernmental Oceanographic Commission，联合国教科文组织） |
| ISC | 国际科学理事会（International Science Council） |
| KCBD | 生物多样性知识中心（Knowledge Centre for Biodiversity） |
| LAI | 叶面积指数（Leaf area index） |
| LCIE | 欧洲大型食肉动物倡议（Large Carnivore Initiative for Europe） |
| LPI | 地球生命力指数（Living Planet Index） |
| MBON | 海洋生物多样性观测网络（Marine Biodiversity Observation Network） |
| MSFD | 海洋战略框架指令（Marine Strategy Framework Directive） |
| NAMMCO | 北大西洋海洋哺乳动物委员会（North Atlantic Marine Mammal Commission） |
| NASS | 北大西洋目视调查（North Atlantic Sightings Surveys） |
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
| SSB | 产卵群体生物量（Spawning stock biomass） |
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
| OSPAR Common Indicator M-3 | OSPAR Commission | 灰海豹与港海豹的丰度和分布，QSR 2023 | https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/ | OSPAR 条款（未经核实） |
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
| ICES Stock Assessment Database | ICES | 按种群和年份列出的种群规模、捕捞压力和参考点 | https://sag.ices.dk/SAG_API/api/StockList?year=2026 | ICES 数据政策（未经核实） |
| Mediterranean loggerhead density model | Duke University / NUWC | 海龟密度和 CV 的 5 km 网格，2003–2018 年均值 | https://seamap.env.duke.edu/models/NUWC/Med/ | 未说明 |
| ICES Joint Cetacean Data Programme | ICES | 鲸豚类调查努力量和目击记录，包括 SCANS-II 和 SCANS-III | https://cetaceans.ices.dk/inventory | 公开记录为 CC BY 4.0 |
| CeNoBS Black Sea aerial survey 2019 | EMODnet Biology / VLIZ | 海洋哺乳动物目击记录 | https://doi.org/10.14284/475 | 未检查 |
| HELCOM seal data 2016–2021 | HELCOM | 三种海豹的计数和上岸点，shapefile 格式 | https://metadata.helcom.fi/geonetwork/srv/api/records/6f3204c5-dd3f-497b-b16e-2b092daba924 | CC BY |
| NAMMCO abundance workbook | NAMMCO | 各次调查经认可的鲸豚类估算值，1987–2018 年 | https://nammco.no/wp-content/uploads/2021/03/best-abundance-estimate_all-species-_all-surveys_updated140321-gd.xlsx | 未说明 |
| PECBMS indices and trends, version 9 | PECBMS | 各物种的年度指数和趋势，以及国家覆盖情况 | https://doi.org/10.5281/zenodo.18354395 | CC BY 4.0 |
| Seabirds Count, 2015–2021 | JNCC | 英国和爱尔兰约 22,000 条繁殖群记录 | https://data.jncc.gov.uk/data/63f0ea40-485d-46dd-b967-150df90a7b2b/comparative-seabirds-count-dataset-revised-20240708.xlsx | 见资源页面 |
| Birds Directive Article 12, 2013–2018 | EEA | 各国鸟类种群规模和趋势，10 km 分布 | https://www.eea.europa.eu/en/datahub/datahubitem-view/96e1b9b1-ee94-4547-ad61-8059df7240bf | 见 datahub 记录 |
| UK butterfly trends, 2026 release | JNCC / UKBMS | 1976 至 2025 年的物种趋势 | https://jncc.gov.uk/media/3redsz0q/official-statistic-data-uk-butterfly-abundance-2026-release.xlsx | 未检查 |
| Large carnivore distribution 2017–2022/23 | LCIE | 狼、熊、猞猁、狼獾和胡狼的 10 km 出现数据；为分布，而非丰度 | https://doi.org/10.5061/dryad.3xsj3txrc | 下载需登录 |
| KRILLBASE | British Antarctic Survey | 磷虾和樽海鞘的网采密度，1926–2016 年 | https://doi.org/10.5285/8b00a915-94e3-4a04-a903-dd4956346439 | 未检查 |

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
| Waterbird Populations Portal | 迁飞路线种群规模、趋势和 1% 阈值 | https://wpp.wetlands.org/explore |
| PECBMS | 欧洲常见鸟类的趋势 | https://pecbms.info/trends-and-indicators/species-trends/ |
| HELCOM indicators | 波罗的海的海豹、鼠海豚、水鸟、鲑鱼和海鳟 | https://indicators.helcom.fi |
| EU large carnivores | 狼、熊、猞猁、狼獾和胡狼的种群概况 | https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en |
| ICCAT databases | 金枪鱼和鲨鱼的渔获量、努力量和体长数据 | https://www.iccat.int/en/accesingdb.html |
| ENETWILD | 统一整理的野生哺乳动物密度和狩猎数据 | https://enetwild.com/ |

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
| ICES Stock Assessment Database | `https://sag.ices.dk/SAG_API/api/SummaryTable?assessmentKey=22468`（键值来自 `/StockList?year=2026`） | 种群规模及其区间、补充量和捕捞压力的 JSON 时间序列 | 开放，无需密钥；2026 年 12 月 23 日已核实 |
| ICES DATRAS survey index | `https://datras.ices.dk/WebServices/DATRASWebService.asmx/getIndices?survey=NS-IBTS&year=2025&quarter=1&species=126436` | 各年龄的 XML 丰度指数（此处为北海鳕鱼） | 开放，无需密钥；2026 年 12 月 23 日已核实 |
| WoRMS REST | `https://www.marinespecies.org/rest/AphiaRecordsByName/Phocoena%20phocoena?like=false&marine_only=false` | 海洋物种的接受名和 AphiaID，JSON 格式 | 开放；2026 年 12 月 23 日已核实 |
| GBIF species match | `https://api.gbif.org/v1/species/match?name=Canis%20lupus` | 地图所用的接受名和分类单元键值，JSON 格式 | 开放，无需密钥；2026 年 12 月 23 日已核实 |
| EEA Article 12 map service | `https://bio.discomap.eea.europa.eu/arcgis/rest/services/Article_12/BirdsDirective_ART_12_version_2020_08_public_VM/MapServer` | 已报告的鸟类分布多边形 | 开放；2026 年 12 月 23 日已核实 |

## 参考文献

- Belletti, B. et al. (2020). More than one million barriers fragment Europe's rivers. *Nature* 588: 436–441. https://doi.org/10.1038/s41586-020-3005-2
- Bennett, J.R. et al. (2018). Value of information for monitoring decisions under limited budgets. *Journal of Applied Ecology*. https://gilbert.eeb.utoronto.ca/files/2019/11/Bennett_et_al-2018-Journal_of_Applied_Ecology.pdf （标题和 DOI 10.1111/1365-2664.13132 未经核实）
- BirdLife International (2021). *European Red List of Birds*. Publications Office of the European Union. https://doi.org/10.2779/148326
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
- DiMatteo, A. et al. (2022). Mediterranean loggerhead turtle abundance. *Frontiers in Marine Science*. https://doi.org/10.3389/fmars.2022.930412
- European Commission (n.d.). Large carnivore populations across Europe. https://environment.ec.europa.eu/topics/nature-and-biodiversity/habitats-directive/large-carnivores/large-carnivore-populations-across-europe_en
- Harris, S.J. et al. (2026). *Seabird Population Trends and Causes of Change: 1986–2024*. BTO Research Report 795. https://www.bto.org/sites/default/files/bto-jncc-rspb-seabird-montoring-programme-annual-report-2024.pdf
- ICES (2026). European eel throughout its natural range, advice for 2027. https://doi.org/10.17895/ices.advice.30932042
- ICES/NAFO/NAMMCO (2023). WGHARP report. *ICES Scientific Reports* 5:96. https://nammco.no/wp-content/uploads/2023/10/wgharp2023.pdf
- Kleefstra, R. et al. (2025). *Trends of migratory and wintering waterbirds in the Wadden Sea 1987/1988–2022/2023*. Common Wadden Sea Secretariat. https://stats.sovon.nl/static/publicaties/2025_Migratory_bird_trends.pdf
- NAMMCO (2026). NASS 2024 updates, NAMMCO/33/14. https://nammco.no/wp-content/uploads/2026/03/14_nass-2024-updates_nammco33-2026.pdf
- Owen, K. et al. (2024). A negative trend in abundance and an exceeded mortality limit call for conservation action for the Vulnerable Belt Sea harbour porpoise population. *Frontiers in Marine Science*. https://doi.org/10.3389/fmars.2024.1289808
- Paiu, R.-M. et al. (2024). Density and abundance estimates of cetaceans in the Black Sea through aerial surveys (ASI/CeNoBS). *Frontiers in Marine Science*. https://doi.org/10.3389/fmars.2024.1248950
- Panigada, S. et al. (2024). The ACCOBAMS survey initiative: the first synoptic assessment of cetacean abundance in the Mediterranean Sea through aerial surveys. *Frontiers in Marine Science*. https://doi.org/10.3389/fmars.2023.1270513
- PECBMS (2026). Species trends, 2026 update. https://pecbms.info/trends-and-indicators/species-trends/
- SCOS (2025). *Scientific advice on matters related to the management of seal populations*. Sea Mammal Research Unit. https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf
- Sørensen, I.H., Germain, R.R., Koffijberg, K., van Irsel, J., Madsen, J. (2026). *Population Status and Assessment Report 2026*. EGMP Technical Report 29. https://pure.au.dk/ws/portalfiles/portal/479524047/EGMP_Population_Status_Assessment_Report_2026.pdf
- Tremlett, C.J., Morley, N., Wilson, L.J. (2024). *UK seabird colony counts in 2023 following the 2021–22 outbreak of Highly Pathogenic Avian Influenza*. RSPB Research Report 76. https://files.pca-cpa.org/pcadocs/2024-45/2.%20The%20United%20Kingdom%27s%20Written%20Submission%20-%20Exhibits/Exhibit%20R-0113.pdf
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
