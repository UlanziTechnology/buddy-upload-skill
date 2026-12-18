# Ulanzi 技能库

[English](README.md) · **简体中文**

为 Ulanzi 创作者提供可复用的智能体技能。

## [Buddy 素材上传](skills/ugc-buddy-upload/SKILL.md)

把 Buddy 装饰 PNG、STEP 模型和作品介绍打包成一个投稿 ZIP。技能会校验文件，并帮你核对 UGC 网页自动预填的七语表单。

**本地打包支持离线使用。** 网页预填要求登录目标 UGC 站点，且该站点已开放 Buddy 投稿与 ZIP 解析。打包脚本不会登录账号或提交作品。

### 安装到 Codex

可以直接请 Codex 安装。

> 请从 https://github.com/UlanziTechnology/skills/tree/main/skills/ugc-buddy-upload 安装这个技能。

手动安装时，将整个 [ugc-buddy-upload](skills/ugc-buddy-upload) 文件夹复制到 `$CODEX_HOME/skills/`，默认目录为 `~/.codex/skills/`。请保留其中的脚本和模板。如果本机已有自定义版本，请先备份。

### 使用示例

> 使用 `$ugc-buddy-upload` 把我的 Buddy 项目目录打包为 1.0.0 版，根据原文补齐七语文案。只交付 ZIP 和 SHA-256，不上传。

> 使用 `$ugc-buddy-upload` 将这个 ZIP 导入我已打开的 UGC 网站。核对七个语言页签和展示图顺序，停在表单页面等我检查。

### 准备素材

将 [meta.json 模板](skills/ugc-buddy-upload/assets/meta.json) 复制到素材目录。相对路径以该文件所在目录为准。

| 字段 | 填写内容 |
| --- | --- |
| `icon` | Buddy 装饰 PNG |
| `model` | 非空 STEP 模型，支持 `.stp` 或 `.step` |
| `coverUrl` | 单独准备的 2:1 封面 PNG 本地路径 |
| `banner` | 按展示顺序排列的 1–3 张 3:2 PNG |
| `productName`、`overview`、`detailDesc` | 各语言的名称、简介、详情，每种语言分别限 40、300、1000 字 |
| `author`、`updateNote` | 作者限 32 字，选填的更新说明限 1000 字 |
| `version`、`uuid` | 新作品默认版本为 `1.0.0`，UUID 留空。更新时沿用原 UUID，并填写本次版本号。 |

使用不含表情符号的纯文本。按模板中的语言代码填写简体中文、英语、德语、日语、韩语、葡萄牙语和西班牙语。

### 直接运行打包脚本

准备好 Python 3，在仓库根目录执行以下命令。输出文件名不能与已有文件重复。

```sh
python3 -m pip install Pillow
python3 skills/ugc-buddy-upload/scripts/pack.py ./my-buddy/meta.json ./buddy-upload.zip
```

脚本会校验图片格式及比例、STEP 文件头尾、必填文案和 ZIP 完整性。压缩后上限为 50 MiB，解压后上限为 100 MiB。模型几何结构和可打印性需在 CAD 软件中另行检查。

### 提交前核对

把 ZIP 拖入 UGC 上传表单的主文件区。更新时请先打开原作品的编辑页面。核对分类、版本、作者、语言、封面及展示图顺序。只有明确要求提交审核时，技能才会执行提交。

**投稿包和 Studio 下载包用途不同。** 投稿 ZIP 包含作品展示资料。支持该流程的网站会单独上传封面和展示图，再为 Studio 生成只包含 `meta.json`、装饰 PNG 和 STP 模型的三文件下载包。
