# 史佳祺个人学术网站 | Jiaqi Shi Academic Website

**V5.4 · 内容维护与部署手册**

适用于 V5.3 的 `scripts/build.py` 与 V5.4 的 `assets/style.css`。网站通过 Quarto + GitHub Pages 生成，无须本地服务器、数据库、简历工具或额外后台程序。GitHub 仓库中的 `data/` 即维护入口，公开网页不包含 GitHub 编辑链接。

## 1. 日常操作快捷入口

| 操作 | 地址 |
|---|---|
| 中文主页 | <https://tju-shijiaqi.github.io/Jiaqi-SHI.github.io/zh/> |
| 英文主页 | <https://tju-shijiaqi.github.io/Jiaqi-SHI.github.io/en/> |
| 仓库 | <https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io> |
| 数据目录 | <https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/tree/main/data> |
| 上传照片及附件 | <https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/upload/main/assets> |
| 部署记录 | <https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/actions> |
| Pages 设置 | <https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/settings/pages> |

日常维护流程：进入数据目录 → 选择文件 → 点击铅笔（Edit this file） → 修改 YAML → Commit changes → 提交至 main → 查看 Actions 最新一次运行 → build 与 deploy 都成功后刷新网站（Windows: Ctrl+F5）。编辑但未提交不会更新网页。失败后旧网站通常仍可访问。不要反复运行旧失败提交，应提交修正后的新版本或从 main 手动 Run workflow。

## 2. 网站结构及文件映射

导航固定：主页 / 个人经历 / 学术成果 / 荣誉奖励 / EN（英文页对应中文切换）。首页无右侧目录；其他页面有右侧目录。各二级标题固定显示，即使内容为空。页脚显示构建时的北京时间日期。

| 文件 | 用途 | 显示位置 |
|---|---|---|
| [profile.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/profile.yml) | 姓名、身份、单位、照片、邮箱、简介、学者链接 | 主页；学术成果的学者链接 |
| [news.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/news.yml) | 手工录入的近期动态 | 主页 |
| [education.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/education.yml) | 教育经历 | 主页、个人经历 |
| [experience.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/experience.yml) | 科研与工作经历 | 个人经历 |
| [services.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/services.yml) | 学术服务与兼职 | 个人经历、主页 |
| [research.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/research.yml) | 研究方向 | 学术成果 |
| [publication_categories.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/publication_categories.yml) | 期刊论文分类和排列顺序 | 学术成果 |
| [publications.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/publications.yml) | 期刊、会议、发明专利、开源数据 | 学术成果；部分自动进入近期动态 |
| [projects.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/projects.yml) | 科研项目，不分子类 | 学术成果 |
| [honors.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/honors.yml) | 荣誉称号、奖学金 | 荣誉奖励、主页 |
| [competitions.yml](https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io/edit/main/data/competitions.yml) | 学科竞赛 | 荣誉奖励、主页 |

旧版 `activities.yml`、`conferences.yml`、`resources.yml`、`skills.yml` 不被现行构建程序读取，可保留或删除（请先备份历史数据）。会议论文及开源数据统一录入 publications.yml。原科学研究页面自动跳转到学术成果。

## 3. YAML 基本规则（所有文件通用）

- `profile.yml` 是一个映射，其余 10 个有效数据文件均为列表。空列表用 `[]`；首次添加时删去 `[]`，改为以 `-` 开头的记录。
- 每层使用两个空格缩进，禁止 Tab。相同层级字段对齐。
- 日期统一为引号包裹的 `'2026.09'` 或 `'2026'`，在读/在职结束日期用 `'Present'`（中文显示“至今”）。建议月份补零，排序基于字符串而非日期解析。
- 包含冒号、井号等符号的文本最好用引号；多段简介可用 `|` 块文本。布尔值写 `true` 或 `false`，不要加引号。
- `zh` 和 `en` 分别填写中英文。构建器不会自动翻译，缺失某一语言时会回退到另一语言。`title` 至少应有一个非空语言版本。
- 可选内容用 `''` 或省略（不要填写虚构的 DOI、邮箱或网址）。链接需为完整 HTTP(S) 地址；照片必须是 assets/ 下存在的本地文件，PDF、代码或数据链接可使用真实的 assets/ 或 papers/ 相对路径。
- 下文示例中的名称、日期、单位和编号均是演示字段，除已知身份信息外不是个人真实履历。不要不加修改地提交占位记录。
- 只有公开信息可以写入仓库。`visibility: private` 会使构建失败，而且公开仓库的提交历史仍可能包含已删除数据。不要提交私人电话、身份证、未公开论文或保密项目。

## 4. 个人资料 profile.yml

建议在现有文件上修改，不需要覆盖全文件。字段完整示例：

```yaml
name:
  zh: 史佳祺
  en: Jiaqi Shi
position:
  zh: 博士候选人
  en: Ph.D. Candidate
institution:
  zh: 同济大学
  en: Tongji University
institution_url: 'https://www.tongji.edu.cn/'
email: ''
photo: 'assets/profile.png.png'
scholar: ''
orcid: ''
researchgate: ''
github: ''
repository: TJU-shijiaqi/Jiaqi-SHI.github.io
bio:
  zh: |
    我是史佳祺，[同济大学](https://www.tongji.edu.cn/)建筑工程系博士候选人。

    在这里填写中文研究兴趣。
  en: |
    I am Jiaqi Shi, a Ph.D. candidate at [Tongji University](https://www.tongji.edu.cn/).

    Write the English research interests here.
```

| 字段 | 说明 |
|---|---|
| name | 照片下加粗姓名；同时用于站点标题 |
| position | 个人身份，不影响教育经历中的学位表述 |
| institution / institution_url | 所属学校及官方网站 |
| email | 填邮箱本身，不加 `mailto:`，程序自动生成邮件链接 |
| photo | 仓库内照片的真实相对路径；文件名大小写、扩展名必须完全一致 |
| scholar / orcid / researchgate | 完整个人学术主页网址，留空时保留标签而不生成链接 |
| bio | 简介支持 Markdown 链接及多段文字 |
| repository | 仓库名，不要改动，Actions 也会使用环境变量 |
| github | 旧版兼容字段，留空即可，网页不展示 |

### 4.1 免冠照上传、尺寸与清晰度

1. 保留原始 PNG（当前提供的图片属性为 1086×1448，3:4），不要从微信预览、截图或低分辨率缩略图另存。
2. 在 GitHub 的 `assets/` 中上传原始文件，查看实际文件名。Windows 可能隐藏扩展名，导致 `profile.png.png`；此名称可以继续使用，不必重命名，但 YAML 必须与之完全一致。
3. 若照片名为 `profile.png.png`，写 `photo: 'assets/profile.png.png'`；若实际是 `profile.png`，写对应路径。禁止 D 盘路径、反斜杠和绝对路径。暂不放照片则设 `photo: ''`。
4. V5.4 桌面显示上限为 240 CSS px，原图为 3:4 时约为 240×320；窄屏自适应（手机约 180×240）。图片高度自动计算，不裁切、不拉伸，不加滤镜。原图不是 3:4 时仍按照真实比例显示。
5. 构建程序原样复制 assets 文件，不进行重采样或压缩。1086×1448 在 240×320 的显示尺寸下，设备像素比 3 仍有足够采样像素。网页显示尺寸不是原文件分辨率。若源照片本身失焦，增加显示尺寸无法恢复其细节。
6. 在桌面浏览器右键照片 → 在新标签页打开图片，检查原图是否清晰；F12 → Console 可输入下列代码检查照片实际尺寸。中文、英文页面各有一份资源。

```javascript
const p = document.querySelector('.profile-photo');
console.log({original: [p.naturalWidth, p.naturalHeight],
             displayed: [p.clientWidth, p.clientHeight],
             dpr: window.devicePixelRatio, url: p.currentSrc});
```

若原始尺寸小于 1086×1448，检查是否上传了不同文件或访问旧缓存。若原图清晰但页面偏模糊，检查浏览器缩放是否为 100%，并 Ctrl+F5。若仍模糊，请比对 GitHub 上传原图与公开网站图像。原始照片是公开可下载资源。

## 5. 个人经历

### 5.1 education.yml — 教育经历

```yaml
- start: ''
  end: 'Present'
  title:
    zh: 同济大学
    en: Tongji University
  detail:
    zh: '土木工程学院，建筑工程系，结构工程，博士研究生（在读）'
    en: 'College of Civil Engineering, Department of Building Engineering, Ph.D. student in Structural Engineering'
- start: ''
  end: ''
  title:
    zh: 重庆大学
    en: Chongqing University
  detail:
    zh: '土木工程学院，土木工程，工学学士'
    en: 'School of Civil Engineering, B.Eng. in Civil Engineering'
```

填入真实起止年月；GPA、排名、导师等可附于 `detail`。教育经历在两处完整同步显示，按 start/date/year 倒序。教育记录使用“博士研究生 / Ph.D. student”，首页身份仍为“博士候选人 / Ph.D. Candidate”。未来实际开始联合培养后，在列表中增加学校记录。

### 5.2 experience.yml — 科研与工作经历

```yaml
- start: '2026.01'
  end: 'Present'
  title:
    zh: 科研或工作单位名称
    en: Research or Employment Institution
  detail:
    zh: 真实岗位、职责或研究工作
    en: Actual Position and Responsibilities
```

适用于科研助理、实习、访问、任职等。与学术成果的科研项目区分，避免重复。如果没有记录，保留 `[]`。

### 5.3 services.yml — 学术服务与兼职

```yaml
- start: '2026.01'
  end: 'Present'
  title:
    zh: 期刊或学术组织名称
    en: Journal or Academic Organization Name
  detail:
    zh: 审稿人
    en: Reviewer
  featured: true
```

真实开展服务后再录入。`featured: false` 仅在个人经历显示；true 或省略字段时，可进入主页的学术服务（最多 8 条）。日期也可用 `date: '2026'` 替代起止时间。

## 6. 学术成果

固定六个栏目：研究方向、期刊论文、会议论文、科研项目、发明专利、开源数据。没有项目子分类、没有会议论文子分类。

### 6.1 research.yml — 研究方向

```yaml
- title:
    zh: 钢材力学性能与智能本构建模
    en: Mechanical Properties and Intelligent Constitutive Modeling of Structural Steels
- title:
    zh: 钢结构多层级协同智能计算
    en: Multilevel Intelligent Computing of Steel Structures
```

可增删、重命名及调整顺序，按文件顺序展示。可选 `detail` 补充一句研究内容。它和论文分类是独立维护的文件。

### 6.2 publication_categories.yml — 期刊论文分类

```yaml
- id: materials
  title:
    zh: 钢材力学性能与本构建模
    en: Mechanical Properties and Constitutive Modeling of Structural Steels
- id: components
  title:
    zh: 构件非线性行为与滞回建模
    en: Nonlinear Component Behavior and Hysteretic Modeling
- id: structures
  title:
    zh: 钢结构抗震与智能计算
    en: Seismic Behavior and Intelligent Computing of Steel Structures
```

`id` 是唯一标识，论文的 `category` 必须与某个 id 一致。只修改分类的 title 不必修改论文；修改 id、删除分类时须同步调整所有归属论文，否则构建失败。展示顺序随文件顺序。不要新增“其他研究”；旧 other 类别如果仍存在，程序不显示其标题，但保留其论文条目。

### 6.3 publications.yml — 期刊论文

以下是单条示例（请以真实论文替换，不覆盖已有记录）：

```yaml
- id: example2026journal
  type: journal
  category: materials
  year: 2026
  publication_date: '2026.04'
  title:
    zh: Paper Title
    en: Paper Title
  authors:
    zh: ['Shi, J.', 'Wang, W.']
    en: ['Shi, J.', 'Wang, W.']
  self_index: 0
  venue:
    zh: Journal Name
    en: Journal Name
  volume: ''
  pages: ''
  doi: ''
  status: published
  language: en
  pdf: ''
  code: ''
  data: ''
  news: true
```

| 字段 | 填写方式 |
|---|---|
| id | 唯一字符串，不可与其他成果重复 |
| type | journal 表示期刊论文 |
| category | 对应 publication_categories.yml 中的 id |
| year | 四位数字年份，必填 |
| publication_date | 可选，供自动近期动态使用，例 `'2026.04'`；成果列表本身按 date/start/year 倒序 |
| title / authors / venue | 题名、按真实顺序排列的作者列表、期刊名称；英文论文可在中英文页保留原始引文 |
| self_index | 本人作者位置，从 0 开始；第一作者=0、第二作者=1、第三作者=2；-1 不突出姓名 |
| volume / pages | 卷期与页码或文章号，例如 `'42(2)'`、`'69–82'` |
| doi | 由本人核实填写；纯 DOI 或 https://doi.org/ 完整链接均可，未填写不显示 DOI 链接 |
| status | `published` 已发表、`accepted` 已录用；未公开投稿不应录入 |
| language | 原文语言 `en` 或 `zh`，中文论文英文页自动附 (in Chinese) |
| pdf / code / data / url | 可选公开链接；PDF 可放在 papers/ 中，确认有公开权限 |
| news | true 或省略时，已发表/录用论文自动进入近期动态；false 时关闭该论文动态 |
| detail | 可选补充信息，如真实共同第一作者或获奖说明 |

同一篇论文只录入一次，中英文网页共享记录。本人姓名自动加粗。不自动抓取 DOI 元数据或翻译，所有引文由本人维护。

### 6.4 会议论文

仍录入 `publications.yml`，追加以下结构，不需要 `category`：

```yaml
- id: example2026conference
  type: conference
  year: 2026
  title:
    zh: Conference Paper Title
    en: Conference Paper Title
  authors:
    zh: ['Shi, J.', 'Wang, W.']
    en: ['Shi, J.', 'Wang, W.']
  self_index: 0
  venue:
    zh: 会议或论文集名称
    en: Conference or Proceedings Name
  status: published
  language: en
  doi: ''
  pdf: ''
  news: false
```

所有会议论文统一列表，不分研究方向。仅填实际发表或录用的会议论文，不将普通参会经历作为论文。

### 6.5 projects.yml — 科研项目

```yaml
- start: '2024.01'
  end: '2027.12'
  title:
    zh: 科研项目正式名称
    en: Official Research Project Title
  agency:
    zh: 资助机构或委托单位
    en: Funding Agency or Client
  number: ''
  role:
    zh: 参与
    en: Participant
  contribution:
    zh: 实际承担的工作（可选）
    en: Actual Contribution (optional)
```

项目统一编号、按起始时间等倒序，不需要 type。旧 type 字段可保留，现版不用于分类。`agency`、`number`、`role`、`detail`、`contribution` 均可按实际信息填写。导师主持的项目应按本人真实身份标注“参与”，不是“主持”。

### 6.6 发明专利

追加到 `publications.yml`（不需要论文分类）：

```yaml
- id: example2026patent
  type: patent
  year: 2026
  title:
    zh: 发明专利名称
    en: Invention Patent Title
  authors:
    zh: ['史佳祺']
    en: ['Shi, J.']
  self_index: 0
  number: ''
  status: awarded
  url: ''
  detail:
    zh: 授权国家及其他必要说明
    en: Granting Country and Other Details
```

`status: awarded` 为已授权，`applied` 为已申请（仅公开申请可填写）。按实际发明人顺序、专利号和授权情况记录。

### 6.7 开源数据

追加到 `publications.yml`：

```yaml
- id: example2026dataset
  type: resource
  year: 2026
  title:
    zh: 科研数据集名称
    en: Research Dataset Title
  authors:
    zh: ['史佳祺']
    en: ['Shi, J.']
  self_index: 0
  status: released
  doi: ''
  data: ''
  url: ''
  detail:
    zh: 数据集范围、版本及说明
    en: Dataset Scope, Version and Description
```

填入真实公开数据地址、数据 DOI 和版本。旧 `preprint`、`software` 类型仍可被校验，但不在 V5.4 学术成果页面展示；没有必要新建这些类型。若数据还未公开，先不录入。

## 7. 荣誉奖励

### 7.1 honors.yml — 荣誉称号、奖学金

```yaml
- date: '2026'
  type: title
  title:
    zh: 荣誉称号正式名称
    en: Official Honor Title
  agency:
    zh: 授予单位
    en: Awarding Institution
  featured: true
  news: false
- date: '2025'
  type: scholarship
  title:
    zh: 奖学金正式名称
    en: Official Scholarship Name
  agency:
    zh: 授予单位
    en: Awarding Institution
  featured: true
  news: false
```

`type` 只能为 `title` 或 `scholarship`。`featured: true` 可进入主页精选荣誉，`news: true` 自动进入近期动态；两者独立。可选 `rank`、`detail` 补充排名、阶段及级别。每个栏目按日期倒序。

### 7.2 competitions.yml — 学科竞赛

```yaml
- date: '2025'
  level: national
  title:
    zh: 竞赛名称及奖项等级
    en: Competition Name and Award Level
  agency:
    zh: 主办或授予单位
    en: Organizer or Awarding Institution
  rank:
    zh: 本人排名（如适用）
    en: Personal Ranking (if applicable)
  featured: true
  news: false
```

`level` 必填，允许 `national`（国家级）、`provincial`（省部级）、`university`（校级）、`other`（其他竞赛）。依级别分组，仅有记录的级别标题出现。主页荣誉与竞赛合计最多显示 8 条，全部在荣誉奖励页展示。

## 8. news.yml — 近期动态

```yaml
- date: '2026.12'
  title:
    zh: 实际学术动态
    en: Actual Academic News
- date: '2026.04'
  title:
    zh: 某篇论文正式发表
    en: A paper has been published
  publication: example2026journal
```

第二条的 publication 必须指向现存论文 id；存在 DOI 时标题链接至该 DOI。同一论文有手工动态时，自动动态不再重复生成。近期动态最多展示 8 条，合并手工记录、符合条件的论文和 `news: true` 的荣誉竞赛，按日期倒序。没有手工动态可留 `[]`。

## 9. 附件、DOI、链接的管理

- 照片：`assets/`；论文 PDF 等可公开附件：`papers/` 或 `assets/`。
- GitHub 上传附件后确认实际路径，再更新 YAML。例如 `pdf: 'papers/example.pdf'`。
- DOI 由本人录入，例如 `doi: '10.xxxx/实际编号'`（此处仅说明形式，不可直接提交示例）。
- 未建立的学者账号应留空，网页标签仍在；不应填写他人学者账号。
- 仓库公开时，源文件和历史记录均可被查看。没有仓库写权限的访问者不能直接修改 main；公开页面不提供编辑链接。仅将允许传播的论文版本与数据上传。

## 10. 维护程序与版本更新

```text
Jiaqi-SHI.github.io/
├── .github/workflows/publish.yml
├── assets/style.css
├── assets/个人照片.png
├── data/                 # 11 个有效 YAML 文件
├── papers/               # 可选公开附件
├── scripts/build.py
├── requirements.txt
└── README.md
```

- V5.4 相对 V5.3 仅替换 `assets/style.css` 和根目录 `README.md`。已安装 V5.3 的用户无需修改 build.py；如果尚未安装 V5.3，应先采用 V5.3 的 build.py（其 HTML 图片避免生成重复图注）。
- 不要覆盖 data/ 或原始照片。无需重新创建仓库、改域名或修改 Pages 设置。README 不作为公开学术网站页面生成；它是公开仓库中的维护说明。
- `scripts/build.py` 校验数据、生成两种语言的 Quarto 源文件，再渲染到 `_site/`。`_work/` 和 `_site/` 是自动生成文件，不需要手工上传或编辑。
- Actions 在 main 分支 push 后触发，安装 Python 3.11、PyYAML 和 Quarto，构建、上传 Pages artifact、发布。网页不实时读取 YAML，必须成功完成构建。
- Pages 初次设置：Settings → Pages → Build and deployment → Source 选择 GitHub Actions。工作流须在根目录 `.github/workflows/publish.yml`。
- 如需本地测试，安装 Python 3 与 Quarto CLI，在工程根目录运行：

```bash
python -m pip install -r requirements.txt
python scripts/build.py --prepare-only
python scripts/build.py
```

第一条安装依赖，第二条仅校验并生成 8 个页面源文件，第三条执行完整 Quarto 构建。可进入 `_site/` 用 `python -m http.server 8000` 本地预览。不要把生成目录提交到仓库。

## 11. 常见部署错误

| 日志或现象 | 原因与修复 |
|---|---|
| requirements.txt not found | 工程误传进子目录。确保 requirements.txt、data、scripts 位于仓库根目录，非额外嵌套文件夹 |
| Expected http(s) link: D:\\... | 照片填写了本地 Windows 路径；上传照片到 assets 后写相对路径 |
| Invalid local link: assets/profile.png | 检查文件是否存在、是否双扩展名 profile.png.png、大小写是否一致 |
| Photo must be in assets/ | 照片字段只能指向 assets/ 中真实文件，不能写外部图片 URL |
| YAML ScannerError / ParserError | 检查日志文件及行号，核对冒号、引号、列表符号和空格缩进 |
| ...yml must be a list | 空列表应为 []，其余记录以 - 开头，不要把列表误写成映射 |
| Missing title | 每条记录必须有非空 title，建议提供双语 |
| Unknown category | 论文 category 与分类 id 不一致，先核对分类表 |
| Missing/duplicate publication id | 为每项成果提供唯一 id |
| Invalid publication year / Invalid authors / Invalid self_index | 年份四位数字；期刊/会议作者列表非空；本人索引在 -1 到最后作者位置间 |
| Invalid DOI | DOI 不符合 10.注册号/后缀 格式；未核实可留空 |
| Unknown news publication | news.yml 的 publication 引用了不存在的论文 id |
| Invalid category in honors / competitions | honors.type 只允许 title/scholarship，competitions.level 只允许 national/provincial/university/other |
| Private records must stay outside ... | 不要将私人信息放入公开仓库 |
| 修改后仍看到旧内容 | 核查是否已提交 main、最新 Actions 是否成功、是否访问正确网址；Ctrl+F5 |
| Actions 只有 Add files via upload | 这是提交标题，不一定是错误；打开记录查看 build/deploy 是否完成 |
| 重跑后还是旧报错 | Re-run jobs 会使用原提交，修复后请查看新提交触发的运行或手动从 main 启动 |
| URL 带 utm_source=chatgpt.com | 访问来源参数，直接使用不带查询参数的正式网站地址即可 |

遇到其他问题：进入最新 Actions → 点失败的 build 或 deploy → 展开第一个红色步骤 → 查看从报错起始到最后的异常文本。先解决第一处错误，不要反复重装整个网站。

## 12. 推荐维护顺序

1. profile.yml：个人身份、简介、照片、邮箱及学者主页。
2. education.yml、experience.yml、services.yml：个人经历。
3. research.yml、publication_categories.yml、publications.yml、projects.yml：学术成果。
4. honors.yml、competitions.yml：荣誉奖励。
5. news.yml：补充无法自动生成的近期动态。

每次完成一组修改后确认部署成功。维护数据无需修改布局代码；只有需要变更版式或栏目时才更新程序。保留 GitHub 提交历史，便于恢复误操作。
