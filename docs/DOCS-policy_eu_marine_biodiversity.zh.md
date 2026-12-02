# BAT输出与欧盟海洋政策的对应关系

海洋生物多样性分析工具（BAT）最直接支持的是那些要求说明**受保护要素位于何处、某一站点拥有其栖息地的多大份额，以及该栖息地在气候变化下可能如何变化**的义务。最强的关联有四项。《自然恢复条例》（NRR）要求国家计划在“考虑到……因气候变化而预计发生的变化……”的情况下确定有利参照区域和重建区域（第14(2)条）。《栖息地指令》第17条要求评估“未来前景”（future prospects）。对于《栖息地指令》物种，《海洋战略框架指令》（MSFD）标准D1C4/D1C5是主要标准。欧盟和区域层面30 %的保护目标需要开展网络空缺分析。截至2026年12月2日，各核心指令均未被修订。《海洋法》尚未提出（现定为“2027年初”）。国家恢复计划草案应于2026年9月1日提交。MSFD第三周期正在进行，第11条监测更新应于2026年10月15日提交。欧盟受保护海域面积为**13.8 %**，目标为30 %。BAT目前尚无法提供栖息地状况、海床丧失与压力、非本地物种、兼捕、第17条种群及参照值，或海鸟海上证据。其输出属于辅助信息，而非官方评估。

## 1. 目的与范围

本文件将BMD海洋BAT的输出与涉及海洋生物多样性的欧盟法律文件、战略、行动计划和报告义务相对应。文件还涵盖相关区域海洋公约（奥斯陆-巴黎公约（OSPAR）、赫尔辛基委员会（HELCOM）、《巴塞罗那公约》、《布加勒斯特公约》）、《伯尔尼公约》以及《生物多样性公约》（CBD）昆明-蒙特利尔全球生物多样性框架（GBF）。对于每一文书，本文说明其文本规定了什么、截止时间为何，以及哪些BAT输出可提供帮助。输出名称采用`src/BAT-Policy`写出时的名称（README及PLAN-BATs_for_policy.md第2、3、6和8节）。试点站点为NL2008001 Doggersbank和ESZZ16001（狮子湾峡谷系统），对照站点为DE1003301 Doggerbank和NL2008002 Klaverbank。

**状态：截至2026年12月。所有来源的访问日期：2026-12-02。** BAT和`policy_aggregator.py`产生的一切内容均为**辅助信息，而非官方评估**。本文件说明各文书的规定以及输出可如何提供帮助。本文不构成法律意见，也不说明任何主管机构必须做什么。

**来源核查方式。** EUR-Lex网页前端（eur-lex.europa.eu）阻止了自动抓取：它返回机器人验证（HTTP 202）或空响应。因此，法律文本通过以下三种方式之一读取：

- 通过欧盟出版办公室Cellar解析器（`http://publications.europa.eu/resource/celex/<CELEX>`）获取的官方公报文本：NRR、CFP、技术措施、INSPIRE、HVD、EMFAF、航天计划、《气候法》、生物多样性战略、适应战略；
- legislation.gov.uk的“最初通过时”版本：MSFD条款、第2017/848号决定附件、MSP指令第15条；
- 在浏览器中打开的EUR-Lex页面：《栖息地指令》和《鸟类指令》合并文本。

Cellar和legislation.gov.uk版本为官方公报原始版本，而非合并版本。legislation.gov.uk上第2017/848号决定的附件在部分地方显示经英国调整的措辞，但其标准和表格相同。若干Eionet、EEA/BISE和欧洲委员会页面在访问日期无法访问（TLS错误、HTTP 503或403）。仅依据搜索摘要或背景知识的条目在调查结果表中标为"(unverified)"，并列于第6节。调查结果表引用实际核查过的URL。若该URL并非EUR-Lex，则在第7节给出标准EUR-Lex链接。

**URL核查（2026-12-02）。** 本文件中的每个URL均请求过一次。61个直接返回HTTP 200。15个EUR-Lex链接（以及第2025/2191号授权条例的ELI链接）对自动请求返回机器人验证，因此逐一在浏览器中打开；全部均可加载并显示所引用的法律文件。2026年9月30日的理事会新闻稿、欧洲委员会翡翠网络晴雨表页面以及欧洲议会“立法列车”气候韧性页面拒绝自动请求（HTTP 403），但可在浏览器中加载。有五个URL在访问日期无法打开，仍未核实：三个Eionet CDR页面（`cdr.eionet.europa.eu`，TLS/连接失败）、BISE自然状况页面（HTTP 503，“欧洲环境署在线服务暂时中断”）以及WISE-Marine第8条视图（`water.europa.eu`，连接失败）。待EEA服务恢复后应重新核查。

## 2. 面向政策制定者的执行摘要

最重要的有十个切入点。每一项均列出服务于它的BAT输出。

**1. NRR第14(2)条，恢复计划中的气候预估。** 第(EU) 2024/1991号条例要求成员国在考虑预计气候变化的同时，确定有利参照区域和“最适合重建的区域”。对于物种，它要求有足够数量和质量的栖息地（[NRR官方公报文本](http://publications.europa.eu/resource/celex/32024R1991)）。5种SSP × 2050/2100的SDM变化（`species_indicators.csv`）和避难所栅格（`refugia_*_cog.tif`）是所有BAT输出中与所有法律文本最为契合的一组。计划草案应于**2026年9月1日**提交。欧盟委员会有6个月时间提出意见，最终计划在提交后约一年出台（[欧盟委员会，2026年9月1日](https://environment.ec.europa.eu/news/eu-countries-submit-draft-plans-restoring-nature-2026-09-01_en)）。修订版应于**2032年6月30日**前提交。

**2. 《栖息地指令》第17条，“未来前景”。** 第1(i)条以前瞻性措辞界定有利状况：分布范围“既未缩小……在可预见的将来也不太可能缩小”。`art17_support.csv`给出带有置信度标签的未来前景判读。2019–2024年报告应于2025年提交。自然状况报告原预计于“2026年底”发布，但截至2026年12月2日未能确认已发布（[理事会6341/26](https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf)）。SSP时间跨度（2050年、2100年）远长于约12年的未来前景时间跨度 (unverified)。它们最适合作为气候威胁背景信息呈现。

**3. MSFD第三周期。** 第8/9/10条更新应于2024年10月15日提交。第11条监测更新应于**2026年10月15日**提交 (unverified)。措施方案随后跟进，日期未经确认。根据第2017/848号决定，D1C4（分布）和D1C5（物种栖息地）是《栖息地指令》附件II/IV/V物种的主要标准（[2017/848附件](https://www.legislation.gov.uk/eudn/2017/848/annex)）。`msfd_broad_habitat_types.csv`给出22种底栖广义栖息地类型的范围。

**4. 30/10保护目标。** 生物多样性战略的目标是到2030年对欧盟30 %的海域实施法律保护，并对10 %实施严格保护。EEA估计目前海洋保护比例为**13.8 %**（2024年数据），并判断该目标“不太可能”实现（[EEA](https://www.eea.europa.eu/en/analysis/indicators/marine-protected-areas-in-europes-seas)）。`network_comparison.csv`、`richness_*_cog.tif`和避难所栅格支持空缺分析和严格保护区的选择。GBF目标3以及OSPAR、HELCOM和巴塞罗那的30 %目标同理。

**5. CFP第11条与多格浅滩。** 第(EU) 2025/2191号授权条例（官方公报2025年10月29日）在多格浅滩部分区域禁止移动式触底渔具，以保护沙洲栖息地1110。它覆盖试点站点**NL2008001**和对照站点DE1003301（[理事会ST 12186/25](https://data.consilium.europa.eu/doc/document/ST-12186-2025-INIT/en/pdf)）。第11(3)条要求发起成员国提供“支持性科学证据”。栖息地地图、`protected_habitat_types.csv`和站点简报（`brief.html`）属于此类证据。`trends_protected_taxa.csv`和eDNA可帮助跟踪措施的后续效果。

**6. 海洋行动计划。** 成员国被要求在保护海床的自然2000（Natura 2000）海洋保护区（MPA）内禁止移动式底层捕捞，到2030年在所有MPA中逐步淘汰此类捕捞，并在2023/2024年前针对特定物种采取兼捕措施（[COM(2023) 102](https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf)）。未找到欧盟委员会的进展报告。

**7. 《海洋公约》与《海洋法》。** 《海洋公约》（COM(2025) 281，2025年6月5日）宣布将制定一部修订MSP指令的《海洋法》。该法**尚未提出**：欧盟委员会目前表示将于2027年初提出（[欧洲议会立法列车](https://www.europarl.europa.eu/legislative-train/theme-sustaining-our-quality-of-life-food-security-water-and-nature/file-ocean-act)）。OceanEye于2026年6月3日发布，海洋数字孪生计划于2030年前投入运行。Argo工作流、RO-Crate和COG输出在技术上与这一方向一致。

**8. MSP修订。** 22个沿海成员国中已有20个通过了规划。欧盟委员会认为，大多数规划中的基于生态系统的方法“主要停留在叙述层面”（[COM(2026) 174](https://www.cdep.ro/afaceri_europene/CE/2026/COM_2026_174_1_EN_ACT_part1_v4.pdf)）。受保护物种丰富度和避难所图层可使其空间化。

**9. 区域公约。**
- 截至2025年底，OSPAR网络覆盖其海域的12.0 %。其2029年中期评估首次纳入气候变化。
- HELCOM红色名录II（2025年）取代了2013年的名录。受保护名录应据此更新。
- 巴塞罗那第24次缔约方大会（2025年12月）修改了SPA/BD议定书附件II/III。其栖息地参考清单基于EUNIS，因此与`protected_habitat_types.csv`直接对应。

**10. 数据规则具有双重作用。** 《高价值数据集条例》（2023/138）要求以CC BY 4.0或更开放的条款发布环境数据集，包括《栖息地指令》第17条和MSFD数据（[HVD官方公报文本](http://publications.europa.eu/resource/celex/32023R0138)）。源自MPA Europe SDM的图层带有CC BY-NC许可。若不变更许可，它们无法成为官方高价值数据集。RO-Crate中记录的许可沿袭使这一点清晰可见。

## 3. 文书、义务以及BAT输出如何提供帮助

### 3.1 《栖息地指令》92/43/EEC

**法律依据与条款。** 最新合并文本日期为2013年7月1日。此后未发现修订（[HD合并文本](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701)）。与海洋相关的条款为：
- 第1(e)条和第1(i)条：有利保护状况（FCS）。物种的分布范围必须“既未缩小……在可预见的将来也不太可能缩小”，并且必须存在、且“很可能继续存在”足够大的栖息地。
- 第4条：依据附件III标准提出站点，并“根据监测结果”进行调整。特别保护区（SAC）应在共同体重要站点（SCI）通过后六年内指定。
- 第6条：保护措施（6(1)）、避免退化（6(2)）、适当评估（6(3)）和例外（6(4)）。
- 第11条：在整个领土范围内开展监测。
- 第12(4)条：建立监测附件IV(a)物种意外捕获和死亡的系统。
- 第17条：每六年提交一次报告，另由欧盟委员会“在收到后两年内”提交综合报告。

附件I海洋类型为1110–1180和8330；1120\*波喜荡草床和1150\*沿海潟湖为优先类型。附件IV(a)列出所有鲸目动物和所有海龟。附件II列出港湾鼠海豚、宽吻海豚、三种海豹、僧海豹\*、蠵龟\*和绿海龟\*、鲟鱼\*、*Alosa*属鱼类和海七鳃鳗。

**义务与状态。** 2019–2024年第17条报告（“2025年报告”）应于2025年提交。欧盟委员会如此表述，一份CDR摘要给出的日期为2025年7月31日 (unverified)。欧盟委员会于2026年2月告知理事会，EEA的下一份自然状况报告“预计于2026年底发布”（[理事会6341/26](https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf)）。BISE称为2027年 (unverified)。截至2026年12月2日未能确认已发布。根据第17(2)条，综合报告最迟约于2027年7月到期。

物种依据分布范围、种群、物种栖息地和未来前景进行评估。栖息地依据分布范围、面积、结构与功能以及未来前景进行评估。未来前景来自一个矩阵，该矩阵结合未来趋势（权衡威胁与措施）和当前状况。分布范围可“使用建模工具……根据模拟分布”计算（[JNCC 2026](https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf)）。

该指令尚未修订。针对两项自然指令的压力测试贯穿2026年，最终报告应于2026年底提交；尚未确认已发布。其范围包括第6条、监测与报告以及附件更新（[绿色论坛](https://green-forum.ec.europa.eu/nature-and-biodiversity/stress-test-birds-and-habitats-directives_en)）。关于加快环境评估的第八号综合条例（Omnibus VIII）在不修订该指令的情况下简化了第6(3)条评估。理事会于2026年9月30日就其谈判授权达成一致（[理事会](https://www.consilium.europa.eu/en/press/press-releases/2026/09/30/simplification-council-agrees-negotiating-stance-to-fast-track-environmental-assessments/)）。

**BAT输出如何提供帮助。**
- `eu_protected_marine_species.csv`和`eu_protected_marine_habitats.csv`为任一区域提供附件II/IV/V和附件I核查清单。
- `species_indicators.csv`和`art17_support.csv`按分类单元提供：
  - 当前模拟的物种栖息地；
  - 区域适宜栖息地中位于站点内的份额，可作为第4条/附件III站点重要性以及第17(2)条“自然2000的贡献”的证据；
  - 按SSP和时期划分的预估变化；
  - 未来前景判读（差、不足、不确定、良好或轻微下降），并附高/中/低置信度标签。
- `protected_habitat_types.csv`将1110、1120\*、1170和1180列为基于EUSeaMap的候选类型。1120\*为优先类型，因而适用更严格的第6(4)条第二款。
- `richness_*_cog.tif`和`refugia_*_cog.tif`为第6(3)条筛查提供空间背景。
- `edna_protected_detections.csv`、达尔文核心（Darwin Core）出现记录和`trends_protected_taxa.csv`为第11条监测补充存在证据。

**局限。** SSP时期（2030–2050年和2080–2100年）远超2013–2018年指南中约12年的未来前景时间跨度；2019–2024年的时间跨度未经核实。模型判读最适合作为气候“威胁”的证据，用于支持未来趋势判断，而非作为结论本身。BAT不提供种群规模、有利参照值、结构与功能状况，也不提供兼捕监测。栖息地类型1130、1140、1150、1160和8330无法从EUNIS推断。

### 3.2 《鸟类指令》2009/147/EC

**法律依据与条款。** 第4(1)–(2)条要求成员国将最适合的区域划为特别保护区（SPA），范围为“地理海域和陆地区域”。这涵盖附件I物种和定期出现的迁徙物种，包括换羽、越冬和停歇区域。第4(3)条要求SPA构成“一个连贯的整体”。经第(EU) 2019/1010号条例修订的第12(1)条规定，每六年提交一次报告，报告“与”《栖息地指令》第17条报告“在同一年”提交，格式保持一致（[BD合并文本](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009L0147-20190626)；[2019/1010](http://publications.europa.eu/resource/celex/32019R1010)）。

**状态。** 2019–2024年第12条报告应于2025年提交（[理事会6341/26](https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf)）。该指令未经修订，同一压力测试亦涵盖该指令。

**BAT输出如何提供帮助及其局限。** 受保护物种名录包含《鸟类指令》附件I海鸟。在海鸟分类单元已建模或有记录的情况下，SDM输出和`trends_protected_taxa.csv`可补充背景信息。BAT不包含海鸟海上调查或追踪数据，因此无法有意义地支持SPA识别或第12条种群趋势。见第5节。

### 3.3 《伯尔尼公约》与翡翠网络

**框架。** 第8号决议（2012年）规定每六年报告一次保护状况。对于2019–2024年，《伯尔尼公约》采用了欧盟第17条方法。JNCC确认了这一点，并指出鸟类未纳入2019–2024年第8号决议报告轮次（[JNCC 2026](https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf)）。另有三点仅依据摘要 (unverified)：
- 2019–2024年格式为T-PVS/PA(2024)14；
- 2023年的一个工作组提议自愿报告海洋要素；
- 翡翠网络晴雨表采用欧盟缔约方的第12/17条数据。

**BAT输出如何提供帮助。** 欧盟成员国实际上通过自然2000和第17条履行这些义务。对于英国和挪威等非欧盟缔约方，`art17_support.csv`采用相同的参数逻辑。受保护名录不包括《伯尔尼公约》附录，这是一个已知空缺。

### 3.4 《海洋战略框架指令》（MSFD）2008/56/EC、Decision (EU) 2017/848 与 MSFD 审查

**法律依据与条款。**
- 第17条规定每六年更新一次评估（第8条）、良好环境状况（GES）的确定（第9条）、目标（第10条）、监测（第11条）和措施计划（第13条）（[第17条](https://www.legislation.gov.uk/eudr/2008/56/article/17)）。
- 第13(4)条要求措施计划包括空间保护措施，以构建由海洋保护区（MPA）组成的“连贯且具代表性的网络”，包括特别保护区（SAC）、鸟类特别保护区（SPA）和区域公约下的海洋保护区（[第13条](https://www.legislation.gov.uk/eudr/2008/56/article/13)）。
- Decision 2017/848 规定了以下标准：
  - 对于《栖息地指令》附件II/IV/V物种，D1C4（分布范围）和 D1C5（物种栖息地）为主要标准；
  - D1C1（兼捕）和 D1C2（丰度）为主要标准；
  - D2C1（每6年期内新出现的非本地物种）为主要标准；
  - D6C1–D6C5 涵盖海床丧失和扰动，其中 D6C4/D6C5 按底栖大类栖息地类型评估；
  - 表2列出22种底栖大类栖息地类型，对应 EUNIS 代码 MA–MG（[2017/848 附件](https://www.legislation.gov.uk/eudn/2017/848/annex)）。
- 2023年6月，欧盟海洋主管认可了海床阈值：不可逆丧失的海床不超过 2 %，受不利影响的海床不超过 25 %（[欧盟委员会](https://environment.ec.europa.eu/news/eu-green-week-first-ever-eu-wide-criteria-seabed-protection-2023-06-08_en)）。

**截止日期与现状。** 第三周期标注为2024–2030年，第8/9/10条的更新截止日期为2024年10月15日（[DG ENV](https://environment.ec.europa.eu/topics/marine-and-coastal-environment/implementation-marine-strategy-framework-directive_en)）。未找到欧盟委员会依据第12条对2024年报告所作的评估。第11条监测更新应于2026年10月15日前通过 Reportnet 3 提交，指南 GD21 于2026年4月24日通过（两者均 unverified，来自摘要片段）。第三周期措施计划约在2027年制定、并于2028年3月31日前报告，这仅为推断。评估文件 SWD(2025) 50（2025年3月6日）认定2020年前未实现良好环境状况，并指出存在“数据问题”（[欧盟委员会](https://environment.ec.europa.eu/news/commission-evaluates-sea-protection-and-bathing-water-quality-laws-2025-03-06_en)）。修订咨询于2025年12月16日至2026年3月9日进行，将与《海洋法》（Ocean Act）相协调（[欧盟委员会](https://environment.ec.europa.eu/news/commission-launches-consultation-marine-protection-rules-2025-12-16_en)）。截至2026年12月2日未发现立法提案，因此该指令和 Decision 2017/848 维持不变。

**BAT 输出如何提供帮助。**
- `msfd_broad_habitat_types.csv` 和 `msfd_support.csv` 给出由 EUNIS 分区和底质推导的大类栖息地类型范围及异质性。这正是 D6C4/D6C5 百分比所需的“自然范围”分母。
- `species_indicators.csv` 服务于《栖息地指令》物种的 D1C4/D1C5。共享社会经济路径（SSP）预测有助于区分气候驱动的分布范围变化与压力影响。
- 环境DNA（eDNA）检测、Darwin Core 出现记录以及 α/β 多样性适用于第11条监测更新。
- `trends_protected_taxa.csv` 至多可作为 D1C2 的替代指标，因为出现记录报告率并非丰度。
- `network_comparison.csv` 和 `brief.html` 支持第13(4)条中的海洋保护区网络要素。

**局限。** BAT 不测量丧失或压力（D6C1–D6C5），不标记非本地物种（D2），也没有兼捕数据（D1C1）。参考区域为矩形，而非 MSFD 官方亚区多边形。

### 3.5 《自然恢复条例》（NRR）(EU) 2024/1991

**法律依据与条款。** 该条例于2024年8月18日生效（[NRR 官方公报文本](http://publications.europa.eu/resource/celex/32024R1991)）。

第5条涵盖海洋生态系统：
- 5(1)：到2030 / 2040 / 2050年，对附件II第1–6组中未处于良好状况的面积，分别至少在 30 % / 60 % / 90 % 上实施恢复措施。第7组（深至1,000 m的软质沉积物）另有其目标。
- 5(2)：向有利参考面积重建（30 % / 60 % / 100 %）。
- 5(5)：恢复附件III物种、《栖息地指令》附件II/IV/V海洋物种以及《鸟类指令》鸟类的栖息地。
- 5(6)：依据第17条、第12条和 MSFD 报告选择“最适宜区域”。
- 5(7)：使状况未知者变为已知，2030年前至少覆盖第1–6组的 50 %，2040年前全部覆盖。
- 5(8)：生态连贯性与连通性。

附件II采用2022年修订的 EUNIS 海洋分类体系，并与《栖息地指令》附件I类型相对照。附件III列出22个条目，主要为板鳃类和鲑科鱼类。

规划条款规定了计划应包含的内容：
- 第14(2)条：栖息地面积和地图、未处于良好状况的面积、“考虑到……气候变化导致的环境条件预计变化”的有利参考面积，以及“鉴于……气候变化导致的持续和预计变化”最适宜重建的区域。
- 第15(3)(a)条：“潜在待恢复区域的指示性地图”。
- 第20条：至少每6年监测一次。第20(8)条要求提供符合 INSPIRE 的公开数据。第20(9)条列举了 GIS、Copernicus、“人工智能、高级数据分析”。
- 第21条：报告，包括“地理参考地图”。

**截止日期与现状。**
- 计划草案（第16条）：2026年9月1日。二手资料中关于提交数量的说法相互矛盾：7份已提交 vs 20份缺失 (unverified)。
- 欧盟委员会意见：6个月内，即约2027年3月1日。
- 最终计划：提交后一年内（[欧盟委员会](https://environment.ec.europa.eu/news/eu-countries-submit-draft-plans-restoring-nature-2026-09-01_en)）。
- 计划格式：Implementing Regulation (EU) 2025/912，通过 Reportnet 3 提交（[2025/912](http://publications.europa.eu/resource/celex/32025R0912)）。
- 报告：2028年6月30日前报告恢复中的面积，此后每3年一次；2031年6月30日前提交附地图的完整报告。
- 计划修订：2032年和2042年6月30日前，并考虑气候预测。
- 欧盟委员会评估：2033年12月31日前（第26条）。

**BAT 输出如何提供帮助。**
- `species_indicators.csv` 中的物种分布模型（SDM）SSP 变化以及 `refugia_*_cog.tif` 回应了第14(2)条对物种栖息地和重建区域的气候预测输入要求。
- `richness_*_cog.tif` 和区域栖息地占比支持第5(6)条下“最适宜区域”的选择。
- `protected_habitat_types.csv` 和 EUNIS 类别地图与附件II各组相关联。EUNIS 代码存在重叠，例如 MB252 *Posidonia*（波喜荡草），对应 1120。
- 异质性比率和地形可反映第5(8)条下的连通性与连贯性。
- eDNA 和趋势输出可为第20条监测提供数据。
- COG 地图符合第15(3)(a)条和第21(2)条的地图要求。

**局限。** BAT 不评估栖息地状况，因此无法填补第5(7)条的“状况未知”缺口。MPA Europe 的六种栖息地产品（海草、海带、maerl 钙藻床、珊瑚、双壳类床、多毛类礁）与附件II第1–5组高度对应，但目前尚未读取。保护名录中没有 NRR 附件III一栏。

### 3.6 《欧盟2030年生物多样性战略》，COM(2020) 380

**承诺。** 该战略承诺对至少 30 % 的欧盟海域实施法律保护，并对其中至少三分之一（10 %）实施严格保护。所有保护区均应得到有效管理，具备“明确的保护目标和措施”并开展监测。严格保护针对“具有极高生物多样性价值或潜力”且“最易受气候变化影响”的区域。成员国应在2023年底前显示出显著进展，欧盟委员会应在2024年前评估进展（[COM(2020) 380](http://publications.europa.eu/resource/cellar/a3c806a6-9ab3-11ea-9d2d-01aa75ed71a1.0001.03/DOC_1)）。根据目标4，受保护的栖息地和物种不得出现退化，且在未处于有利状况者中，至少 30 % 应在2030年前达到有利状况或呈现积极趋势（[理事会 6341/26](https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf)）。

**现状。** 欧盟海洋保护区覆盖率为 13.8 %（2024年数据），30 % 目标“不太可能”实现（[欧洲环境署（EEA）](https://www.eea.europa.eu/en/analysis/indicators/marine-protected-areas-in-europes-seas)）。未找到2024年评估或中期审查。标准指南 SWD(2022) 23 无法核实。

**BAT 输出如何提供帮助。** `network_comparison.csv` 和仪表板显示哪些区域增加了独有的受保护分类群或栖息地类型。丰富度和避难所栅格指出了气候稳定的高价值候选区域，符合严格保护标准。`brief.html` 支持“有效管理……明确的保护目标”这一承诺。`art17_support.csv` 和 `trends_protected_taxa.csv` 为目标4提供背景信息。

### 3.7 《海洋行动计划》，COM(2023) 102（2023年2月21日）

**行动。**
- 成员国应在2024年3月底前通过措施或联合建议，禁止在保护海床和海洋物种的自然2000（Natura 2000）海洋保护区内进行移动式底层捕捞。
- 成员国应概述到2030年在所有海洋保护区逐步淘汰该捕捞方式的安排，对至少 20 % 的本国水域制定详细计划，并公布路线图。
- 针对港湾鼠海豚（波罗的海主体、黑海、伊比利亚大西洋）和真海豚（比斯开湾）的兼捕措施应于2023年底前出台。
- 针对扁鲨、普通鳐、犁头鳐、鲟鱼、海龟、巴利阿里鹱、僧海豹等的兼捕措施应于2024年底前出台。
- 成员国应根据 Decision 2017/848 设定 D6 海床阈值。
- 到2030年，严格保护重要的产卵场和育幼场（[COM(2023) 102](https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf)）。

**现状。** 未找到欧盟委员会关于路线图的报告。

**BAT 输出如何提供帮助。** `species_indicators.csv` 涵盖已建模的指定兼捕物种。海床大类栖息地表和受保护栖息地表支持底层捕捞计划。BAT 不含捕捞努力量数据。

### 3.8 《欧洲海洋公约》（2025）、《海洋法》、OceanEye 与海洋数字孪生

**概述。** 《海洋公约》COM(2025) 281（2025年6月5日）是一份非立法性通讯，其首要优先事项是“保护和恢复海洋健康”。它宣布将“在2027年前”出台以修订后的《海洋空间规划指令》（MSP）为基础的《海洋法》，并提出海洋观测倡议、到2030年投入运行的海洋数字孪生以及蓝碳保护区（[《海洋公约》](https://oceans-and-fisheries.ec.europa.eu/european-ocean-pact_en)）。

**2026年的里程碑。**
- 《海洋法》咨询：2026年4月23日至7月16日。
- OceanEye 发布：2026年6月3日。
- 《共同渔业政策》（CFP）评估：2026年4月30日。
- 渔业和水产养殖2040愿景：2026年10月20日。

截至2026年11月20日，《海洋法》仍处于“已宣布”状态，尚无提案。欧盟委员会目前计划于2027年初提出（[欧洲议会立法列车](https://www.europarl.europa.eu/legislative-train/theme-sustaining-our-quality-of-life-food-security-water-and-nature/file-ocean-act)）。

**BAT 输出如何提供帮助。** Argo 工作流、RO-Crate、COG 栅格和 Darwin Core 记录契合云数据湖模式。EMODnet 与 Copernicus Marine 共同构成 EDITO 数据湖（[EMODnet](https://emodnet.ec.europa.eu/en/partnership/emodnet-european-digital-twin-ocean-edito)）。尚未核查 EDITO 的技术要求。

### 3.9 《海洋空间规划指令》（MSP）2014/89/EU，以及 RED III 加速区

**义务。** 成员国应于2016年9月18日前完成转化，并于2021年3月31日前通过规划（[第15条](https://www.legislation.gov.uk/eudr/2014/89/article/15)）。第二份实施报告 COM(2026) 174（2026年4月29日）得出三点结论：
- 22个沿海成员国中有20个已制定规划；希腊和克罗地亚尚未覆盖其全部水域。
- 除少数规划外，基于生态系统的方法“在很大程度上停留于叙述层面”。
- 数据和监测较为分散。审查即将开展，《海洋法》将以 MSP 修订为基础（[COM(2026) 174](https://www.cdep.ro/afaceri_europene/CE/2026/COM_2026_174_1_EN_ACT_part1_v4.pdf)）。

**可再生能源加速区（部分未核实）。** 理事会建议 (EU) 2024/1343 称 MSP 是根据 RED III 第15b/15c条识别可再生能源加速区的“关键工具”。第15c条的条文、其2026年2月21日的截止日期以及对自然2000（Natura 2000）区域的排除均未经核实。

**BAT 输出如何提供帮助。** 物种丰富度、气候避难所、异质性热点和地形栅格，连同站点简报，可作为规划修订、战略环境评价（SEA）和加速区筛选的环境敏感性图层。

### 3.10 《共同渔业政策》（CFP），条例 (EU) No 1380/2013，第11条

**法律依据。** 第2(3)条确立了基于生态系统的方法。第11(1)条允许成员国在为履行《海洋战略框架指令》（MSFD）第13(4)条、《鸟类指令》第4条或《栖息地指令》第6条所必需时，对本国船旗船舶采取国家措施。若其他成员国具有直接管理利益，第11(2)–(3)条规定由欧盟委员会根据联合建议通过授权法案。发起国须提供“理由及支持性科学证据”。其他成员国有六个月时间提交联合建议，欧盟委员会有三个月时间予以通过。第18(5)条要求联合建议“基于现有最佳科学建议”（[CFP](http://publications.europa.eu/resource/celex/32013R1380)）。

**与试点的相关性。**
- 授权条例 (EU) 2023/340 在德国站点（包括 **DE1003301 Doggerbank**）保护1110、1170和港湾鼠海豚。它还涵盖荷兰站点，包括 **Klaverbank (NL2008002)**（[2023/340](http://publications.europa.eu/resource/celex/32023R0340)）。
- 授权条例 (EU) 2025/2191（《官方公报》29.10.2025）涵盖针对1110沙洲的 **DE1003301 和 NL2008001**，以及针对港湾鼠海豚的卡特加特海峡站点。该进程从2008年的讨论开始，2019年形成联合建议，2023年更新，2024年获得 STECF 积极评估，2025年通过法案。1110的保护状况“仍被评估为不利”（[理事会 ST 12186/25](https://data.consilium.europa.eu/doc/document/ST-12186-2025-INIT/en/pdf)；[BOE 官方公报镜像](https://www.boe.es/doue/2025/2191/L00001-00008.pdf)）。
- CFP 评估（2026年4月30日）发现“进展缓慢”。未发现修订 CFP 的提案。

**BAT 输出如何提供帮助。** 对于新的联合建议，Doggersbank 式简报、`protected_habitat_types.csv`、地形图以及港湾鼠海豚的物种分布模型（SDM）地图，正是第11(3)条所述的那类支持性证据。措施通过后，`trends_protected_taxa.csv` 和环境DNA（eDNA）可显示状况是否发生变化。2026年卡特加特海峡法案草案已存在，但未经核实。

### 3.11 技术措施条例 (EU) 2019/1241 及深海条例 2016/2336 和 2022/1614

**条例 2019/1241**（[《官方公报》文本](http://publications.europa.eu/resource/celex/32019R1241)）：
- 第10条禁止捕捞《栖息地指令》附件IV所列鱼类以及（2019/1241）附件I所列物种。
- 第11条禁止捕捞《栖息地指令》附件II/IV所列海洋哺乳动物和爬行动物以及《鸟类指令》所涉海鸟。
- 第12条禁止在敏感栖息地区域使用所列渔具，并允许通过 CFP 第11条关闭脆弱海洋生态系统（VME）区域。
- 第15条和附件XIII允许通过联合建议采取区域性兼捕措施，包括在所列区域强制使用声学驱赶装置。
- 第31条规定欧盟委员会每三年提交一次报告（2020年、2023年、2026年）。未找到2026年报告。

**条例 2016/2336** 对400 m以深适用 VME 遭遇规则（[《官方公报》文本](http://publications.europa.eu/resource/celex/32016R2336)）。**实施条例 2022/1614** 对400–800 m的87个 VME 区域关闭底层渔具作业（[《官方公报》文本](http://publications.europa.eu/resource/celex/32022R1614)）。

**BAT 输出如何提供帮助。** 受保护物种名录包含 2019/1241 一栏，因此 SDM 和 eDNA 可显示禁捕物种在何处具有适宜栖息地或已被检出。地形图和 EUNIS 地图可按狮子湾峡谷试点的方式与 VME 多边形进行比较。所有这些仅作为背景信息：没有捕捞努力量或兼捕数据。

### 3.12 气候适应战略、《欧洲气候法》、EUCRA 及2026年韧性一揽子方案

**相关文书的规定。**
- COM(2021) 82 将基于自然的解决方案作为跨领域内容。它将保护和恢复“沿海和海洋生态系统”列为无悔选项，并通过哥白尼计划（Copernicus）和 EMODnet 填补海洋知识空白（[COM(2021) 82](http://publications.europa.eu/resource/celex/52021DC0082)）。
- 《欧洲气候法》第5(4)条要求国家适应战略“基于可靠的气候变化和脆弱性分析”，并促进基于生态系统的适应（[2021/1119](http://publications.europa.eu/resource/celex/32021R1119)）。
- EUCRA（2024年3月11日）识别出36项重大风险（[欧洲环境署（EEA）](https://www.eea.europa.eu/en/analysis/publications/european-climate-risk-assessment)）。
- 2026年10月27日，欧盟委员会提出一项韧性一揽子方案，其中包括拟议的《欧洲气候韧性法》COM(2026) 720。其海洋相关内容未经核实（[欧洲议会立法列车](https://www.europarl.europa.eu/legislative-train/theme-a-new-plan-for-europe-s-sustainable-prosperity-and-competitiveness/file-european-framework-for-climate-resilience-(1))）。

**BAT 输出如何提供帮助。** 基于共享社会经济路径（SSP）的栖息地变化和气候避难所，正是这些文本所述的那类脆弱性分析。

### 3.13 INSPIRE 指令 2007/2/EC 及其2025年修订提案

**相关主题。** I.9 保护地、III.15 海洋地理要素、III.16 海区、III.17 生物地理区、III.18 栖息地和生境，以及 III.19 物种分布（[INSPIRE](http://publications.europa.eu/resource/celex/32007L0002)）。

**修订。** 程序 2025/0393(COD)（2025年12月10日，综合方案VIII）将取消包括互操作性在内的实施细则授权，并将数据访问迁移至 data.europa.eu。据所查，该提案尚未通过（[OEIL](https://oeil.europarl.europa.eu/oeil/en/document-summary?id=1878164)）。

**BAT 输出如何提供帮助。** COG 栅格和 CSV 表格可对应这些主题。以 DCAT-AP 元数据发布这些数据将符合拟议方向（此为推断）。《自然恢复条例》（NRR）第20(8)条也提及 INSPIRE。

### 3.14 《开放数据指令》(EU) 2019/1024 及《高价值数据集条例》(EU) 2023/138

**适用范围。** 条例 2023/138 自2024年6月9日起适用（推算日期）。其环境类别涵盖上述 INSPIRE 主题。它还涵盖《栖息地指令》第4、6、16和17条、《鸟类指令》第4、9和12条以及 MSFD 第6–11、13、14、17–19、26和27条下的数据。这些数据应以 CC0、CC BY 4.0 或“同等或限制更少”的许可发布（[HVD](http://publications.europa.eu/resource/celex/32023R0138)）。《数字综合方案》（COM(2025) 837）将把《开放数据指令》并入《数据法》(unverified)。

**许可冲突。** MPA Europe 的 SDM 采用 CC BY-NC 4.0 许可。它们本身并非高价值数据集，但由其派生的任何官方图层都会与 HVD 的许可条件相冲突。RO-Crate 明确保留了许可的来源链。

### 3.15 报告条例 (EU) 2019/1010 及欧洲环境署 Reportnet

条例 2019/1010 使《鸟类指令》第12条与第17条的六年周期保持一致，并修改了 INSPIRE 报告要求：每年3月31日前提交年度摘要，并由 EEA 发布年度概览（[2019/1010](http://publications.europa.eu/resource/celex/32019R1010)）。第17条、MSFD 和 NRR 规划的提交均通过 Reportnet 3 进行。EEA 的义务数据库（ROD）无法访问，因此义务编号未经核实。BAT 尚未按 Reportnet 模式输出数据。其 CSV 表格是朝此方向迈出的一步。

### 3.16 EMODnet、哥白尼海洋服务与欧盟海洋数字孪生

**法律依据。** EMFAF 条例 2021/1139 第32条资助海洋知识，用于自然指令下的“监测以及站点指定和管理要求”以及 MSP。第52条支持 EMODnet（[EMFAF](http://publications.europa.eu/resource/celex/32021R1139)）。哥白尼海洋监测是航天计划条例 2021/696 的组成部分（[《官方公报》文本](http://publications.europa.eu/resource/celex/32021R0696)）。EMODnet 是海洋数字孪生的现场观测组成部分。

**BAT 输出如何提供帮助。** BAT 已读取 EMODnet 水深和 EUSeaMap、OBIS 以及 MPA Europe 数据。其 Darwin Core 格式的 eDNA 输出可回流至 OBIS 和 EMODnet Biology。

### 3.17 奥斯陆-巴黎公约（OSPAR）

**框架。**
- NEAES 2030 于2021年通过，并于2025年6月26日在维戈修订。目标 S5.04 为物种以及底栖和中上层栖息地的恢复。
- 政策目标是到2030年建成覆盖至少30 %海域的海洋保护区（MPA）和 OECM 网络（[NEAES](https://www.ospar.org/convention/strategy)）。

**现状。**
- 截至2025年底，该网络有625个 MPA，覆盖12.0 %。大北海达到22.0 %。该网络“尚不能被视为具有生态连贯性”（[2025年 MPA 状况](https://oap.ospar.org/en/versions/3771-en-1-0-0-mpa-status-2025/)）。
- 受威胁和/或衰退物种名录为协议 2008-06，于2021年修订。新的状况评估（鳕鱼、*Sabellaria spinulosa*、亚速尔帽贝、maerl 石灰藻床）于2026年6月25日获批。
- RAP-Benthic 覆盖陆架和陆坡直至800 m深度。
- 2029年中期评估将“首次在所有评估中”纳入气候变化（[OSPAR 2026](https://www.ospar.org/news/osparcommission2026)）。
- 维戈会议将海域扩展至马卡罗尼西亚。

**BAT 输出如何提供帮助。** 受保护名录包含 OSPAR 物种，SDM 覆盖42个 OSPAR 物种中的41个。SSP 预测适用于 IA 2029 的气候整合。`network_comparison.csv` 可说明连贯性问题。名录中的 OSPAR 栖息地没有 EUNIS 代码，因此暂时无法与栖息地地图匹配。

### 3.18 赫尔辛基委员会（HELCOM）

**框架。** 更新后的 BSAP（2021）设定了“最迟于2030年”完成的行动。其中包括覆盖波罗的海至少30 %的 MPA 网络，其中三分之一实行严格保护（[BSAP](https://helcom.fi/baltic-sea-action-plan/)）。2023年覆盖率约为16.5 %（[HELCOM 2023](https://stateofthebalticsea.helcom.fi/wp-content/uploads/2023/11/Protection-and-restoration-chapter.pdf)）。行动 B7 要求 MPA 网络到2030年保护红色名录物种和生境。

**红色名录II与 HOLAS。** 红色名录II（BSEP 205/206，2025）列有95个受威胁物种（2013年为69个），以及15个受威胁生境和栖息地（此前为25个）。部分变化反映了新的数据驱动方法（[红色名录II物种](https://helcom.fi/wp-content/uploads/2025/06/Red-List-II-species-2025.pdf)）。HOLAS 4 覆盖2022–2027年，并于2029年发布报告（[HOLAS](https://helcom.fi/baltic-sea-trends/holistic-assessments/)）。

**BAT 输出如何提供帮助。** 2022–2027年的趋势和 eDNA 可为 HOLAS 4 提供输入。简报可报告 B7 式的覆盖情况。需先完成两件事：将受保护名录中的 HELCOM 各栏更新为红色名录II，以及建立 HELCOM HUB 与 EUNIS 之间的对照表。

### 3.19 《巴塞罗那公约》（UNEP/MAP）

**框架。**
- 欧盟是 SPA/BD 议定书的缔约方（理事会决定 1999/800/EC）。附件修正案对欧盟具有约束力，理事会文本将其与 MSFD 关联（[理事会 ST 14612/25](https://data.consilium.europa.eu/doc/document/ST-14612-2025-INIT/en/pdf)）。
- COP24（开罗，2025年12月2–5日）审议了将3种软骨鱼类和6种海绵列入附件II，以及将4种板鳃类从附件III移至附件II。未见到最终文本。
- 决定 IG.27/6 通过了 EcAp 路线图 2026–2035 和升级版 IMAP。
- 《开罗宣言》承诺到2030年实现30 %的保护。COP25 将于2027年在克罗地亚举行（[UNEP/MAP](https://www.unep.org/unepmap/news/news/cop24-reaffirms-mediterranean-commitment-environmental-protection-and-sustainable)）。
- 2019年栖息地参考名录（IG.24/7）使用修订后的 EUNIS 代码（[IG.24/7](https://www.rac-spa.org/sites/default/files/doc_cop/cop21/decision_24_7_eng.pdf)）。
- MED QSR 2023 覆盖2018–2023年（[WeDocs](https://wedocs.unep.org/20.500.11822/46733)）。

**BAT 输出如何提供帮助。** 对于 ESZZ16001 试点，`protected_habitat_types.csv` 在 EUNIS 第3级将巴塞罗那条目匹配为候选项，将更深层级的条目匹配为可能的子类型。SDM 可作为 IMAP CI3（物种分布）的替代指标，栖息地范围可作为 CI1 的替代指标（CI 措辞未经核实）。受保护名录中的巴塞罗那各栏可能早于 COP24 的变更。

### 3.20 黑海（《布加勒斯特公约》）简述

《布加勒斯特公约》（1994年生效）通过2009年修订的战略行动计划以及2002年通过的生物多样性议定书予以实施（[UNEP](https://www.unep.org/en/bucharest-convention)）。欧盟不是缔约方(unverified, 观察员)。保加利亚和罗马尼亚在该海域适用 MSFD。BAT 可针对黑海区域运行，但受保护名录中没有黑海公约一栏。

### 3.21 《生物多样性公约》（CBD）昆明-蒙特利尔全球生物多样性框架（GBF）

**目标与欧盟立场。** 目标3旨在到2030年通过保护区和 OECM 保护至少30 %的沿海和海洋区域，优先考虑对生物多样性重要的区域（[CBD](https://www.cbd.int/gbf/targets/3)）。欧盟于2024年7月上传了针对所有 GBF 目标的国家目标，并将《生物多样性战略》视为其国家生物多样性战略和行动计划（NBSAP）（[CBD 欧盟概况](https://www.cbd.int/countries/profile?country=eur)）。

**现状。** 第七次国家报告应于2026年2月28日前提交(unverified)。在埃里温举行的 COP17（2026年10月19–31日）发现，全球在23项目标中的22项上进度落后。COP18 将于2028年举行（[Carbon Brief](https://www.carbonbrief.org/cop17-key-outcomes-agreed-at-the-un-biodiversity-conference-in-yerevan)）。

**BAT 输出如何提供帮助。** 间接地通过欧盟报告发挥作用：第17条、MSFD 和 NRR 第21条为欧盟的国家报告提供输入。网络和物种丰富度输出与目标3相关，面向 NRR 的输出与目标2相关，物种输出与目标4相关。目标2和目标4的措辞未经核实。

## 4. 调查结果表

| # | 法律文书 | 条款 / 规定 | 调查结果（义务或行动） | 截止日期 / 状态 | 相关BAT输出 | 来源URL |
|---|---|---|---|---|---|---|
| 1 | 栖息地指令 | 第1(i)条 | 物种有利保护状况（FCS）：分布范围“在可预见的未来不太可能减少”；充足的栖息地“很可能会继续存在” | 现行有效；未经修订（2013年合并版本） | `species_indicators.csv`、`art17_support.csv`（SSP变化） | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 2 | 栖息地指令 | 第1(e)条 | 栖息地有利保护状况（FCS）：分布范围和面积稳定或增加；结构和功能很可能持续 | 现行有效 | `protected_habitat_types.csv`、`msfd_broad_habitat_types.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 3 | 栖息地指令 | 第4(1)条，附件III | 依据附件III标准提出站点清单；根据第11条监测结果进行调整 | 持续进行 | 区域适宜栖息地占比、`network_comparison.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 4 | 栖息地指令 | 第4(4)条 | 最迟在6年内将SCI指定为SAC | 持续进行 | `brief.html` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 5 | 栖息地指令 | 第6(1)–(2)条 | 为SAC制定保护措施；避免退化和干扰 | 持续进行 | `brief.html`、`trends_protected_taxa.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 6 | 栖息地指令 | 第6(3)–(4)条 | 适当评估；IROPI与补偿；对优先类型（如1120\*）适用更严格规则 | 持续进行 | `richness_*_cog.tif`、`protected_habitat_types.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 7 | 栖息地指令 | 第11条 | 在全境监测保护状况 | 持续 | `edna_protected_detections.csv`、Darwin Core、`trends_protected_taxa.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 8 | 栖息地指令 | 第12(4)条 | 监测附件IV(a)物种（鲸目动物、海龟）的意外捕获和致死 | 持续 | 仅提供物种分布模型（SDM）背景（无兼捕数据） | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 9 | 栖息地指令 | 第17(1)条 | 每六年报告措施、保护状况和监测情况 | 2019–2024周期截止2025年7月31日 (unverified; 已确认“2025年到期”) | `art17_support.csv` | https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf |
| 10 | 栖息地指令 | 第17条格式 | 参数：分布范围、种群、物种栖息地、未来前景；威胁与措施矩阵 | 2019–2024指南，2023年6月 (unverified) | `art17_support.csv`（未来前景、置信度） | https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf |
| 11 | 栖息地指令 | 第17条格式 | 分布范围可根据模拟分布计算 | 2019–2024周期 | `species_indicators.csv`（适宜面积） | https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf |
| 12 | 栖息地指令 | 第17条未来前景 | 时间跨度约12年，短于SSP的2050/2100年 | (unverified) | SSP变化作为气候威胁背景 | https://cdr.eionet.europa.eu/help/habitats_art17/Reporting2025/Final%20Guidelines%20Art.%2017_2019-2024.pdf/ |
| 13 | 栖息地指令 | 第17(2)条 | 欧盟委员会在收到报告后2年内编制综合报告；《自然状况》报告预计2026年底发布 | 截至2026年12月2日未确认发布；BISE称2027年 (unverified) | `network_comparison.csv`（自然2000贡献） | https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf |
| 14 | 栖息地指令 | 附件I | 海洋类型1110–1180、8330；1120\*、1150\*为优先类型 | 现行有效 | `protected_habitat_types.csv`（1110/1120/1170/1180候选） | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 15 | 栖息地指令 | 附件II、IV、V | 海洋物种，包括所有鲸目动物和海龟（IV）、海豹、鲟鱼、红藻石（V） | 现行有效 | `eu_protected_marine_species.csv`、`assessability_gaps.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 |
| 16 | 栖息地指令 + 鸟类指令 | 压力测试 | 适应性检查更新：第6条、监测与报告、附件更新 | 最终报告2026年底；未确认发布 | RO-Crate、`assessability_gaps.csv` | https://green-forum.ec.europa.eu/nature-and-biodiversity/stress-test-birds-and-habitats-directives_en |
| 17 | 栖息地指令 + 鸟类指令 | 综合法案VIII（RSEA） | 简化第6(3)条评估；不修订指令本身 | 理事会授权2026年9月30日；待欧洲议会审议 | 站点简报用于加快筛查 | https://www.consilium.europa.eu/en/press/press-releases/2026/09/30/simplification-council-agrees-negotiating-stance-to-fast-track-environmental-assessments/ |
| 18 | 鸟类指令 | 第4(1)–(2)条 | 将最适宜的区域划为SPA，“在地理意义上的海域和陆地区域内” | 持续进行 | 保护名录（鸟类指令附件I）；无海上海鸟数据 | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009L0147-20190626 |
| 19 | 鸟类指令 | 第4(3)–(4)条 | SPA应构成连贯整体；避免退化（经第7条适用栖息地指令第6(2)–(4)条） | 持续进行 | `network_comparison.csv`（有限） | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009L0147-20190626 |
| 20 | 鸟类指令 | 第12(1)条 | 与栖息地指令第17条同年提交六年期报告；格式一致 | 2019–2024周期2025年到期 | `trends_protected_taxa.csv`（鸟类，有限） | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009L0147-20190626 |
| 21 | 伯尔尼公约 | 第8号决议（2012） | 六年期报告；2019–2024周期采用欧盟第17条方法；不含鸟类 | 2019–2024轮次 | `art17_support.csv`（非欧盟缔约方） | https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf |
| 22 | 伯尔尼公约 | T-PVS/PA(2024)14；PA(2023)06 | 2019–2024格式；海洋要素可自愿报告 | (unverified) | `art17_support.csv` | https://rm.coe.int/pa06e-2023-report-4th-meeting-ad-hoc-working-group-on-reporting/1680ad54a4 |
| 23 | 伯尔尼公约 | 翡翠网络 | 晴雨表使用欧盟缔约方第12/17条数据 | 已上线；页面于2026-12-02在浏览器中核查 | 经第17条间接相关 | https://www.coe.int/en/web/bern-convention/-/launch-of-emerald-network-barometer-and-national-summary-dashboards-of-the-first-reporting-under-resolution-no-8-2012- |
| 24 | 海洋战略框架指令（MSFD） | 第17(2)条 | 每六年审查第8、9、10、11、13条要素 | 第三周期“2024–2030” | 所有表格 | https://www.legislation.gov.uk/eudr/2008/56/article/17 |
| 25 | 海洋战略框架指令（MSFD） | 第8、9、10条 | 更新评估、良好环境状况（GES）和目标 | 2024年10月15日到期；未找到欧盟委员会第12条评估 | `msfd_broad_habitat_types.csv`、`species_indicators.csv` | https://environment.ec.europa.eu/topics/marine-and-coastal-environment/implementation-marine-strategy-framework-directive_en |
| 26 | 海洋战略框架指令（MSFD） | 第11条 | 通过Reportnet 3更新监测计划；GD21指南2026年4月24日 | 2026年10月15日到期 (unverified) | eDNA Darwin Core、α/β多样性、`trends_protected_taxa.csv` | https://cdr.eionet.europa.eu/help/msfd/2024/Documents/Webinar_MSFD_Reporting_Arts_11and7_05-03-2026_FINAL.pdf |
| 27 | 海洋战略框架指令（MSFD） | 第13(1)–(3)条 | 措施计划；具成本效益；影响评估 | 第三周期日期约2027年/2028年3月 (unverified) | `brief.html` | https://www.legislation.gov.uk/eudr/2008/56/article/13 |
| 28 | 海洋战略框架指令（MSFD） | 第13(4)条 | 空间保护措施；连贯且具代表性的海洋保护区（MPA）网络 | 各措施计划的组成部分 | `network_comparison.csv`、`richness_*_cog.tif` | https://www.legislation.gov.uk/eudr/2008/56/article/13 |
| 29 | 海洋战略框架指令（MSFD） | 第20(1)条 | 欧盟委员会于2019年前提交评估报告，此后每六年一次 | 第二周期措施计划评估COM(2025) 3，2025年2月4日 | — | https://www.legislation.gov.uk/eudr/2008/56/article/20 |
| 30 | 海洋战略框架指令（MSFD） | 第6条 | 利用区域海洋公约机制进行协调 | 现行有效（文本未核实） | 保护名录中的区域海洋公约列 | https://eur-lex.europa.eu/eli/dir/2008/56/oj |
| 31 | 决定2017/848 | D1C4 | 分布范围与条件相符；对栖息地指令附件II/IV/V物种为主要标准 | 适用于第三周期 | `species_indicators.csv` | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 32 | 决定2017/848 | D1C5 | 物种栖息地：范围与状况；对栖息地指令物种为主要标准 | 适用 | `summary.json`适宜面积、`art17_support.csv` | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 33 | 决定2017/848 | D1C2 | 种群丰度未受不利影响（主要标准） | 适用 | `trends_protected_taxa.csv`（仅为代理指标） | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 34 | 决定2017/848 | D1C1 | 兼捕死亡率低于威胁水平 | 适用 | 无（缺口） | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 35 | 决定2017/848 | D2C1–D2C3 | 每6年期间新增非本地物种（NIS）最小化 | 适用 | `edna_protected_detections.csv`（无NIS标记；缺口） | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 36 | 决定2017/848 | D6C1–D6C5 | 按广域栖息地类型统计海床丧失和不利影响 | 适用 | `msfd_broad_habitat_types.csv`（仅范围） | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 37 | 决定2017/848 | 表2 | 22种底栖广域栖息地类型，对应EUNIS MA–MG | 适用 | `msfd_broad_habitat_types.csv`、`msfd_support.csv` | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 38 | 决定2017/848 | 表1 | 物种组（鸟类、哺乳动物、海龟、鱼类、头足类） | 适用 | `species_indicators.csv` | https://www.legislation.gov.uk/eudn/2017/848/annex |
| 39 | 海洋战略框架指令（MSFD） / 2017/848 | 海床阈值 | 丧失≤2 %，受不利影响≤25 %；经海洋主管会议认可 | 2023年6月；用于更新评估和措施计划 | `msfd_support.csv`（自然范围基线） | https://environment.ec.europa.eu/news/eu-green-week-first-ever-eu-wide-criteria-seabed-protection-2023-06-08_en |
| 40 | 海洋战略框架指令（MSFD） | 欧盟委员会通知C/2024/2078 | 阐明阈值的使用 | 2024年发布（内容未核实） | `msfd_support.csv` | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ:C_202402078 |
| 41 | 海洋战略框架指令（MSFD） | 评估SWD(2025) 50 | 2020年前未实现GES；存在数据问题；有简化空间 | 2025年3月6日发布 | RO-Crate、Argo工作流 | https://environment.ec.europa.eu/news/commission-evaluates-sea-protection-and-bathing-water-quality-laws-2025-03-06_en |
| 42 | 海洋战略框架指令（MSFD） | 修订 | 就修订开展咨询；与《海洋法》协调 | 2025年12月16日–2026年3月9日；未找到提案 | — | https://environment.ec.europa.eu/news/commission-launches-consultation-marine-protection-rules-2025-12-16_en |
| 43 | 海洋战略框架指令（MSFD） | WISE-Marine | 2024年第8条国家描述符视图 | 已上线 (unverified) | 按广域栖息地类型和标准的表格 | https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/de/bal/d6/art8-2024/@@view-report-data-2024 |
| 44 | 自然恢复条例（NRR） 2024/1991 | 第28条 | 生效 | 2024年8月18日 | — | http://publications.europa.eu/resource/celex/32024R1991 |
| 45 | 自然恢复条例（NRR） 2024/1991 | 第5(1)条 | 恢复状况不佳的第1–6组中≥30/60/90 % | 2030 / 2040 / 2050 | `protected_habitat_types.csv`（部分） | http://publications.europa.eu/resource/celex/32024R1991 |
| 46 | 自然恢复条例（NRR） 2024/1991 | 第5(2)–(3)条 | 朝有利参考面积重建（30/60/100 %） | 2030 / 2040 / 2050 | `refugia_*_cog.tif`、SDM变化 | http://publications.europa.eu/resource/celex/32024R1991 |
| 47 | 自然恢复条例（NRR） 2024/1991 | 第5(5)条 | 恢复附件III、栖息地指令附件II/IV/V及鸟类指令海洋物种的栖息地 | 持续至2050年 | `species_indicators.csv`、`richness_*_cog.tif` | http://publications.europa.eu/resource/celex/32024R1991 |
| 48 | 自然恢复条例（NRR） 2024/1991 | 第5(6)条 | 依据第17条、第12条和MSFD报告确定“最适宜区域” | 纳入计划 | 区域栖息地占比、`art17_support.csv` | http://publications.europa.eu/resource/celex/32024R1991 |
| 49 | 自然恢复条例（NRR） 2024/1991 | 第5(7)条 | 查明状况：2030年前≥50 %第1–6组；2040年前全部；第7组2040/2050年前 | 2030 / 2040 / 2050 | 无状况数据（缺口）；eDNA部分覆盖 | http://publications.europa.eu/resource/celex/32024R1991 |
| 50 | 自然恢复条例（NRR） 2024/1991 | 第5(8)条 | 考虑生态连贯性和连通性 | 纳入计划 | 异质性比率、地形 | http://publications.europa.eu/resource/celex/32024R1991 |
| 51 | 自然恢复条例（NRR） 2024/1991 | 第14(2)条 | 确定FRA和重建区域，“考虑到……因气候变化……的预计变化” | 用于计划草案（2026年9月1日） | SDM 5种SSP × 2050/2100、`refugia_*_cog.tif` | http://publications.europa.eu/resource/celex/32024R1991 |
| 52 | 自然恢复条例（NRR） 2024/1991 | 第15(3)(a)条 | 潜在待恢复区域的指示性地图 | 纳入计划 | COG栅格、`map_*.png` | http://publications.europa.eu/resource/celex/32024R1991 |
| 53 | 自然恢复条例（NRR） 2024/1991 | 第16–17条 | 计划草案；欧盟委员会在6个月内提出意见；最终计划 | 草案2026年9月1日；最终约2027年 | `brief.html`、所有表格 | https://environment.ec.europa.eu/news/eu-countries-submit-draft-plans-restoring-nature-2026-09-01_en |
| 54 | 自然恢复条例（NRR） 2024/1991 | 实施条例2025/912 | 统一计划格式；Reportnet 3；“一次报告” | 2025年5月19日通过 | CSV表格（需进行格式映射） | http://publications.europa.eu/resource/celex/32025R0912 |
| 55 | 自然恢复条例（NRR） 2024/1991 | 第18条 | 需共同渔业政策（CFP）行动的海洋措施通过联合建议实施 | 纳入计划 | 站点简报作为证据 | http://publications.europa.eu/resource/celex/32024R1991 |
| 56 | 自然恢复条例（NRR）2024/1991 | 第19条 | 结合气候预测审查计划 | 2032年6月30日前、2042年6月30日前 | SDM SSP变化 | http://publications.europa.eu/resource/celex/32024R1991 |
| 57 | 自然恢复条例（NRR）2024/1991 | 第20条 | 每6年监测面积和状况；INSPIRE公开数据；GIS、哥白尼、人工智能 | 自2024年8月18日起 | eDNA、趋势、COG | http://publications.europa.eu/resource/celex/32024R1991 |
| 58 | 自然恢复条例（NRR）2024/1991 | 第21条 | 报告恢复中的面积；以地理参照地图报告进展 | 2028年6月30日（此后每3年）；2031年6月30日 | COG栅格 | http://publications.europa.eu/resource/celex/32024R1991 |
| 59 | 自然恢复条例（NRR）2024/1991 | 第26条 | 欧盟委员会评估，可能更新目标 | 2033年12月31日前 | — | http://publications.europa.eu/resource/celex/32024R1991 |
| 60 | 自然恢复条例（NRR）2024/1991 | 附件II、III | 按EUNIS 2022划分的七个生境组；附件III列22个物种 | 已生效 | `eu_protected_marine_habitats.csv`（无NRR附件III列） | http://publications.europa.eu/resource/celex/32024R1991 |
| 61 | 生物多样性战略2030 | COM(2020) 380 | 依法保护≥30 %的欧盟海域；严格保护≥10 % | 2030 | `network_comparison.csv`、`richness_*_cog.tif`、`refugia_*_cog.tif` | http://publications.europa.eu/resource/cellar/a3c806a6-9ab3-11ea-9d2d-01aa75ed71a1.0001.03/DOC_1 |
| 62 | 生物多样性战略2030 | COM(2020) 380 | 以明确目标和监测有效管理所有保护区 | 2030 | `brief.html` | http://publications.europa.eu/resource/cellar/a3c806a6-9ab3-11ea-9d2d-01aa75ed71a1.0001.03/DOC_1 |
| 63 | 生物多样性战略2030 | COM(2020) 380 | 2023年底前取得显著进展；欧盟委员会于2024年前评估 | 未找到评估 | — | http://publications.europa.eu/resource/cellar/a3c806a6-9ab3-11ea-9d2d-01aa75ed71a1.0001.03/DOC_1 |
| 64 | 生物多样性战略2030 | EEA指标 | 欧盟海洋保护区覆盖率13.8 %（2024年数据）；目标“不太可能”实现 | 页面日期2026年11月24日 | `brief.html`中的背景信息 | https://www.eea.europa.eu/en/analysis/indicators/marine-protected-areas-in-europes-seas |
| 65 | 生物多样性战略2030 | 目标4 | 不再恶化；≥30 %未达FCS者达到FCS或呈积极趋势 | 2030 | `art17_support.csv`、`trends_protected_taxa.csv` | https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf |
| 66 | 海洋行动计划 | COM(2023) 102 | 在海床自然2000 MPA中禁止移动底层捕捞；在所有MPA中逐步淘汰 | 措施/路线图2024年3月底；2030年淘汰；未找到进展报告 | `msfd_broad_habitat_types.csv`、`protected_habitat_types.csv` | https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf |
| 67 | 海洋行动计划 | COM(2023) 102 | 针对指定敏感物种的兼捕措施 | 2023年底 / 2024年底 / 2030 | `species_indicators.csv`（指定物种） | https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf |
| 68 | 海洋行动计划 | COM(2023) 102 | 设定D6海床阈值；严格保护产卵场和育幼场 | 阈值“立即”设定；区域2030年前 | `msfd_support.csv` | https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf |
| 69 | 欧洲海洋公约（Ocean Pact） | COM(2025) 281 | 六项优先事项；保护和恢复海洋健康；蓝碳保护区 | 2025年6月5日通过 | `refugia_*_cog.tif`、简报 | https://oceans-and-fisheries.ec.europa.eu/european-ocean-pact_en |
| 70 | 欧洲海洋法（Ocean Act） | 已宣布 | 修订MSP指令；单一海洋法；与MSFD协同 | 尚未提出；“2027年初” | 所有空间图层 | https://www.europarl.europa.eu/legislative-train/theme-sustaining-our-quality-of-life-food-security-water-and-nature/file-ocean-act |
| 71 | 海洋公约（Ocean Pact） | OceanEye、DTO | 海洋观测倡议；DTO投入运行 | OceanEye 2026年6月3日；DTO 2030年前 | Argo工作流、RO-Crate、COG | https://oceans-and-fisheries.ec.europa.eu/european-ocean-pact_en |
| 72 | 海洋空间规划指令（MSP） | 第15条 | 计划最迟通过时间 | 2021年3月31日；22个中已通过20个 | 用于修订的空间图层 | https://www.legislation.gov.uk/eudr/2014/89/article/15 |
| 73 | 海洋空间规划指令（MSP） | 第5(1)条、第14(2)条报告 | 基于生态系统的方法“大多停留在叙述层面”；审查即将进行 | COM(2026) 174，2026年4月29日 | `richness_*_cog.tif`、`refugia_*_cog.tif`、异质性 | https://www.cdep.ro/afaceri_europene/CE/2026/COM_2026_174_1_EN_ACT_part1_v4.pdf |
| 74 | 可再生能源指令III（RED III）/ MSP | 第15b/15c条；建议2024/1343 | 可再生能源加速区；MSP为关键工具 | 2026年2月21日前划定 (unverified) | 敏感性图层、简报 | https://eur-lex.europa.eu/eli/reco/2024/1343/oj/eng |
| 75 | 共同渔业政策（CFP）1380/2013 | 第2(3)条 | 基于生态系统的方法；尽量减少捕捞影响 | 已生效 | 背景信息 | http://publications.europa.eu/resource/celex/32013R1380 |
| 76 | 共同渔业政策（CFP）1380/2013 | 第11(1)–(3)条 | 落实栖息地指令第6条、鸟类指令第4条、MSFD第13(4)条的措施；“支持性科学证据” | 联合建议6个月内；3个月内通过 | `brief.html`、`protected_habitat_types.csv`、SDM地图 | http://publications.europa.eu/resource/celex/32013R1380 |
| 77 | 共同渔业政策（CFP）1380/2013 | 第18条 | 区域化；基于最佳可得科学的联合建议 | 已生效 | 站点简报 | http://publications.europa.eu/resource/celex/32013R1380 |
| 78 | 共同渔业政策（CFP） | 授权条例2023/340 | 德国站点（含DE1003301）及荷兰站点（含Klaverbank）的渔具措施 | 2023年2月16日公报 | 对比简报DE1003301、NL2008002 | http://publications.europa.eu/resource/celex/32023R0340 |
| 79 | 共同渔业政策（CFP） | 授权条例2025/2191 | 多格滩（DE1003301、NL2008001）1110生境禁用底层渔具；卡特加特海峡鼠海豚 | 2025年10月29日公报 | 试点NL2008001简报、趋势、eDNA | https://data.consilium.europa.eu/doc/document/ST-12186-2025-INIT/en/pdf |
| 80 | 技术措施条例 2019/1241 | 第10–11条 | 禁捕物种；不得捕获哺乳动物、爬行动物、海鸟 | 已生效 | 保护名录（2019/1241列）、SDM | http://publications.europa.eu/resource/celex/32019R1241 |
| 81 | 技术措施条例 2019/1241 | 第15条、附件XIII | 通过联合建议实施区域兼捕措施；声学驱赶装置 | 已生效 | 鲸类SDM（背景信息） | http://publications.europa.eu/resource/celex/32019R1241 |
| 82 | 技术措施条例 2019/1241 | 第31条 | 欧盟委员会每3年报告一次 | 未找到2026年报告 | 趋势（背景信息） | http://publications.europa.eu/resource/celex/32019R1241 |
| 83 | 深海捕捞条例 2016/2336、2022/1614 | 第9条；附件 | 400 m以下脆弱海洋生态系统（VME）遭遇规则；关闭87个VME区域（400–800 m） | 自2022年起生效 | `terrain_cog.tif`、EUNIS类别 | http://publications.europa.eu/resource/celex/32022R1614 |
| 84 | 气候适应战略 | COM(2021) 82 | 基于自然的解决方案；恢复沿海和海洋生态系统；哥白尼和EMODnet知识 | 2021年2月24日通过 | `refugia_*_cog.tif` | http://publications.europa.eu/resource/celex/52021DC0082 |
| 85 | 欧洲气候法 2021/1119 | 第5(4)条 | 国家适应计划基于“稳健的气候变化和脆弱性分析” | 已生效 | SDM SSP变化 | http://publications.europa.eu/resource/celex/32021R1119 |
| 86 | EUCRA / 气候韧性一揽子方案 | COM(2026) 720 | 36项气候风险（2024）；拟议气候韧性法 | 2026年10月27日提出；海洋内容未核实 | SDM SSP变化 | https://www.europarl.europa.eu/legislative-train/theme-a-new-plan-for-europe-s-sustainable-prosperity-and-competitiveness/file-european-framework-for-climate-resilience-(1) |
| 87 | INSPIRE 2007/2/EC | 附件I、III | 主题：保护地、海域、生境和生物群落、物种分布 | 已生效 | COG、CSV表 | http://publications.europa.eu/resource/celex/32007L0002 |
| 88 | INSPIRE | 2025/0393(COD) | 取消互操作性规则；通过data.europa.eu访问 | 2025年12月10日提出；尚未通过 | 元数据、RO-Crate | https://oeil.europarl.europa.eu/oeil/en/document-summary?id=1878164 |
| 89 | 高价值数据集（HVD）条例 2023/138 | 第4(3)条、附件 | 栖息地指令第17条、MSFD和INSPIRE生物多样性数据以CC BY 4.0或更宽松许可开放 | 自2024年6月9日起适用 | 许可沿袭（与CC BY-NC冲突） | http://publications.europa.eu/resource/celex/32023R0138 |
| 90 | 报告条例 2019/1010 | 鸟类指令第12条；INSPIRE第21、23条 | 每六年鸟类报告与第17条对齐；INSPIRE年度摘要 | 已生效 | 可用于Reportnet的表格（未来） | http://publications.europa.eu/resource/celex/32019R1010 |
| 91 | 欧洲海洋、渔业和水产养殖基金（EMFAF）2021/1139 | 第32、52条 | 服务于自然指令监测和MSP的海洋知识；支持EMODnet | 2021–2027 | Darwin Core数据提交至EMODnet Biology | http://publications.europa.eu/resource/celex/32021R1139 |
| 92 | EMODnet / 数字孪生海洋（DTO） | EDITO | 为DTO构建EMODnet现场数据+哥白尼海洋数据湖 | 进行中 | Argo + RO-Crate、COG | https://emodnet.ec.europa.eu/en/partnership/emodnet-european-digital-twin-ocean-edito |
| 93 | OSPAR | NEAES 2030，S5.04 | 物种及底栖和中上层生境的恢复；≥30 % MPA+OECM | 2030；2025年6月26日修订 | `species_indicators.csv`、`network_comparison.csv` | https://www.ospar.org/convention/strategy |
| 94 | OSPAR | 2025年MPA状况 | 覆盖率12.0 %；网络在生态上不连贯 | 2025年底 | `network_comparison.csv` | https://oap.ospar.org/en/versions/3771-en-1-0-0-mpa-status-2025/ |
| 95 | OSPAR | 协议2008-06 | 受威胁和/或衰退物种与生境名录（2021年修订）；新的状况评估获批 | 2026年6月25日 | 保护名录中的OSPAR列 | https://www.ospar.org/news/osparcommission2026 |
| 96 | OSPAR | IA 2029；RAP-Benthic | 所有评估纳入气候因素；底栖恢复至800 m | IA 2029 | SDM SSP变化、地形 | https://www.ospar.org/news/osparcommission2026 |
| 97 | HELCOM | BSAP 2021 | ≥30 % MPA，其中三分之一严格保护；B7保护红色名录要素 | 2030年前；2023年约16.5 % | `network_comparison.csv` | https://stateofthebalticsea.helcom.fi/wp-content/uploads/2023/11/Protection-and-restoration-chapter.pdf |
| 98 | HELCOM | 红色名录II（BSEP 205/206） | 95个受威胁物种；15个受威胁生物群落 | 2025年发布 | 需更新保护名录 | https://helcom.fi/wp-content/uploads/2025/06/Red-List-II-species-2025.pdf |
| 99 | HELCOM | HOLAS 4 | 2022–2027年综合评估 | 2029年出结果 | `trends_protected_taxa.csv`、eDNA | https://helcom.fi/baltic-sea-trends/holistic-assessments/ |
| 100 | 巴塞罗那公约 | SPA/BD议定书附件II/III | COP24修正：新增3种鱼类+6种海绵；4种升级 | COP24 2025年12月2–5日；最终文本未核实 | 保护名录中的巴塞罗那列 | https://data.consilium.europa.eu/doc/document/ST-14612-2025-INIT/en/pdf |
| 101 | 巴塞罗那公约 | 决定IG.24/7 | 基于修订版EUNIS的生境类型参考名录 | 2019年12月通过 | `protected_habitat_types.csv`（ESZZ16001） | https://www.rac-spa.org/sites/default/files/doc_cop/cop21/decision_24_7_eng.pdf |
| 102 | 巴塞罗那公约 | IG.27/6；开罗宣言 | EcAp路线图2026–2035、升级版IMAP；2030年前保护30 % | 2025年12月通过；COP25 2027 | SDM（CI3替代指标）、生境范围（CI1） | https://www.unep.org/unepmap/news/news/cop24-reaffirms-mediterranean-commitment-environmental-protection-and-sustainable |
| 103 | 黑海 | 布加勒斯特公约 | 战略行动计划（2009年修订）；2002年生物多样性议定书；欧盟非缔约方 | 1994年生效（欧盟地位未核实） | BAT可运行；无名录列 | https://www.unep.org/en/bucharest-convention |
| 104 | CBD GBF | 目标3 | 通过保护区和OECM保护≥30 %的沿海和海洋区域 | 2030 | `network_comparison.csv`、丰富度 | https://www.cbd.int/gbf/targets/3 |
| 105 | CBD GBF | 欧盟国家目标、NBSAP | 欧盟目标已上传；生物多样性战略作为NBSAP | 2024年7月 | 通过欧盟报告间接相关 | https://www.cbd.int/countries/profile?country=eur |
| 106 | CBD GBF | COP17全球审查；第7次国家报告 | 23项目标中22项偏离轨道；报告应于2026年2月28日提交 | COP17 2026年10月；COP18 2028；报告日期未核实 | 间接相关 | https://www.carbonbrief.org/cop17-key-outcomes-agreed-at-the-un-biodiversity-conference-in-yerevan |

## 5. 差距：BAT 目前尚无法支持的义务

以下为未来工作的候选事项，来源于上文各法律文书文本以及 PLAN-BATs_for_policy.md 第 8 节。

| 差距 | 受影响的法律文书 | 候选工作 |
|---|---|---|
| 生境**状况**及“状况未知”所占比例 | NRR 第 5(1)、5(7)、20 条；《栖息地指令》第 17 条结构与功能 | 基于典型物种、压力图层或监测数据构建状况指标 |
| 海床**丧失与物理扰动**（D6C1–D6C5） | MSFD；《海洋行动计划》阈值（2 % / 25 %） | 将 EMODnet 人类活动图层和捕捞努力量图层叠加到 `msfd_broad_habitat_types.csv` 上 |
| **非本地物种**（D2） | MSFD D2C1–D2C3 | 对照非本地物种（NIS）名录，在 eDNA 和趋势输出中标记 NIS |
| **兼捕**监测 | 《栖息地指令》第 12(4) 条；MSFD D1C1；2019/1241 附件 XIII；《海洋行动计划》 | 缺少捕捞努力量和观察员数据时不在范围内；SDM 与渔具作业区的重叠仅作背景参考 |
| 第 17 条**分布范围、种群和 FRV**；未来前景时间跨度 | 《栖息地指令》第 17 条；《伯尔尼公约》第 8 号决议 | 报告与约 12 年相兼容的时间跨度（例如仅 2030–2050 年），并将 2100 年作为背景参考；FRV 需要国家层面输入 |
| **鸟类与特别保护区（SPA）**：缺少海鸟海上数据 | 《鸟类指令》第 4、12 条；NRR 第 5(5) 条 | 增加 ESAS 或基于追踪的海鸟分布数据 |
| **OSPAR/HELCOM 生境与 EUNIS 的对照表** | OSPAR T&D 名录、RAP-Benthic；HELCOM B7、红色名录 II（HUB） | 构建 OSPAR→EUNIS 和 HELCOM HUB→EUNIS 对照表 |
| **HELCOM 红色名录 II** 尚未纳入受保护名录 | HELCOM BSAP B7、B22/B23 | 使用 BSEP 205/206 重建名录（bundled-data-sync） |
| **《巴塞罗那公约》COP24** 附件变更 | SPA/BD 议定书 | 待通过的文本可获取后，更新附件 II/III 列 |
| 名录中缺少 **NRR 附件 III** 和**《伯尔尼公约》附录** | NRR 第 5(5) 条；《伯尔尼公约》 | 增加相应法律文书列 |
| 尚未读取 **MPA Europe 生境产品**（海草、海带、maerl 藻床、珊瑚、双壳类床、多毛类礁） | NRR 附件 II 第 1–5 组；《栖息地指令》1120、1170 | 将这六种产品读入生境输出 |
| 参照区域为矩形，而非**官方 MSFD 亚区多边形** | MSFD 报告单元；区域生境所占比例 | 使用官方海洋报告单元 |
| SDM 的 **CC BY-NC** 许可与 **HVD** 的 CC BY 4.0 不一致 | HVD 2023/138；官方第 17 条/MSFD 数据集 | 寻求许可澄清；在 RO-Crate 中保留数据沿袭 |
| 缺少 **Reportnet 3 / NRR 2025/912** 输出格式 | 第 17 条、MSFD、NRR 报告 | 将表格映射到 Reportnet 模式 |
| 未使用 **EUSeaMap 置信度**；缺少未来生境图层 | 所有基于生境的用途 | 增加 EMODnet 置信度图层；为生境多样性增加气候情景 |
| 73 个受保护分类单元没有 SDM；仅有 ESM 的模型无法读取 | 所有基于物种的用途 | 已列于 `assessability_gaps.csv`；扩展读取程序 |
| 试点站点尚无真实 eDNA 调查（合成演示） | MSFD 第 11 条；《栖息地指令》第 11 条 | 在 NL2008001 或 ESZZ16001 开展真实调查 |
| Argo 工作流尚未在 BMD 集群上运行 | DTO/EDITO 采用 | 部署并测试 |

## 6. 未核实事项

以下事项依据的是搜索摘要、背景知识或 2026-12-02 无法打开的页面。它们在研究笔记中被标为未核实，或列于“差距”部分。

1. 第 17 条和第 12 条 2019–2024 年报告的提交日期 2025 年 7 月 31 日（CDR 摘要）。仅“2025 年到期”得到确认。
2. 第 17 条 2019–2024 年指南（2023 年 6 月）：其未来前景时间跨度（约 12 年系根据 2013–2018 年指南推定）、其气候预测相关文本以及 FRV 运算符。
3. 《自然状况》2019–2024 年报告的发布时间：“2026 年末”（欧盟委员会）与 2027 年（BISE）。尚未确认已发布。
4. 压力测试最终报告是否已于 2026 年 12 月 2 日前发布。欧洲议会关于 RSEA 的立场。
5. 《伯尔尼公约》相关事项：格式 T-PVS/PA(2024)14、自愿性海洋报告（PA(2023)06）以及附录内容。
6. MSFD 第 11 条截止日期 2026 年 10 月 15 日及 GD21 指南（Eionet 摘要）。第三周期措施计划的日期。MSFD 第 3、6、8–12、19 和 23 条的文本。
7. 欧盟委员会通知 C/2024/2078 的内容。指令 2017/845。D6C4/D6C5 的欧盟原始措辞以及 2 %/25 % 评估尺度的正式记录。
8. WISE-Marine 2024 年第 8 条视图。EEA《海洋信息》（Marine Messages）和《欧洲海洋状况》（State of Europe's Seas）。
9. NRR 计划草案提交数量（已提交 7 份，缺失 20 份）。第 21(3) 条报告实施法案。EEA NRR 参考门户。
10. SWD(2022) 23 保护区标准。2024 年生物多样性战略评估或中期审查。欧盟严格保护海域所占比例。
11. 《海洋行动计划》路线图的后续行动。《*npj Ocean Sustainability*》（2026）关于 CFP 第 11 条的论文。
12. OceanEye 文件编号。《海洋公约》仪表板的上线。MSFD 修订是否属于《海洋法》的一部分。
13. RED III 第 15c 条文本、2026 年 2 月 21 日的划定截止日期以及自然2000（Natura 2000）排除条款。MSP 第 5、6、8、10 和 14 条的文本。
14. 2026 年卡特加特海峡（Nordvästra Skåne）授权法案。2025/2191 的生效日期。SWD(2026) 120/121 及《2040 愿景》COM(2026) 701 的内容。
15. 2019/1241 和 2022/1614 的合并修订。2026 年第 31 条技术措施报告。
16. COM(2026) 720 的文本及其海洋条款。EUCRA 海洋风险评级。
17. INSPIRE 修订案 2025/0393(COD) 的通过及第 1089/2010 号条例的废止。数字综合法案 COM(2025) 837 及其对高价值数据集的处理。
18. ROD 义务编号及截止日期。Reportnet 3 平台页面。
19. OSPAR：QSR 2023 的日期、T&D 名录修订内容、MPCA 数据库的上线、马卡罗尼西亚修正案是否已生效，以及 Texel-Faial 标准。
20. HELCOM：BSAP 通过日期（2021 年 10 月 20 日）、2023 年以后的当前 MPA 覆盖率以及 HUB 版本。
21. 《巴塞罗那公约》：COP24 通过的物种名称及生效情况、IMAP CI 措辞（IG.22/7），以及地中海 MPA 覆盖率 8.33 %（2020）。
22. 《布加勒斯特公约》：《生物多样性议定书》的生效情况及欧盟观察员地位。
23. CBD：第 7 次国家报告截止日期（2026 年 2 月 28 日）及欧盟提交情况、目标 2 和目标 4 的文本，以及 COP17 决定文本。

## 7. 参考文献

均于 2026-12-02 访问。如 EUR-Lex 阻止自动访问，则先列出经核实的副本，再列出 EUR-Lex 规范链接。

1. 欧盟理事会指令 92/43/EEC（《栖息地指令》），2013 年 7 月 1 日合并版本。https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01992L0043-20130701 （在浏览器中阅读，2026-12-02）
2. 指令 2009/147/EC（《鸟类指令》），2019 年 6 月 26 日合并版本。https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009L0147-20190626 （在浏览器中阅读，2026-12-02）
3. 欧盟理事会文件 6341/26（SWD(2026) 66，欧盟向 CBD 提交的第 7 次国家报告），2026 年 2 月 13 日。https://data.consilium.europa.eu/doc/document/ST-6341-2026-INIT/en/pdf (2026-12-02)
4. JNCC 等，《生境条例》2019–2024 年报告方法，2026 年 1 月。https://data.jncc.gov.uk/data/0305fb6a-9c51-4a9f-a099-f954b1ad3f98/habitats-regulations-reporting-2019-2024-approach.pdf (2026-12-02)
5. Eionet CDR，第 17 条帮助页面 (unverified)。https://cdr.eionet.europa.eu/help/habitats_art17/index_html (2026-12-02)
6. Eionet CDR，第 17 条 2019–2024 年最终指南 (unverified)。https://cdr.eionet.europa.eu/help/habitats_art17/Reporting2025/Final%20Guidelines%20Art.%2017_2019-2024.pdf/ (2026-12-02)
7. BISE，《自然状况》(unverified, HTTP 503)。https://biodiversity.europa.eu/europes-biodiversity/state-of-nature (2026-12-02)
8. 欧盟委员会，《鸟类指令》和《栖息地指令》压力测试。https://green-forum.ec.europa.eu/nature-and-biodiversity/stress-test-birds-and-habitats-directives_en (2026-12-02)
9. 欧盟理事会，2026 年 9 月 30 日新闻稿（RSEA 谈判授权）。https://www.consilium.europa.eu/en/press/press-releases/2026/09/30/simplification-council-agrees-negotiating-stance-to-fast-track-environmental-assessments/ (2026-12-02)
10. 欧洲委员会（Council of Europe），翡翠网络（Emerald Network）晴雨表新闻。https://www.coe.int/en/web/bern-convention/-/launch-of-emerald-network-barometer-and-national-summary-dashboards-of-the-first-reporting-under-resolution-no-8-2012- (2026-12-02)
11. 欧洲委员会（Council of Europe），T-PVS/PA(2024)14 报告格式 (unverified)。https://rm.coe.int/pa14e-2024-reporting-format-final-version-final-version-2769-0143-4122/1680b1f579 (2026-12-02)
12. 欧洲委员会（Council of Europe），T-PVS/PA(2023)06 (unverified)。https://rm.coe.int/pa06e-2023-report-4th-meeting-ad-hoc-working-group-on-reporting/1680ad54a4 (2026-12-02)
13. 指令 2008/56/EC（MSFD），第 5、13、17、20 条（legislation.gov.uk，通过时版本）。https://www.legislation.gov.uk/eudr/2008/56/article/17 ; https://www.legislation.gov.uk/eudr/2008/56/article/13 ; https://www.legislation.gov.uk/eudr/2008/56/article/5 ; https://www.legislation.gov.uk/eudr/2008/56/article/20 ; 规范链接 https://eur-lex.europa.eu/eli/dir/2008/56/oj (2026-12-02)
14. 欧盟委员会决定 (EU) 2017/848，附件（legislation.gov.uk）。https://www.legislation.gov.uk/eudn/2017/848/annex ; 规范链接 https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32017D0848 (2026-12-02)
15. 欧盟委员会，MSFD 的实施。https://environment.ec.europa.eu/topics/marine-and-coastal-environment/implementation-marine-strategy-framework-directive_en (2026-12-02)
16. Eionet，MSFD 第 11 条和第 7 条报告网络研讨会，2026 年 3 月 5 日 (unverified)。https://cdr.eionet.europa.eu/help/msfd/2024/Documents/Webinar_MSFD_Reporting_Arts_11and7_05-03-2026_FINAL.pdf (2026-12-02)
17. 欧盟委员会，海床阈值新闻，2023 年 6 月 8 日。https://environment.ec.europa.eu/news/eu-green-week-first-ever-eu-wide-criteria-seabed-protection-2023-06-08_en (2026-12-02)
18. 欧盟委员会关于阈值的通知 C/2024/2078（仅链接）。https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ:C_202402078 (2026-12-02)
19. 欧盟委员会，MSFD 评估新闻，2025 年 3 月 6 日。https://environment.ec.europa.eu/news/commission-evaluates-sea-protection-and-bathing-water-quality-laws-2025-03-06_en (2026-12-02)
20. 欧盟委员会，MSFD 修订公众咨询新闻，2025 年 12 月 16 日。https://environment.ec.europa.eu/news/commission-launches-consultation-marine-protection-rules-2025-12-16_en (2026-12-02)
21. WISE-Marine，第 8 条 2024 年评估视图 (unverified)。https://water.europa.eu/marine/assessment-module/national-descriptors-assessments/de/bal/d6/art8-2024/@@view-report-data-2024 (2026-12-02)
22. 条例 (EU) 2024/1991（自然恢复），经出版办公室获取的官方公报文本。http://publications.europa.eu/resource/celex/32024R1991 ; 规范链接 https://eur-lex.europa.eu/eli/reg/2024/1991/oj/eng (2026-12-02)
23. 实施条例 (EU) 2025/912（NRR 计划格式）。http://publications.europa.eu/resource/celex/32025R0912 ; 规范链接 https://eur-lex.europa.eu/eli/reg_impl/2025/912/oj/eng (2026-12-02)
24. 欧盟委员会，NRR 计划格式新闻，2025 年 5 月 20 日。https://environment.ec.europa.eu/news/commission-adopts-user-friendly-planning-tool-support-member-states-implementing-nature-restoration-2025-05-20_en (2026-12-02)
25. 欧盟委员会，恢复计划草案新闻，2026 年 9 月 1 日。https://environment.ec.europa.eu/news/eu-countries-submit-draft-plans-restoring-nature-2026-09-01_en (2026-12-02)
26. 欧盟委员会，《自然恢复条例》页面。https://environment.ec.europa.eu/topics/nature-and-biodiversity/nature-restoration-regulation_en (2026-12-02)
27. COM(2020) 380，《欧盟 2030 年生物多样性战略》。http://publications.europa.eu/resource/cellar/a3c806a6-9ab3-11ea-9d2d-01aa75ed71a1.0001.03/DOC_1 ; 规范链接 https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:52020DC0380 (2026-12-02)
28. 欧盟委员会，《2030 年生物多样性战略》页面。https://environment.ec.europa.eu/strategy/biodiversity-strategy-2030_en (2026-12-02)
29. EEA，欧洲海域的海洋保护区（指标）。https://www.eea.europa.eu/en/analysis/indicators/marine-protected-areas-in-europes-seas (2026-12-02)
30. COM(2023) 102，《欧盟行动计划：保护和恢复海洋生态系统》。https://oceans-and-fisheries.ec.europa.eu/system/files/2023-02/COM-2023-102_en.pdf (2026-12-02)
31. 欧盟委员会，《欧洲海洋公约》页面。https://oceans-and-fisheries.ec.europa.eu/european-ocean-pact_en (2026-12-02)
32. 欧洲议会立法列车，《欧洲海洋法》（2026 年 11 月 20 日更新）。https://www.europarl.europa.eu/legislative-train/theme-sustaining-our-quality-of-life-food-security-water-and-nature/file-ocean-act (2026-12-02)
33. 指令 2014/89/EU（MSP），第 15 条（legislation.gov.uk）。https://www.legislation.gov.uk/eudr/2014/89/article/15 ; 规范链接 https://eur-lex.europa.eu/eli/dir/2014/89/oj (2026-12-02)
34. COM(2026) 174，第二份 MSP 实施报告，2026 年 4 月 29 日。https://www.cdep.ro/afaceri_europene/CE/2026/COM_2026_174_1_EN_ACT_part1_v4.pdf (2026-12-02)
35. 欧盟理事会建议 (EU) 2024/1343 (unverified; 获取内容为空)。https://eur-lex.europa.eu/eli/reco/2024/1343/oj/eng (2026-12-02)
36. 条例 (EU) No 1380/2013（CFP）。http://publications.europa.eu/resource/celex/32013R1380 ; 规范链接 https://eur-lex.europa.eu/eli/reg/2013/1380/oj/eng (2026-12-02)
37. 授权条例 (EU) 2023/340。http://publications.europa.eu/resource/celex/32023R0340 ; 规范链接 https://eur-lex.europa.eu/eli/reg_del/2023/340/oj/eng (2026-12-02)
38. 欧盟理事会文件 ST 12186/25（草案 C(2025) 4706，多格浅滩和卡特加特海峡）。https://data.consilium.europa.eu/doc/document/ST-12186-2025-INIT/en/pdf (2026-12-02)
39. 授权条例 (EU) 2025/2191，官方公报镜像（BOE）。https://www.boe.es/doue/2025/2191/L00001-00008.pdf ; ELI http://data.europa.eu/eli/reg_del/2025/2191/oj (2026-12-02)
40. 条例 (EU) 2019/1241（技术措施）。http://publications.europa.eu/resource/celex/32019R1241 (2026-12-02)
41. 条例 (EU) 2016/2336（深海）。http://publications.europa.eu/resource/celex/32016R2336 (2026-12-02)
42. 实施条例 (EU) 2022/1614（脆弱海洋生态系统（VME）区域）。http://publications.europa.eu/resource/celex/32022R1614 ; 规范链接 https://eur-lex.europa.eu/eli/reg_impl/2022/1614/oj/eng (2026-12-02)
43. COM(2021) 82，《欧盟适应战略》。http://publications.europa.eu/resource/celex/52021DC0082 (2026-12-02)
44. 条例 (EU) 2021/1119（《欧洲气候法》）。http://publications.europa.eu/resource/celex/32021R1119 (2026-12-02)
45. EEA，欧洲气候风险评估（EUCRA）。https://www.eea.europa.eu/en/analysis/publications/european-climate-risk-assessment (2026-12-02)
46. 欧洲议会立法列车，欧洲气候韧性框架。https://www.europarl.europa.eu/legislative-train/theme-a-new-plan-for-europe-s-sustainable-prosperity-and-competitiveness/file-european-framework-for-climate-resilience-(1) (2026-12-02)
47. 指令 2007/2/EC（INSPIRE）。http://publications.europa.eu/resource/celex/32007L0002 (2026-12-02)
48. 欧洲议会 OEIL，2025/0393(COD) 摘要。https://oeil.europarl.europa.eu/oeil/en/document-summary?id=1878164 (2026-12-02)
49. 实施条例 (EU) 2023/138（高价值数据集）。http://publications.europa.eu/resource/celex/32023R0138 ; 规范链接 https://eur-lex.europa.eu/eli/reg_impl/2023/138/oj/eng (2026-12-02)
50. 条例 (EU) 2019/1010（报告义务协调）。http://publications.europa.eu/resource/celex/32019R1010 (2026-12-02)
51. 条例 (EU) 2021/1139（EMFAF）。http://publications.europa.eu/resource/celex/32021R1139 (2026-12-02)
52. 条例 (EU) 2021/696（太空计划）。http://publications.europa.eu/resource/celex/32021R0696 (2026-12-02)
53. EMODnet，EMODnet 与欧洲数字孪生海洋（EDITO）。https://emodnet.ec.europa.eu/en/partnership/emodnet-european-digital-twin-ocean-edito (2026-12-02)
54. OSPAR，NEAES 2030。https://www.ospar.org/convention/strategy (2026-12-02)
55. OSPAR，2025 年 MPA 状况。https://oap.ospar.org/en/versions/3771-en-1-0-0-mpa-status-2025/ (2026-12-02)
56. OSPAR，2026 年委员会会议新闻稿，2026 年 6 月 25 日。https://www.ospar.org/news/osparcommission2026 (2026-12-02)
57. OSPAR，既有成果（协议）。https://www.ospar.org/convention/agreements (2026-12-02)
58. HELCOM，《波罗的海行动计划》。https://helcom.fi/baltic-sea-action-plan/ (2026-12-02)
59. HELCOM，《2023 年波罗的海状况》，保护与恢复章节。https://stateofthebalticsea.helcom.fi/wp-content/uploads/2023/11/Protection-and-restoration-chapter.pdf (2026-12-02)
60. HELCOM，红色名录 II 物种（BSEP 205）。https://helcom.fi/wp-content/uploads/2025/06/Red-List-II-species-2025.pdf (2026-12-02)
61. HELCOM，红色名录 II 生境与生物群落（BSEP 206）。https://helcom.fi/wp-content/uploads/2025/06/Red-List-II-habitats-and-biotopes-2025.pdf (2026-12-02)
62. HELCOM，综合评估。https://helcom.fi/baltic-sea-trends/holistic-assessments/ (2026-12-02)
63. 欧盟理事会文件 ST 14612/25（COM(2025) 656，欧盟在《巴塞罗那公约》COP24 上的立场）。https://data.consilium.europa.eu/doc/document/ST-14612-2025-INIT/en/pdf (2026-12-02)
64. UNEP/MAP，COP24 新闻，2025 年 12 月 8 日。https://www.unep.org/unepmap/news/news/cop24-reaffirms-mediterranean-commitment-environmental-protection-and-sustainable (2026-12-02)
65. UNEP/MAP，决定 IG.24/7（生境参考名录）。https://www.rac-spa.org/sites/default/files/doc_cop/cop21/decision_24_7_eng.pdf (2026-12-02)
66. UNEP，《2023 年地中海质量状况报告》。https://wedocs.unep.org/20.500.11822/46733 (2026-12-02)
67. UNEP，《布加勒斯特公约》。https://www.unep.org/en/bucharest-convention (2026-12-02)
68. CBD，GBF 目标 3。https://www.cbd.int/gbf/targets/3 (2026-12-02)
69. CBD，国家概况：欧盟。https://www.cbd.int/countries/profile?country=eur (2026-12-02)
70. Carbon Brief，COP17 主要成果（二手来源）。https://www.carbonbrief.org/cop17-key-outcomes-agreed-at-the-un-biodiversity-conference-in-yerevan (2026-12-02)

## 缩略语

本文件使用的缩略语和首字母缩写，按字母顺序排列。

| 缩略语 | 含义 |
|---|---|
| BAT | 生物多样性分析工具 |
| BD | 鸟类指令 2009/147/EC；在“SPA/BD 议定书”中指生物多样性 |
| BISE | 欧洲生物多样性信息系统 |
| BMD | Biodiversity Meets Data（BMD）项目 |
| BSAP | 波罗的海行动计划（HELCOM） |
| BSEP | 波罗的海环境论文集（HELCOM 系列出版物） |
| CBD | 《生物多样性公约》 |
| CC BY | 知识共享署名许可协议 |
| CDR | 中央数据存储库（Eionet） |
| CELEX | EUR-Lex 使用的文件编号 |
| CFP | 共同渔业政策，条例（EU）第 1380/2013 号 |
| CI | 共同指标（巴塞罗那公约 IMAP） |
| COG | 云优化 GeoTIFF |
| COM | 欧盟委员会文件（通讯或提案） |
| COP | 缔约方大会 |
| CSV | 逗号分隔值（表格文件） |
| D1C1, D1C4, … | MSFD 描述符与标准代码（例如 D1C4：描述符 1，标准 4） |
| DCAT-AP | 欧洲数据门户 DCAT 应用规范 |
| DG | 欧盟委员会总司 |
| DTO | 海洋数字孪生 |
| EC | 欧盟委员会；在法案编号中指欧洲共同体 |
| EcAp | 生态系统方法（巴塞罗那公约） |
| EDITO | 欧洲海洋数字孪生平台 |
| EEA | 欧洲环境署 |
| EEC | 欧洲经济共同体 |
| Eionet | 欧洲环境信息与观测网络 |
| ELI | 欧洲立法标识符 |
| EMFAF | 欧洲海事、渔业和水产养殖基金 |
| EMODnet | 欧洲海洋观测与数据网络 |
| EP | 欧洲议会 |
| ESAS | 欧洲海上海鸟数据库 |
| EU | 欧盟 |
| EUCRA | 欧洲气候风险评估 |
| EUNIS | 欧洲自然信息系统（栖息地分类） |
| FCS | 有利保护状况 |
| FRA | 有利参考面积 |
| FRV | 有利参考值 |
| GBF | 昆明-蒙特利尔全球生物多样性框架 |
| GES | 良好环境状况（MSFD） |
| HD | 栖息地指令 92/43/EEC |
| HELCOM | 波罗的海海洋环境保护委员会（赫尔辛基委员会） |
| HOLAS | HELCOM 综合评估 |
| HUB | HELCOM 水下生境与栖息地分类 |
| HVD | 高价值数据集，实施条例（EU）2023/138 |
| IA | 中期评估（OSPAR） |
| IG | 巴塞罗那公约会议决定编号前缀（例如决定 IG.27/6） |
| IMAP | 综合监测与评估计划（巴塞罗那公约） |
| INSPIRE | 欧洲共同体空间信息基础设施，指令 2007/2/EC |
| IROPI | 压倒性公共利益的紧迫理由 |
| JNCC | 联合自然保护委员会（英国） |
| JR | 联合建议（CFP） |
| MAP | 地中海行动计划（UNEP/MAP） |
| MPA | 海洋保护区 |
| MSFD | 海洋战略框架指令 2008/56/EC |
| MSP | 海洋空间规划，指令 2014/89/EU |
| NBSAP | 国家生物多样性战略与行动计划 |
| NEAES | 东北大西洋环境战略（OSPAR） |
| NIS | 非本地物种 |
| NRR | 自然恢复条例（EU）2024/1991 |
| OBIS | 海洋生物多样性信息系统 |
| OECM | 其他有效的基于区域的保护措施 |
| OEIL | 欧洲议会立法观察站 |
| OJ | 《欧盟官方公报》 |
| OSPAR | 《保护东北大西洋海洋环境公约》 |
| PoM | 措施方案（MSFD） |
| QSR | 质量状况报告（OSPAR；MED QSR 指地中海） |
| RED III | 经指令（EU）2023/2413 修订的可再生能源指令 |
| RO-Crate | 研究对象包（打包与元数据标准） |
| ROD | 报告义务数据库（EEA） |
| RSC | 区域海洋公约 |
| SAC | 特别保护区（栖息地指令） |
| SAP | 战略行动计划（布加勒斯特公约） |
| SCI | 共同体重要地点（栖息地指令） |
| SDM | 物种分布模型 |
| SEA | 战略环境评估 |
| SPA | 特别保护区域（鸟类指令）；在“SPA/BD 议定书”中指特别保护区 |
| SSP | 共享社会经济路径（气候情景） |
| ST | 欧盟理事会文件编号前缀 |
| STECF | 渔业科学、技术和经济委员会 |
| SWD | 欧盟委员会工作人员工作文件 |
| T-PVS | 伯尔尼公约常设委员会文件编号前缀 |
| UNEP | 联合国环境规划署 |
| VME | 脆弱海洋生态系统 |
| WISE-Marine | 欧洲水信息系统海洋部分 |
