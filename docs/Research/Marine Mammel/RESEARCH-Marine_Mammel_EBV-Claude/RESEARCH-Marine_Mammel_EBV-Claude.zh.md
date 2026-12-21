# 将 BMD 的五个 EBV 转化为分级产品

这些优先 EBV 都可以交付，但每个 EBV 可以按不同的标准构建，而 BMD 能做出的最明确的贡献，就是公开说明所采用的标准。GEO BON 将物种丰度 EBV 定义为 **“在连续空间和时间单元上预测的个体数量”**（[GEO BON](https://geobon.org/ebvs/what-are-ebvs/)）。这意味着它是附带不确定性的模型输出，而不是一张调查计数表。其分辨率应与现有证据和可接受的不确定性水平相匹配（[Jetz et al. 2019](https://www.doi.org/10.1038/S41559-019-0826-1)），这正是同事提出的“精度取决于数据可获得性”这一想法的原始形式。就海洋哺乳动物而言，**港海豹和灰海豹是合适的首要目标**。西北欧陆架已有 OSPAR M-3、HELCOM 的定量海豹指标、年度国家计数以及新的 5 km 海上密度图。相比之下，EuropaBON 仅将海洋哺乳动物作为*分布* EBV 编制模板，并且未报告任何欧盟层面的数据整合（[EuropaBON 模板](https://zenodo.org/records/10680436)）。现有 BAT 与海洋 EBV（海草、底栖无脊椎动物）匹配良好，在丰度方面较弱，并且完全不覆盖陆地连通性或淡水生境。一个跨领域的“缺口与精度图层”可以将它们联系起来。它将为每个 EBV 提供一个数据等级和一幅不确定性地图，而该地图可以输入 BAT-CAPTAIN，用于探讨在哪里开展新的监测最能改变决策。本报告区分了已核实的事实（附引用）、代码库事实（于 2026 年 12 月 18 日在 `C:/DockerShare/BATs` 中核查）和建议（已如此标注）。

## 物种丰度要求带不确定性的全覆盖建模计数

**已核实。** GEO BON 列出了 **6 个 EBV 类别和 21 个 EBV 名称**。“物种丰度”与“物种分布”同属物种种群类别，后者定义为同一连续单元上的出现*概率*（[GEO BON](https://geobon.org/ebvs/what-are-ebvs/)）。这一措辞来自 Jetz et al.（2019）。该论文描述了一个空间–时间–物种“立方体”，其分辨率“经调整以反映现有证据和可接受的不确定性水平”。论文指出，原始数据稀疏的问题可以通过模型和遥感协变量来克服，从而得到“在空间和时间上连续、范围覆盖全球”的预测（[Jetz et al. 2019](https://www.doi.org/10.1038/S41559-019-0826-1)）。论文还指出，丰度比分布难交付得多。该定义**没有规定固定的粒度或时间步长**。GEO BON 的交换格式是 EBVCube netCDF（CF 1.8/ACDD 1.3，维度为 lon × lat × time × entity），使用 `ebvcube` R 包构建，并发布在 EBV Data Portal 上。其元数据要求有效的 `ebv_class`/`ebv_name` 组合、一个领域以及 ISO 8601 时间分辨率。**它没有专门的不确定性字段**，因此不确定性通常作为额外的指标存储（[ebvcube 参考手册](https://ftp.fau.de/cran/web/packages/ebvcube/refman/ebvcube.html)）。

在欧洲层面，EuropaBON 最初确定了 **70 个与政策相关的 EBV**，并开展了一项长达 297 页的工作流程模板工作（[EuropaBON 模板](https://zenodo.org/records/10680436)）。其 2026 年路线图将主干扩展到 **84 个 EBV**，并提议设立一个欧洲生物多样性观测协调中心（[UvA 新闻](https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system)）。BMD 的五个优先事项中有四个与 EuropaBON 模板名称完全或几乎一致：陆地生态系统生境类型的连通性、海洋海草生境的生态系统分布，以及淡水 EUNIS 生境的生态系统分布。“底栖无脊椎动物群落组成”仅与 EuropaBON 的“底栖海洋无脊椎动物物种分布”以及淡水“底栖无脊椎动物 EQR”大致对应。EuropaBON 有鸟类、鱼类、蝴蝶和部分陆地哺乳动物的丰度模板，但**没有“海洋哺乳动物物种丰度”模板**（[EuropaBON 模板](https://zenodo.org/records/10680436)）。

**推论。** 由此得出两点结论。第一，OSPAR 上岸计数是 EBV 的*输入*。EBV 是建模得到的网格化或全单元预测计数，每个值都应附带标准差（SD）或可信区间。第二，BMD 的海洋哺乳动物丰度 EBV 填补了 EuropaBON 留下的空白，它是全球 EBV 的*区域实现*，应在立方体元数据中声明（空间范围 = 区域）。一种实用的编码方式是每个 EBV 一个 EBVCube，指标为 `abundance_mean`、`abundance_sd`（或置信区间下限和上限）以及分类指标 `data_tier`，实体 = 物种。由于指标是自由定义的，这种做法仍在标准范围之内。

## 海豹是最易实现的首个海洋哺乳动物丰度 EBV

**已核实，OSPAR。** M-3“海豹丰度与分布”涵盖港海豹（*Phoca vitulina*）和灰海豹（*Halichoerus grypus*）。它基于上岸计数，其中港海豹在八月换毛期计数，按沿海评估单元（AU）以 **1992 年基线** 进行评估（[OSPAR IA2017 M3](https://oap.ospar.org/en/ospar-assessments/intermediate-assessment-2017/biodiversity-status/marine-mammals/seal-abundance-and-distribution/)）。QSR 2023 版本将覆盖范围扩展到第 II 区和整个第 III 区（[OSPAR M3 QSR 2023](https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/)）。QSR 2023 的结论是 **“海豹和小型齿鲸的状况不佳”**。由于数据有限，大北海的置信度为中等，凯尔特海和比斯开湾/伊比利亚沿岸的置信度较低（[OSPAR QSR 2023 状态](https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/)）。灰海豹总体呈增长趋势，港海豹则涨跌不一，部分 AU 出现下降。M-5 灰海豹幼崽产量是一个次级替代指标，其北极水域的覆盖仅限于冰岛，而冰岛的幼崽产量正在下降（[OSPAR M5](https://oap.ospar.org/en/versions/2336-en-1-0-0-grey-seal-pup-production/)）。英国在其 2024 年 MSFD 良好环境状态（GES）评估中使用了 M-3（[Cefas MOAT](https://moat.cefas.co.uk/biodiversity-food-webs-and-marine-protected-areas/seals/abundance-and-distribution/)）。

**已核实，HELCOM 和国家数据系列。** HELCOM HOLAS 3 比 OSPAR 更为定量，是带有明确精度的 EBV 的现成模板。灰海豹计数约 **42,000 只，按 70% 上岸比例推算约为 60,000 只**。极限参考水平为 10,000。5.1%/年的增长率以 80% 的贝叶斯支持度与 7%/年的阈值进行检验，因此该趋势未达到 GES（[HELCOM 灰海豹](https://indicators.helcom.fi/indicator/grey-seal-abundance)）。所有港海豹单元均未达到 GES（[HELCOM 港海豹](https://indicators.helcom.fi/indicator/harbour-seal-abundance/)）。然而，爱沙尼亚 2024 年的 MSFD 报告称灰海豹达到了 GES（[WISE Marine EE](https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/ee/bal/d1.2/art8-2024/@@view-report-data-2024)），这种国家与区域之间的不一致正是透明的 EBV 能够揭示的。在英国，SCOS 2025 估计有 **36,956 只港海豹（95% CI 30,236–49,274）**，比上一次综合估计低约 16%，所用上岸比例为 0.72（CI 0.54–0.88）。所有港海豹数量超过 250 只的 SMU 都在下降或已枯竭，而灰海豹幼崽产量创下 79,122 只的纪录。SCOS 还警告，资金减少可能导致调查频率降低（[SCOS 2025](https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf)）。2025 年瓦登海换毛期计数稳定在约 23,954 只（[CWSS](https://waddensea-worldheritage.org/news/high-numbers-harbour-seal-pup-wadden-sea-despite-long-term-population-decline)）。爱尔兰港海豹自 2003 年以来增加了约 37%（[NPWS IWM 158](https://www.npws.ie/sites/default/files/publications/pdf/IWM158.pdf)）。关键的是，Carter et al.（2026）利用 842 只带标记的海豹，按 ICES 上岸计数进行缩放（不包括挪威），以 **5 km 分辨率对整个西北欧陆架的海上密度** 进行了建模（[Carter et al. 2026](https://doi.org/10.1111/1365-2664.70236)）。

**已核实，替代方案。** 鲸类已有与“连续单元”措辞相符的 DSM 密度面。最新的是 SCANS-IV 2022（[Gilles et al. 2025](https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022)）和 ACCOBAMS 2018 调查（[ASI](https://accobams.org/main-activites/accobams-survey-initiative-2/asi-preliminary-results/)），但它们大约每十年才重复一次。地中海僧海豹种群小且分散，已发表的估计从约 450–600 只成熟个体到约 800–1,000 只不等（[IUCN](https://iucn.org/node/45893?language=fr)）。

**建议。** 以 *P. vitulina* 和 *H. grypus* 作为“物种组”，在接受十年时间步长后再将港湾鼠海豚作为第二个实体。将僧海豹作为站点级种群规模产品，而非网格化 EBV。分五步构建生产链：

1. 从 ICES WGMME、HELCOM 海豹专家组、TSEG/CWSS、SCOS、NPWS 和 IMR 收集按 AU、按年份的计数（换毛期计数；灰海豹为幼崽产量加八月计数）。
2. 用遥测得出的上岸比例校正计数。
3. 对每个 AU 拟合贝叶斯状态空间趋势模型，以填补无调查的年份。
4. 利用 Carter et al. 的使用图将丰度分配到海上。
5. 将全部三个不确定性来源传递到每个网格单元和每个 AU 的区间中。

随后应按 OSPAR 方式报告每个 AU 的结果：下降、稳定、增长，或在区间跨越阈值时报告为“不确定”。10 km ETRS89 第 17 条网格（[data.gov.ie](https://data.gov.ie/dataset/seal-distribution)）是天然的输出网格，因为成员国在《栖息地指令》报告中重复使用它。**未核实：** M-3 的确切数值阈值。根据记忆和截断的摘录，阈值指向自基线以来下降超过 25%，可能还附有年变化率条款，但 OSPAR 页面返回了 HTTP 403。引用前请核查 CEMP 指南（[OSPAR 文件 38980](https://www.ospar.org/documents?v=38980)）。同样未核实的是：Carter et al. 的网格是否已公开存档，以及是否存在统一的公开逐站点计数数据集。目前未找到此类数据，这是主要的数据获取风险。

## 四个生境与群落 EBV 的成熟度差异很大

**海草（已核实）。** 最佳的泛欧基线是 EMODnet 的 **2023 年海草 EOV 综合产品**。它将 EMODnet 调查图与 UNEP-WCMC v7.1 合并，不定期更新，其多边形图层标注为“正在进行中”（[EMODnet 记录](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5)）。基于 Sentinel-2 的 *Posidonia oceanica* 制图 **以 2,480 个野外点、最深至 25 m 验证，总体精度约为 72%**（[Traganos et al. 2022](https://www.frontiersin.org/articles/10.3389/fmars.2022.871799)）。欧洲约三分之一的海草面积已经丧失（[de los Santos et al. 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6659699)），OSPAR 将大叶藻床列为受威胁和/或衰退的生境（[OSPAR](https://ospar.org/work-areas/bdc/species-habitats/list-of-threatened-declining-species-habitats/habitats/zostera-beds)）。海草属于《自然恢复条例》海洋附件 II 的第 1 组（[Seas At Risk 指南](https://seas-at-risk.org/wp-content/uploads/2025/12/Implementing-the-EU-Nature-Restoration-Regulation-at-Sea.pdf)），因此成员国需要基线范围和状况数据。现有产品都不是全覆盖的时间序列，而且光学遥感在浑浊的北海和波罗的海水域中无法使用。

**底栖无脊椎动物（已核实）。** “群落组成”是 GEO BON 的一个类别，涵盖群落丰度以及分类、性状和相互作用多样性（[GEO BON](https://geobon.org/ebvs/what-are-ebvs/)）。已有若干现成的数据来源。EMODnet Biology 发布了一个可复现的网格化 **北海–波罗的海大型底栖动物丰度产品**（[EMODnet 6648](https://emodnet.ec.europa.eu/geonetwork/srv/api/records/6d617269-6e65-696e-666f-000000006648)）。HELCOM 的 BQI 覆盖盐跃层以上的开阔海域（[HELCOM](https://indicators.helcom.fi/indicator/soft-bottom-macrofauna)）。OSPAR BH2 缺乏商定的区域阈值，其结果在各区之间不可比（[OSPAR BH2](https://oap.ospar.org/en/versions/2569-en-1-0-0-condition-benthic-habitat/)）。ARMS-MBON 现已并入 EMO BON，增加了标准化的硬底质宏条形码数据（[Daraghmeh et al. 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11969632/)）。基于 COI 的 AMBI 与基于形态学的 AMBI 吻合得相当好（[Aylagas et al. 2016](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2016.00096/full)）。相比之下，由于缺乏数据，地中海离岸和黑海的底栖评估在很大程度上仍是定性的或“未评估”（[WISE Marine](https://water.europa.eu/marine/europe-seas/biodiversity/benthic-habitats)）。

**淡水生境（已核实）。** EuropaBON 中对应的 EBV 是“淡水 EUNIS 生境的生态系统分布”。它与单独的“河流连通性/自由流动河流”EBV 并列（[EuropaBON wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki/Freshwater-Ecosystem-structure)）。输入数据已经存在：10 m 分辨率的 Copernicus HRL Water & Wetness（2018 版已标记为过时）、EU-Hydro、JRC Global Surface Water，以及 **约 500 m 分辨率、包含 33 个湿地类别的 GLWD v2**（[Lehner et al. 2025](https://essd.copernicus.org/articles/17/2277/2025/)）。CLMS 的比较表明，这些产品 **在水体范围上存在实质性分歧**（[CLMS 验证](https://land.copernicus.eu/en/technical-library/comparative-validation-of-surface-water-products/@@download/file)），而这种分歧本身就是一个可用的不确定性图层。AMBER 记录了约 630,000 个河流障碍物，超过三分之一的障碍物未被记录，实际总数超过 100 万（[Belletti et al. 2020](https://www.nature.com/articles/s41586-020-3005-2)）。《自然恢复条例》的目标是 **到 2030 年恢复 25,000 km 自由流动河流**（[EC NRR](https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en)）。

**陆地连通性（已核实）。** BMD 的名称与 EuropaBON 列表逐字一致（[EuropaBON wiki](https://github.com/EuropaBON/EBV-Descriptions/wiki/Terrestrial-Ecosystem-structure)），但 GEO BON 没有单独的连通性 EBV。政策级指标是 **ProtConn**，它基于连通概率（PC）和等效连通面积（ECA），扩散距离为 10 km，由 JRC DOPA 托管，并已被批准为 GBF 目标 3 的组成指标（[CBD 目标 3](https://www.cbd.int/gbf/targets/3)；[JRC107478](https://publications.jrc.ec.europa.eu/repository/handle/JRC107478)）。EEA 的有效网格尺寸是标准的破碎化指标（[EEA Report 2/2011](https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download)）。EuropaBON 的连通性模板中，**数据收集以及“估算与不确定性”栏目几乎为空**（[EuropaBON 模板](https://zenodo.org/records/10680436)），这使其成为成熟度最低的优先事项，也最有空间做出方法学贡献。**未核实：** EuropaBON 针对连通性和淡水生境的官方逐 EBV 定义、指标和粒度。相关 wiki 页面发生了重定向，在确定任何规范之前，应从克隆的 wiki 中阅读这些内容。

## BAT 已经提供了什么，以及还需要构建什么

**代码库事实（2026 年 12 月 18 日核查）。**

*BAT-SDM_MPAEU*
- 每个重点物种都已有已发布的、带集成模型的 MPA Europe SDM：*Zostera marina*（931 个拟合点）、*Z. noltei*（738）、*Posidonia oceanica*（1,129）和 *Cymodocea nodosa*（439）；*Phoca vitulina*（624）、*Halichoerus grypus*（523）和 *Monachus monachus*（125）；*Phocoena phocoena*（594）和 *Tursiops truncatus*（6,144）。每个物种均覆盖全部 11 个情景（`src/BAT-SDM_MPAEU/data/mpaeu_sdm_species.csv`）。
- AOI 集合包括 OSPAR 海域及第 I–V 区，但**没有 OSPAR 海豹评估单元**（`src/BAT-SDM_MPAEU/data/aoi/aois.csv`）。

*BAT-Viewer*
- 它已将 EMODnet `seagrass_eov_poly_2025` 作为 NRR 第 1 组证据进行查询，并将 OSPAR 的“Zostera beds”（大叶藻床）和“Cymodocea meadows”（丝粉藻草甸）映射到该组（`src/BAT-Viewer/policy_modules.py`）。

*BAT-Policy*
- 它有一条依赖数据的置信度规则。**高** 表示有集成模型、至少 100 条拟合记录，且所有 SSP 对变化方向的判断一致。**低** 表示记录少于 30 条，或目前没有适宜生境。**中** 为其余所有情况（`src/BAT-Policy/README.md`）。

*BAT-CAPTAIN*
- 它将预训练的 CAPTAIN 策略应用于由 SDM 得出的规划单元，并提供随机、贪心和互补性基线。
- 它有一个 `--uncertainty` 抽样选项，在每次重复中稀疏化出现点。
- 它**没有连通性项**。`src/BIO-captain-project-main` 中的上游模拟器仅在其模拟环境内部对扩散进行建模（`src/BAT-CAPTAIN/README.md`）。

*BAT-temporal_trends*
- 它从 `individualCount`/`organismQuantity` 读取丰度。
- 它提供 Mann-Kendall/Sen 趋势和物种周转。

*BAT-eDNA_PEMA*
- 其检出结果是带分类器置信度的存在/缺失数据，而非丰度。

*淡水*
- 目前没有维护中的淡水或陆地 BAT。`src/Example-BMD-freshwater_sdm_IAS` 仅为示例。

**建议：对应表。** 全文使用的等级编号（这是 BMD 的建议，而非既定标准）：

- **等级 1：** 结构化调查数据整合进模型，并给出量化区间。
- **等级 2：** 机会性出现记录或遥感数据加模型，并给出自助法（bootstrap）或集成离散度。
- **等级 3：** 仅有替代指标（生境图或适宜性），标记为监测缺口。

| EBV | 定义来源 | 关键数据 | 政策挂钩 | 当前可行的精度等级 | BAT 支持（现有） | 缺口 / 新组件 |
|---|---|---|---|---|---|---|
| 海洋哺乳动物（海豹）物种丰度 | GEO BON“物种丰度”（[GEO BON](https://geobon.org/ebvs/what-are-ebvs/)）；无 EuropaBON 丰度模板 | OSPAR M-3/M-5、HELCOM SEG 数据库、SCOS、CWSS、NPWS、IMR 计数；Carter et al. 2026 的 5 km 海上分布图；用于港湾鼠海豚的 SCANS-IV DSM | OSPAR M-3、HELCOM 海豹指标、MSFD D1C2、《栖息地指令》第 17 条（附件 II/V） | 英国、瓦登海和波罗的海为等级 1；挪威、爱尔兰和法国为等级 2；伊比利亚和地中海（僧海豹）为等级 3 | SDM_MPAEU：两种海豹、港湾鼠海豚和宽吻海豚的分布（是分布而非丰度）。temporal_trends：基于机会性 OBIS/GBIF 记录的计数趋势。Viewer/Policy：站点背景信息 | 计数数据接入、海豹 AU 多边形、带上岸校正的状态空间趋势模型、海上分配、OSPAR“不确定”规则、EBVCube 输出。M-3 阈值未核实；未找到公开计数数据 |
| 海洋海草生境的生态系统分布 | EuropaBON 模板（名称完全一致） | EMODnet 2023 EOV 综合产品、Telesca 2015 和 Traganos 2022 的 Posidonia 分布图、OBIS/GBIF 点位 | NRR 附件 II 第 1 组、OSPAR 大叶藻床、《栖息地指令》1120*、MSFD D6 | 等级 2（综合产品 + SDM 集成）；在清澈的地中海水域可借助 Sentinel-2 局部达到等级 1 | SDM_MPAEU：四种海草的集成模型。Viewer：EMODnet 海草图层。habitat_diversity：EUSeaMap 底质/生物带掩膜及置信度。Policy：第 17 条表格 | 采用 EUSeaMap 的“取各组成部分最小值”置信度规则，将多边形、SDM 和点位融合为一幅范围图；读取 MPA Europe 生境栅格（目前已链接但未读取）；可选的 Sentinel-2 分类器；范围变化序列 |
| 底栖无脊椎动物群落组成 | GEO BON 群落组成类别；EuropaBON 将其界定为海洋分布和淡水 EQR，因此 BMD 需要自己的规范 | EMODnet 6648 网格、HELCOM BQI、OSPAR BH2、ARMS-MBON/EMO BON、OBIS 事件数据 | MSFD D1/D6、WFD | 北海–波罗的海为等级 1；大西洋陆架/地中海为等级 2；深海和黑海为等级 3 | temporal_trends：按类群的丰富度、周转、赢家/输家。eDNA_PEMA：COI/18S 组成和 β 多样性。habitat_diversity：EUNIS 分层。SDM_MPAEU：叠加 SDM | 样本覆盖度与偏差筛查、组成和周转的自助法置信区间、底栖过滤器、JSDM 或时空模型、AMBI/BQI 类输出 |
| 淡水生境分布 | EuropaBON“淡水 EUNIS 生境的生态系统分布” | HRL Water & Wetness、EU-Hydro、JRC GSW、GLWD v2、AMBER 障碍物、WISE WFD | WFD、《栖息地指令》附件 I 3xxx/7xxx、NRR 第 9 条（河流） | 范围为等级 2（以产品间一致性作为不确定性）；EUNIS 类型为等级 3 | 无维护中的 BAT；有淡水 SDM 示例；LIST `eu_directives.csv` 包含陆地和淡水类群 | 新的淡水 BAT：范围融合、EUNIS/附件 I 对照、河网连通性（与连通性模块共享） |
| 陆地生态系统生境类型的连通性 | EuropaBON 模板（名称完全一致）；无 GEO BON 对应项 | CLC+/HRL、EEA 生态系统类型图、保护区图层 | GBF 目标 3（ProtConn）、生物多样性战略廊道、NRR | 结构连通性（有效网格尺寸）可直接计算；功能连通性（PC/ECA）为等级 2，并对扩散距离做敏感性分析 | CAPTAIN：仅有规划单元和预算机制 | 图连通性模块（多种扩散距离下的 PC/ECA/ProtConn）；来自扩散敏感性和生境图专题精度的不确定性；CAPTAIN 中的连通性项 |

## 缺口地图、精度等级与 CAPTAIN 构成一个工作流程

**已核实的基础。** EuropaBON 已针对 48 个 EBV 量化了跨国监测与全欧洲需求之间的差距，并发现各国之间差异很大（[Santana et al. 2025](https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf)）。已有若干业务化系统根据数据对置信度进行分级：

- EUSeaMap 为每个生境单元赋予其输入描述因子中的**最低**置信度（[EMODnet SH 2021](https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/20210924_EMODnetSeabedHabitats_Final_2021.pdf)）。
- 当区间跨越阈值时，OSPAR 将结果判定为“不确定”（[OSPAR M3](https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/)）。
- b3gbi 为指标添加立方体层面的自助法置信区间（[b3gbi 说明文档](https://b-cubed-eu.r-universe.dev/b3gbi/doc/uncertainty.html)）。
- 整合式 SDM 将仅出现、出现–缺失和计数数据结合起来，每种数据通过各自的观测子模型处理（[Isaac et al. 2020](https://nora.nerc.ac.uk/id/eprint/526349/)）。这是随着更好数据的到来、EBV 精度得以提高的方法路径。

CAPTAIN 对监测进行了显式建模。与随机保护相比，完整的周期性监测多保护了约 **35% 的物种**，仅出现型“公民科学”监测多保护约 32%，而高达 20% 的鉴定错误只产生了边际影响（[Silvestro et al. 预印本](https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full)）。有两点需要注意。这些收益来自模拟，且模拟器针对的是固着生物。目前没有已发表的 CAPTAIN 应用对*监测*分配进行优化，其连通性处理也是隐式的，仅通过扩散实现。相比之下，prioritizr 具有显式的对称和非对称连通性惩罚项（[prioritizr](https://search.r-project.org/CRAN/refmans/prioritizr/html/add_connectivity_penalties.html)）。

**建议。** 一个小型跨领域模块（可以是新的 BAT，也可以作为 BAT-Policy 的一部分）将完成四件事：

1. 编码每个 EBV 的要求：粒度、重访间隔、类群和测量类型。
2. 根据 OBIS/GBIF 立方体和结构化数据系列计算每个单元的覆盖度和偏差指标。单元包括 MSFD 次区域、OSPAR AU 和 Natura 2000 站点。
3. 通过推广 BAT-Policy 的置信度规则来分配等级。
4. 输出 `ebv_gap_matrix.csv` 和一幅不确定性 GeoTIFF。

不确定性地图*就是*监测缺口地图：高 SD、高政策价值的单元正是缺乏监测的地方。随后由 CAPTAIN 回答两个问题。用降级输入（以仅出现数据代替丰度，以稀疏数据代替完整数据）运行它，其差异即显示每个等级的**信息价值**，也就是哪些缺口真正会改变保护决策。将连通性图层（ECA 或电路电流密度）作为特征或奖励加成输入 CAPTAIN，然后在相同输入上与带连通性惩罚的 prioritizr 进行基准比较。对于海豹，海上使用图可以为规划单元加权，从而将丰度 EBV 与空间优先排序联系起来。对于河流，“在预算约束下拆除哪些障碍物”契合 NRR 第 9 条，但这需要一个树状河网模拟器，而 CAPTAIN 的网格无法提供。

## 回复 BMD 同事的初步想法

*（建议，稍作编辑即可直接粘贴。）*

1. **海豹优先，作为“海豹丰度变化”。** 以港海豹和灰海豹作为物种组，以 OSPAR AU 作为报告单元。用上岸比例校正计数，对每个 AU 拟合贝叶斯趋势，并利用 2026 年 NWES 5 km 分布图将丰度分配到海上。按 OSPAR 方式（下降 / 稳定 / 增长 / 不确定）报告并附区间。之后再根据 SCANS 加入港湾鼠海豚，僧海豹则在站点层面处理。主要风险在于能否获得统一的逐站点计数；我们应尽早联系 ICES WGMME 和 HELCOM 海豹专家组。
2. **赞同“精度取决于数据可获得性的 EBV”。** 这正是 GEO BON 定义的本意。建议设立三个等级（结构化调查 + 模型；机会性数据 + 模型；仅替代指标），作为 `data_tier` 指标与均值和 SD 一起存于每个 EBVCube 中，并在合并来源时采用 EUSeaMap 保守的“取输入最小值”规则。
3. **缺口识别是第 2 点的自然产物。** 逐单元的不确定性和数据支撑地图，加上 EBV × 要求 × 报告单元矩阵，可直接给出监测缺口。可引用 EuropaBON 2025 年的缺口论文作为框架。
4. **海草和底栖动物是快速见效的领域。** 现有 BAT 已提供全部四种海草的 SDM 集成模型、EMODnet 海草图层以及底栖组成/周转工具。新工作是数据融合和不确定性图层，而不是新的建模。
5. **连通性加 CAPTAIN 是很好的研究示范，但需要新的输入。** 我们目前还没有陆地或淡水生境模块。建议的示范：在多种扩散距离下计算 PC/ECA（ProtConn 方式），输入 CAPTAIN，与 prioritizr 比较，并利用 CAPTAIN 的监测设置估算每个 EBV 等级的价值。这将具有新颖性：目前没有已发表的 CAPTAIN 研究优化监测或使用显式连通性。
6. **淡水生境需要新的 BAT。** 它可以复用河网连通性代码，并以 NRR 第 9 条（25,000 km 自由流动河流）作为政策挂钩。
7. **成果打包。** 将输出发布为 EBVCube netCDF，并以带中间输出的 BON in a Box 式流程发布，以符合 GEO BON 的评审要求。

**承诺之前需核查的事项：** M-3 的确切阈值（CEMP 指南）；EuropaBON 针对连通性、淡水和底栖组成的逐 EBV 规范；BMD 自己的 MS 文件是否规定了粒度或时间步长；以及 Carter et al. 网格和各国海豹计数数据的许可。

## 结论

这五个优先事项并不是同一类任务。海豹需要在成熟的计数数据之上构建新的*丰度模型*。海草和底栖动物需要在已有数据和 BAT 能力之上进行*融合与不确定性*处理。连通性和淡水则需要先有*新的输入和新的模块*，才能计算任何 EBV。将数据等级作为显式的逐单元指标，可以把这五项变成一个交付成果系列，并使缺口识别成为副产品，而不是一项单独的研究。

最具特色的想法是不用 CAPTAIN 来选择保护区，而是用它为信息定价：探讨在哪个单元进行哪种等级升级最能改变决策。这以一种本文所审阅的任何来源都尚未做到的方式，将 EBV 生产、监测设计和政策目标（OSPAR M-3、NRR、GBF 目标 3）联系起来。它应作为研究提案提出，而不是作为已验证的方法。

## 缩略语

本报告和交互式地图中使用的缩略语，按字母顺序排列。

| 缩略语 | 含义 |
|---|---|
| ACCOBAMS | 黑海、地中海及毗邻大西洋海域鲸类保护协定 |
| ACDD | 数据发现属性约定（Attribute Convention for Data Discovery） |
| AMBER | 欧洲河流障碍物适应性管理（障碍物图集） |
| AMBI | AZTI 海洋生物指数 |
| AOI | 关注区域 |
| API | 应用程序编程接口 |
| ARMS-MBON | 自主礁体监测结构 – 海洋生物多样性观测网络 |
| AU | 评估单元（OSPAR 海豹评估区域） |
| BAT | 生物多样性分析工具（BMD） |
| BH2 | OSPAR 底栖生境指标：底栖生境群落状况 |
| BMD | Biodiversity Meets Data（“生物多样性遇见数据”，地平线欧洲项目） |
| BQI | 底栖质量指数 |
| CAPTAIN | 基于人工智能的保护区优先排序工具 |
| CBD | 《生物多样性公约》 |
| CEMP | 协调环境监测计划（OSPAR） |
| CF | 气候与预报元数据约定（netCDF） |
| CI | 置信区间或可信区间 |
| CLC | CORINE 土地覆盖 |
| CLMS | 哥白尼陆地监测服务 |
| COI | 细胞色素 c 氧化酶亚基 I（DNA 条形码基因） |
| CORINE | 环境信息协调计划 |
| CWSS | 瓦登海共同秘书处 |
| D1C2 | MSFD 描述符 1 标准 2：种群丰度 |
| DOPA | 保护区数字观测站（JRC） |
| DSM | 密度面模型 |
| EBV | 基本生物多样性变量 |
| ECA | 等效连通面积 |
| EEA | 欧洲环境署 |
| EEZ | 专属经济区 |
| EMODnet | 欧洲海洋观测与数据网络 |
| EOV | 基本海洋变量 |
| EQR | 生态质量比（WFD） |
| EU | 欧洲联盟 |
| EUNIS | 欧洲自然信息系统（生境分类） |
| EuropaBON | 欧洲生物多样性观测网络 |
| GBF | 《昆明-蒙特利尔全球生物多样性框架》 |
| GBIF | 全球生物多样性信息网络 |
| GEBCO | 大洋通用水深图 |
| GEO BON | 地球观测组织生物多样性观测网络 |
| GES | 良好环境状态（MSFD） |
| GLWD | 全球湖泊与湿地数据库 |
| GSW | 全球地表水数据集（JRC） |
| HD | 《栖息地指令》（92/43/EEC） |
| HELCOM | 波罗的海海洋环境保护委员会（赫尔辛基委员会） |
| HRL | 高分辨率图层（哥白尼） |
| ICES | 国际海洋考察理事会 |
| IMR | 挪威海洋研究所 |
| IUCN | 世界自然保护联盟 |
| JRC | 联合研究中心（欧盟委员会） |
| JSDM | 联合物种分布模型 |
| MMU | 最小制图单元 |
| MPA | 海洋保护区 |
| MSFD | 《海洋战略框架指令》（2008/56/EC） |
| NM | 海里 |
| NPWS | 国家公园与野生动物管理局（爱尔兰） |
| NRR | 《自然恢复条例》（EU 2024/1991） |
| NWES | 欧洲西北大陆架 |
| OBIS | 海洋生物多样性信息系统 |
| OGC | 开放地理空间信息联盟 |
| OSPAR | 《保护东北大西洋海洋环境公约》（奥斯陆-巴黎公约） |
| PC | 连通概率 |
| ProtConn | 保护且连通的陆地指标 |
| QSR | 质量状况报告（OSPAR） |
| SCANS | 欧洲大西洋水域及北海小型鲸类调查 |
| SCOS | 海豹特别委员会（英国） |
| SD | 标准差 |
| SDM | 物种分布模型 |
| SEG | 海豹专家组（HELCOM） |
| SMU | 海豹管理单元（英国） |
| SSP | 共享社会经济路径（气候情景） |
| TSEG | 三边海豹专家组（瓦登海） |
| UK | 英国 |
| VLIZ | 弗兰德海洋研究所 |
| WFD | 《水框架指令》（2000/60/EC） |
| WGMME | ICES 海洋哺乳动物生态学工作组 |
| WISE | 欧洲水信息系统 |
| WMS | 网络地图服务（OGC 标准） |

## 参考文献、数据集和资源

所有链接均于 2026 年 12 月 18 日研究期间收集；按主题划分的完整来源列表见 [research_notes/](research_notes/)。标有 † 的条目在研究期间无法打开（HTTP 403 或付费墙），仅通过摘录使用。

### EBV 框架与标准

- GEO BON — 什么是 EBV（类别与定义）：<https://geobon.org/ebvs/what-are-ebvs/>
- Jetz, W. et al. (2019) Essential biodiversity variables for mapping and monitoring species populations. *Nature Ecology & Evolution* 3:539–551. <https://doi.org/10.1038/s41559-019-0826-1> †
- EuropaBON EBV 工作流程模板（297 页，2023）：<https://zenodo.org/records/10680436>
- EuropaBON EBV 描述 wiki（EBV 总列表；陆地和淡水生态系统结构）：<https://github.com/EuropaBON/EBV-Descriptions/wiki/Master-EBV-List>, <https://github.com/EuropaBON/EBV-Descriptions/wiki/Terrestrial-Ecosystem-structure>, <https://github.com/EuropaBON/EBV-Descriptions/wiki/Freshwater-Ecosystem-structure>
- Kissling, W.D. et al. (2026) 欧洲生物多样性监测系统路线图，*Nature Reviews Biodiversity*：<https://doi.org/10.1038/s44358-026-00140-6>；新闻：<https://www.uva.nl/en/news/2026/a-roadmap-for-europes-biodiversity-monitoring-system>
- Santana, J. et al. (2025) Large biodiversity monitoring gaps remain across Europe. *Conservation Letters* e13134：<https://pure.uva.nl/ws/files/283662043/Conservation_Letters_-_2025_-_Santana_-_Large_Biodiversity_Monitoring_Gaps_Remain_Across_Europe.pdf>
- ebvcube R 包（EBVCube netCDF）：<https://ftp.fau.de/cran/web/packages/ebvcube/index.html>；EBV Data Portal：<https://portal.geobon.org>
- BON in a Box 流程引擎、标准与同行评审：<https://geo-bon.github.io/bon-in-a-box-pipeline-engine>, <https://geo-bon.github.io/bon-in-a-box-pipeline-engine/pipeline_standards.html>
- GBIF 出现记录立方体 / B-Cubed：<https://www.gbif.org/occurrence-cubes>；b3gbi 不确定性说明文档：<https://b-cubed-eu.r-universe.dev/b3gbi/doc/uncertainty.html>；indicator-uncertainty：<https://github.com/b-cubed-eu/indicator-uncertainty>
- Isaac, N.J.B. et al. (2020) Data integration for large-scale models of species distributions. *TREE*：<https://nora.nerc.ac.uk/id/eprint/526349/>

### 海洋哺乳动物与海豹

- OSPAR M-3 海豹丰度与分布，QSR 2023 †：<https://oap.ospar.org/en/versions/2224-en-1-0-0-seal-abundance-and-distribution/>
- OSPAR M-5 灰海豹幼崽产量 †：<https://oap.ospar.org/en/versions/2336-en-1-0-0-grey-seal-pup-production/>
- OSPAR QSR 2023 海洋哺乳动物专题评估（状态）†：<https://oap.ospar.org/en/ospar-assessments/quality-status-reports/qsr-2023/thematic-assessments/marine-mammals/state/>
- OSPAR CEMP 指南（M-3 阈值，待核查）：<https://www.ospar.org/documents?v=38980>
- OSPAR ODIMS 灰海豹幼崽数据提交：<https://odims.ospar.org/en/submissions/ospar_grey_seal_pup_msfd_2021_06_001/>
- HELCOM 指标 — 灰海豹、港海豹、环斑海豹丰度：<https://indicators.helcom.fi/indicator/grey-seal-abundance>, <https://indicators.helcom.fi/indicator/harbour-seal-abundance/>, <https://indicators.helcom.fi/indicator/ringed-seal-abundance/>
- SCOS (2025) Scientific advice on matters related to the management of seal populations：<https://www.smru.st-andrews.ac.uk/files/2026/02/SCOS-2025.pdf>
- NatureScot Research Report 1421 — 2021–2025 年苏格兰海豹航空调查：<https://www.nature.scot/doc/naturescot-research-report-1421-aerial-surveys-seals-scotland-during-harbour-seal-moult-2021-2025>
- Cefas MOAT — 海豹丰度与分布（英国 MSFD 2024）：<https://moat.cefas.co.uk/biodiversity-food-webs-and-marine-protected-areas/seals/abundance-and-distribution/>
- 三边瓦登海海豹报告（CWSS/TSEG）：<https://www.waddensea-worldheritage.org/sites/default/files/Harbour_Seal_Report_2024.pdf>, <https://waddensea-worldheritage.org/2024-2025-grey-seal-report>
- NPWS Irish Wildlife Manual 158（港海豹调查）：<https://www.npws.ie/sites/default/files/publications/pdf/IWM158.pdf>；海豹分布，10 km 第 17 条网格：<https://data.gov.ie/dataset/seal-distribution>
- IMR 挪威 — 港海豹和灰海豹：<https://www.hi.no/en/hi/temasider/species/harbour-seals>, <https://hi.no/en/hi/temasider/species/grey-seal>
- Carter, M.I.D. et al. (2026) 西北欧陆架灰海豹和港海豹的海上分布，*J. Appl. Ecol.*：<https://doi.org/10.1111/1365-2664.70236>
- ICES WGMME 报告：<https://ices-library.figshare.com/articles/report/Working_Group_on_Marine_Mammal_Ecology_WGMME_/24131736>
- SCANS-IV 丰度与密度模型（Gilles et al. 2023, 2025）：<https://tethys.pnnl.gov/sites/default/files/publications/Gilles_etal_2023.pdf>, <https://tethys.pnnl.gov/publications/spatial-models-cetacean-density-european-atlantic-waters-based-scans-iv-summer-2022>
- ACCOBAMS Survey Initiative（地中海，2018）：<https://accobams.org/main-activites/accobams-survey-initiative-2/asi-preliminary-results/>
- 地中海僧海豹状况（IUCN 2023）：<https://iucn.org/node/45893?language=fr>
- WISE Marine MSFD 第 8 条（2024）报告，例如爱沙尼亚 D1.2：<https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/ee/bal/d1.2/art8-2024/@@view-report-data-2024>
- 《栖息地指令》第 17 条报告：<https://cdr.eionet.europa.eu/help/habitats_art17>

### 海草

- EMODnet Seabed Habitats — 海草 EOV 综合产品（元数据）：<https://emodnet.ec.europa.eu/geonetwork/srv/api/records/39746d9c-4220-425c-bc26-7cb3056c36a5>；数据盒：<https://emodnet.ec.europa.eu/en/seabed-habitats-databox>
- EMODnet EOV 报告：<https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/d304_eov-report.pdf>
- Traganos, D. et al. (2022) 基于 Sentinel-2 的地中海 Posidonia 制图，*Front. Mar. Sci.*：<https://www.frontiersin.org/articles/10.3389/fmars.2022.871799>
- de los Santos, C.B. et al. (2019) Recent trend reversal for declining European seagrass meadows. *Nat. Commun.*：<https://pmc.ncbi.nlm.nih.gov/articles/PMC6659699>
- OSPAR 受威胁/衰退生境 — 大叶藻床：<https://ospar.org/work-areas/bdc/species-habitats/list-of-threatened-declining-species-habitats/habitats/zostera-beds>
- Seas At Risk (2025) Implementing the EU Nature Restoration Regulation at sea：<https://seas-at-risk.org/wp-content/uploads/2025/12/Implementing-the-EU-Nature-Restoration-Regulation-at-Sea.pdf>
- 欧盟《自然恢复条例》：<https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en>

### 底栖无脊椎动物

- EMODnet Biology 产品 6648 — 北海–波罗的海大型底栖动物（元数据，ERDDAP）：<https://emodnet.ec.europa.eu/geonetwork/srv/api/records/6d617269-6e65-696e-666f-000000006648>, <https://erddap.emodnet.eu/erddap/griddap/biology_6648_Benthos_NorthSea-BalticSea_7eb9_d3ea_6c8d.html>
- EMODnet Biology 门户：<https://emodnet.ec.europa.eu/biology>
- HELCOM 软底质大型底栖动物（BQI）：<https://indicators.helcom.fi/indicator/soft-bottom-macrofauna>
- OSPAR BH2 底栖生境群落状况 †：<https://oap.ospar.org/en/versions/2569-en-1-0-0-condition-benthic-habitat/>
- WISE Marine — 底栖生境：<https://water.europa.eu/marine/europe-seas/biodiversity/benthic-habitats>
- Daraghmeh, N. et al. (2025) ARMS-MBON 数据发布：<https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11969632/>
- Aylagas, E. et al. (2016) 基于 COI 宏条形码的 AMBI，*Front. Mar. Sci.*：<https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2016.00096/full>
- EMODnet Seabed Habitats 2021 最终报告（EUSeaMap 置信度）：<https://emodnet.ec.europa.eu/sites/emodnet.ec.europa.eu/files/public/20210924_EMODnetSeabedHabitats_Final_2021.pdf>

### 淡水生境

- Lehner, B. et al. (2025) Global Lakes and Wetlands Database v2. *ESSD* 17:2277：<https://essd.copernicus.org/articles/17/2277/2025/>
- Copernicus HRL Water & Wetness：<https://land.copernicus.eu/api/en/products/high-resolution-layer-water-and-wetness>
- CLMS 地表水产品比较验证：<https://land.copernicus.eu/en/technical-library/comparative-validation-of-surface-water-products/@@download/file>
- JRC Global Surface Water Explorer：<https://global-surface-water.appspot.com/>
- Belletti, B. et al. (2020) More than one million barriers fragment Europe's rivers. *Nature* 588:436–441：<https://www.nature.com/articles/s41586-020-3005-2>
- Grill, G. et al. (2019) Mapping the world's free-flowing rivers. *Nature* 569:215–221：<https://doi.org/10.1038/s41586-019-1111-9>
- EEA — 追踪障碍物及其对欧洲河流生态系统的影响：<https://www.eea.europa.eu/en/analysis/publications/tracking-barriers-and-their-impacts-on-european-river-ecosystems/>

### 陆地连通性

- CBD GBF 目标 3（ProtConn 组成指标）：<https://www.cbd.int/gbf/targets/3>
- Saura, S. et al. (2017) Protected area connectivity (ProtConn), JRC107478：<https://publications.jrc.ec.europa.eu/repository/handle/JRC107478>
- BISE — 欧洲保护区连通性：<https://biodiversity.europa.eu/europes-biodiversity/protected-areas/connectivity>
- JRC DOPA（保护区数字观测站）：<https://dopa.jrc.ec.europa.eu/>
- EEA Report 2/2011 Landscape fragmentation in Europe（有效网格尺寸）：<https://www.eea.europa.eu/publications/landscape-fragmentation-in-europe/download>
- USGS — 生态系统范围与破碎化 EBV：<https://www.usgs.gov/publications/ecosystem-extent-and-fragmentation>

### CAPTAIN 与空间优先排序

- CAPTAIN 项目网站和代码：<https://www.captain-project.net/>, <https://github.com/captain-project>, <https://pypi.org/project/captain-project>
- Silvestro, D. et al. (2022) Improving biodiversity protection through artificial intelligence. *Nature Sustainability*：<https://www.captain-project.net/papers/Silvestro_et_al_2022_NatSust.pdf>；包含监测实验的预印本：<https://www.biorxiv.org/content/10.1101/2021.04.13.439752v2.full>
- CAPTAIN 恢复扩展（2025），*Global Change Biology*：<https://onlinelibrary.wiley.com/doi/10.1111/gcb.71165>
- CAPTAIN 观点文章（2026），*Environmental Research Letters*：<https://iopscience.iop.org/article/10.1088/1748-9326/aea2ab>
- prioritizr 连通性惩罚项及教程：<https://search.r-project.org/CRAN/refmans/prioritizr/html/add_connectivity_penalties.html>, <https://search.r-project.org/CRAN/packages/prioritizr/vignettes/connectivity_tutorial.html>
- Zonation 5：<https://syke.fi/en-US/Research__Development/Nature/Specialist_work/Zonation_in_Finland/Zonation_software>

### 交互式地图中使用的网络服务

- EMODnet Seabed Habitats WMS（海草、EUSeaMap）：<https://ows.emodnet-seabedhabitats.eu/geoserver/emodnet_view/wms>
- EEA Natura 2000 站点 WMS：<https://bio.discomap.eea.europa.eu/arcgis/services/ProtectedSites/Natura2000Sites/MapServer/WMSServer>
- OBIS API（网格化出现记录）：<https://api.obis.org/>
- JRC Global Surface Water 瓦片：<https://global-surface-water.appspot.com/>
- EEA CORINE Land Cover 2018 WMS：<https://image.discomap.eea.europa.eu/arcgis/services/Corine/CLC2018_WM/MapServer/WMSServer>

### 引用的代码库组件

- [BAT-SDM_MPAEU](../../../../src/BAT-SDM_MPAEU/README.md), [BAT-Viewer](../../../../src/BAT-Viewer/README.md), [BAT-Policy](../../../../src/BAT-Policy/README.md), [BAT-CAPTAIN](../../../../src/BAT-CAPTAIN/README.md), [BAT-temporal_trends](../../../../src/BAT-temporal_trends/README.md), [BAT-eDNA_PEMA](../../../../src/BAT-eDNA_PEMA/README.md), [BAT-marine_habitat_diversity](../../../../src/BAT-marine_habitat_diversity/README.md), [BAT-LIST-Species_Habitats](../../../../src/BAT-LIST-Species_Habitats/README.md)
