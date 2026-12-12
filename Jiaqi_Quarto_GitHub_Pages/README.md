# 史佳祺个人学术网站 / Jiaqi Shi Academic Website

**Quarto + GitHub Pages**。没有后台服务器、数据库或简历生成界面。GitHub 仓库是唯一公开内容源；提交到 main 时自动生成两套 Quarto 网站和中英文 PDF/Word CV。仅将已确认允许公开的信息放入此仓库。

## 1. 首次上线（GitHub 网页）

1. 登录 https://github.com/new ，创建公开仓库 `你的GitHub用户名.github.io`（用户名必须完全一致）。如已有同名仓库，请先备份或新建分支，不要覆盖已有站点。
2. 将 ZIP 解压，上传本目录**里面的文件和目录**至仓库根目录。务必包含 `.github/workflows/publish.yml`（隐藏目录，使用 Git 推送更可靠）。
3. 打开仓库 **Settings → Pages → Build and deployment → Source → GitHub Actions**。
4. 打开 **Actions → Build and publish academic website → Run workflow**，选择 main；如果首次提交已触发且成功，可略过。首次安装字体和 LibreOffice 可能较慢。
5. Actions 成功后，访问 `https://你的用户名.github.io/zh/` 或 `/en/`；根地址默认进入中文版。所有网页的底部编辑链接会根据 GitHub 仓库地址自动生成。读者不能编辑，只有有仓库权限的用户可以提交。

### 推荐首次上传：GitHub Desktop

安装 https://desktop.github.com/ ，登录自己的 GitHub，Clone 新仓库，再将本目录内所有文件复制到 clone 后的仓库文件夹（不要删除原有 `.git` 文件夹）。在 Desktop 确认变更、Commit to main、Push origin。不要把整个 ZIP 文件作为网页上传。仓库已有 README 时可用本 README 替换；若有其他站点内容先检查差异。

## 2. 日常编辑（不需要安装软件）

网页底部“编辑内容” → GitHub 对应 YAML 文件 → 铅笔 → 修改 → Commit changes。也可直接打开仓库的 `data/`。新提交会触发自动构建，网站和 CV 同步更新；构建失败时先看 Actions 日志，之前已发布的站点不需要手工删除。

| 文件 | 编辑内容 |
| --- | --- |
| profile.yml | 姓名、简介、单位、公开邮箱、照片及学术链接 |
| education.yml | 本科、博士、海外交流等真实教育经历 |
| publications.yml | 期刊、会议、专利、学术报告、预印本 |
| news.yml | 近期动态，自定义表述；新增公开论文默认可自动生成动态 |
| projects.yml | 科研项目、项目号、承担任务 |
| honors.yml | 奖学金及荣誉 |
| competitions.yml | 学科竞赛 |
| conferences.yml | 学术交流 |
| services.yml | 学术服务 |
| activities.yml | 实习、教学、实践等其他经历 |
| skills.yml | 专业技能 |
| resources.yml | 已授权公开的软件、数据库、科研资源 |

### 个人资料

`profile.yml` 中的中英文简介分别编辑。照片上传到 `assets/`（如 `profile.jpg`），把 `photo: ''` 改为 `photo: profile.jpg`。邮箱和学术链接填写真实信息；留空字段不会显示。GitHub Actions 自动识别仓库，无需填写 repository；本地预览时可填 `owner/repo` 生成编辑链接。

### 增加一项获奖、竞赛或项目

将对应空文件中的 `[]` 替换成如下结构（示例文字不要原样公开）：

```yaml
- date: '2026.12'
  title:
    zh: '中文名称'
    en: 'English name'
  detail:
    zh: '获奖等级、本人角色或实际工作'
    en: 'Award level, role or contribution'
  featured: false
```

也可以用 `start: '2024.09'`、`end: '2026.06'` 代替 date。featured 设为 true 时，荣誉或学术服务可以在首页精选展示。空类别自动省略，完整条目进入个人履历和 CV。尚无项目时项目页只显示简单说明。

### 学术成果

参考 `publications.yml` 两条已录入论文复制新条目。`id` 必须唯一，`self_index: 0` 表示第一位作者是本人；`-1` 表示不加粗。`type` 支持 journal/conference/preprint/patent/report；`status` 仅允许 published/accepted/preprint。`featured: true` 显示在主页。`publication_date: '2026.04'` 可指定动态日期（否则用年份），`news: false` 禁用该论文自动动态。可填写合法开放 PDF、代码和数据的完整 HTTPS 链接。不要上传未经授权的出版社全文。中英文作者列表和题名采用期刊原文，中文论文英文版注明 in Chinese。

### 可选 DOI 辅助（本地命令，不是生成界面）

安装 Python 3.11 后执行 `pip install -r requirements.txt`，再执行 `python scripts/doi.py 10.1016/j.engstruct.2026.122336`。需要联网访问 Crossref；终端输出 YAML 草稿，不自动修改仓库。核实后复制到论文文件。

## 3. 本地预览（非必需）

安装 Python 3.11、Quarto CLI (https://quarto.org/docs/get-started/)、LibreOffice 及 Noto Sans CJK SC 字体。Windows 将 LibreOffice 的 program 目录加入 PATH（或使用 GitHub Actions，不需本地安装）。

```bash
python -m pip install -r requirements.txt
python scripts/build.py
python -m http.server 8000 --directory _site
```

访问 `http://127.0.0.1:8000/zh/`。`python scripts/build.py --prepare-only` 可仅检查数据并生成临时 QMD 文件。**不要编辑 `_work/` 和 `_site/` 里的生成文件**，改动会在下次构建时覆盖。样式维护在 `assets/style.css`，构建逻辑在 `scripts/build.py`。不需要预装 Quarto 的本地环境也可以依靠 GitHub Actions 自动构建。

## 4. 公开信息与维护边界

- 本仓库中的所有文件以及 Git 历史均公开，不能录入在审论文、个人证件、项目保密资料、未公开数据。私有履历保存在另一个本地目录或私人仓库。初始包仅迁移公开资料，未迁移原系统私有记录。
- 初始两篇论文已根据期刊公开信息补齐作者、题名、DOI；本人本科成绩与排名沿用上一版本，教育起止年月未核实，暂留空。请上线前核对本人资料。
- GitHub 用户名不预设，真实仓库地址由 GitHub 环境自动获取。没有账号密码或 token 需要写入项目。首次启用 Pages 仍需本人操作。
- 当前交付为源代码工程：已本地校验 YAML、生成双语 QMD、生成 PDF/DOCX 并检查排版；本地缺少 Quarto CLI 且无法联网安装，未执行真正的 Quarto HTML 渲染或 GitHub Actions 云端部署。首次上线后请检查 Actions 日志及两种语言的链接。DOI 辅助脚本也尚未做在线执行验证。
