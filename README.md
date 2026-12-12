# 史佳祺 | Jiaqi Shi — 个人学术网站

Quarto + GitHub Pages。中文、英文五个页面：主页、科学研究、学术成果、荣誉奖励、个人经历。无后台、无简历界面或简历生成。公开仓库只应保存允许公开的资料。

仓库：https://github.com/TJU-shijiaqi/Jiaqi-SHI.github.io

预期网站：https://tju-shijiaqi.github.io/Jiaqi-SHI.github.io/

## 1. 更新已有 GitHub 仓库（不需要改名）

1. 解压新版 ZIP 到新文件夹。进入解压目录，**选中目录里面的 `assets`、`data`、`scripts`、`README.md`、`requirements.txt` 等，而不是外层文件夹**。在 GitHub 仓库 Code → Add file → Upload files 中拖入这些内容，提交至 main；同名文件使用新版。保留其他已确认的个人资料前请先备份，如已经自行修改 YAML 或上传照片，应将其合并到新版数据中。旧的嵌套工程目录可另行删除；旧数据文件不会被新构建脚本读取。
2. 将仓库根目录 `.github/workflows/publish.yml` 的内容完整替换为新版 ZIP 内的同名文件（浏览器上传可能遗漏隐藏文件夹）。新版工作流在根目录执行，不应包含 `working-directory: Jiaqi_Quarto_GitHub_Pages`，也不再安装 LibreOffice 或 Word/PDF 依赖。
3. Settings → Pages → Source 选 GitHub Actions。进入 Actions 检查最新运行；必要时选择 Build and publish academic website → Run workflow → main。两项 build/deploy 均成功才代表已上线。
4. 网页地址是上述项目网站 URL，保留仓库大小写。以后编辑数据并 Commit changes，自动重新生成全部中英文页面并发布；构建失败时查看日志，前一次成功发布的版本通常保留。

也可使用 GitHub Desktop 克隆仓库、将解压后的内容复制到仓库根目录，检查 Changes 后 Commit to main → Push origin（包含隐藏的 `.github` 工作流）。

## 2. 编辑入口

各网页底部“编辑内容”链接直达对应 GitHub YAML。源文件的唯一编辑入口是 `data/`；`_work/` 是临时生成的 Quarto 项目，`_site/` 是发布产物，不应编辑或上传。GitHub Actions 自动执行 `python scripts/build.py`，不需要本地安装 Quarto。

| 文件 | 编辑内容 |
|---|---|
| profile.yml | 中英文姓名、博士候选人身份、介绍、照片、电子邮箱及学术主页 |
| research.yml | 科学研究页面的研究方向（独立于期刊论文分类） |
| publication_categories.yml | 期刊论文研究方向分类及排序 |
| publications.yml | 论文、预印本、专利、软著、开源软件与数据 |
| projects.yml | 研究项目及参与角色 |
| honors.yml | 荣誉称号与奖学金 |
| competitions.yml | 学科竞赛 |
| education.yml | 教育经历 |
| experience.yml | 科研与工作经历 |
| services.yml | 学术服务与兼职 |
| news.yml | 手动录入近期动态 |

空分类不渲染；无信息的一级页面仍保留导航。中英文共用一套数据，`zh`、`en` 分别填写，缺少翻译时回退到另一语言。所有时间建议用引号包裹，格式 `YYYY.MM` 或 `YYYY`。列表为空时为 `[]`，首次添加条目须删除 `[]` 后再填写列表。每次更新请核实真实信息。

## 3. 个人资料及照片

编辑 `data/profile.yml`：

```yaml
email: ''          # 填写实际电子邮箱，不加 mailto:
photo: ''          # 例如 assets/profile.jpg
scholar: ''        # 完整 https:// 链接
orcid: ''          # 完整 https://orcid.org/... 链接
researchgate: ''   # 完整 https:// 链接
github: 'https://github.com/TJU-shijiaqi'
```

照片先上传至 assets/profile.jpg，再填写 `photo: 'assets/profile.jpg'`。未填写的邮箱、照片、学者主页不会显示。中英文简介由 bio 字段维护，可直接写 Markdown 学校链接。

## 4. 期刊论文研究方向（自行调整）

编辑 `data/publication_categories.yml`，每条分类包含唯一 id 和双语标题。分类顺序就是显示顺序，例如新增：

```yaml
- id: computational_mechanics
  title:
    zh: 计算力学与智能本构
    en: Computational Mechanics and Intelligent Constitutive Modeling
```

然后到 `data/publications.yml` 中将对应论文的 `category` 改为 `computational_mechanics`。可以自由新增、重命名、调整顺序或归类。删除分类前先将其关联论文移至其他分类。无论文分类自动隐藏。论文类别内按年份倒序排列。

每篇论文的结构示例（仅示意，不是履历）：

```yaml
- id: example2027
  type: journal
  category: computational_mechanics
  year: 2027
  title:
    zh: 'Paper title'
    en: 'Paper title'
  authors:
    zh: ['Shi, J.', 'Author, A.']
    en: ['Shi, J.', 'Author, A.']
  self_index: 0
  venue:
    zh: 'Journal name'
    en: 'Journal name'
  volume: ''
  pages: ''
  doi: ''
  status: published
  language: en
  pdf: ''
  code: ''
  data: ''
```

`self_index` 从0起算，代表本人姓名在作者列表中的位置；填 -1 不加粗。`doi` 手动填写，支持纯 DOI 或 https://doi.org/ 链接，空白则隐藏。`pdf` 可使用合法公开的全文链接或 `papers/filename.pdf`，先上传相应文件。`status` 论文支持 published/accepted/preprint；不要将未公开在审论文上传到公开仓库。`type` 支持 journal、conference、preprint、patent、software、resource。非论文记录可使用 title、year、number、authors（可选）、detail、status（可选）、url 等字段。`news: false` 可禁止某条论文生成近期动态；`publication_date` 可填写年月。若在 news.yml 通过 `publication: 论文id` 手动写动态，则不再自动生成重复动态。

## 5. 项目、奖项和经历

以下仅为填写格式，实际数据请自行提供。通用字段：`title: {zh: ..., en: ...}`、`detail: {zh: ..., en: ...}`；也可使用 start/end、date、agency、number、role、rank、contribution。项目的 type 选择 vertical（纵向）、engineering（重大工程）、industry（产学研）、international（国际）、student（学生科研）。荣誉的 type 选择 title（荣誉称号）或 scholarship（奖学金）。竞赛 level 选择 national（国家级）、provincial（省部级）、university（校级）、other（其他）。荣誉、奖学金、竞赛用 `featured: true` 同步到主页，`news: true` 同步至近期动态。学术服务默认同步到首页，`featured: false` 可取消首页展示。

```yaml
- date: '2026.12'
  type: scholarship
  title:
    zh: '奖学金名称'
    en: 'Scholarship name'
  detail:
    zh: '授予单位'
    en: 'Awarding institution'
  featured: true
  news: true
```

## 6. 本地校验（可选）

安装 Python 3.11 和 Quarto CLI 后，在工程根目录执行：

```bash
python -m pip install -r requirements.txt
python scripts/build.py --prepare-only
python scripts/build.py
```

第一条脚本仅校验数据并生成10个 QMD 页面，第二条实际渲染。发布目录为 `_site/`。GitHub 自动构建采用同一脚本。

## 7. 初始信息与限制

现有两篇论文引文沿用上一版，DOI 按本人要求清空。个人学术账号、照片、教育起止时间、项目、竞赛、荣誉和学术服务请本人补充。研究方向为此前确认方案。身份按本人要求写为博士候选人 / Ph.D. Candidate。新版已完成 Python 数据校验与 QMD 生成测试；当前环境无 Quarto CLI，因此尚未实际渲染 HTML 或在 GitHub 部署验证。
