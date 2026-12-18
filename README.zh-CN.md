# Ulanzi Buddy 素材上传

[English](README.md) · **简体中文**

用你的模型生成配套的 Buddy 封面和整机预览图，检查图片规格，再把图片、原始装饰 PNG、STEP 模型和作品介绍打包成投稿 ZIP，核对 UGC 网页自动预填的七语表单。

**本地打包支持离线使用。** 网页预填要求登录目标 UGC 站点，且该站点已开放 Buddy 投稿与 ZIP 解析。打包脚本不会登录账号或提交作品。

## 安装到 Codex

可以直接请 Codex 安装。

> 请从 https://github.com/UlanziTechnology/buddy-upload-skill 安装这个技能。

手动安装时，将 [SKILL.md](SKILL.md)、[agents](agents)、[assets](assets)、[references](references) 和 [scripts](scripts) 复制到 `$CODEX_HOME/skills/ugc-buddy-upload/`，默认目录为 `~/.codex/skills/ugc-buddy-upload/`。如果本机已有自定义版本，请先备份。

其他 Agent 也可以按 [SKILL.md](SKILL.md) 操作，保留相同目录结构，将[通用提示词](references/art-direction.md)用于支持参考图的生图工具。

## 使用示例

> 根据我提供的模型，搭配技能中的 Buddy 底座和连接柱，生成一张 2:1 封面和一张 3:2 整机预览图。封面放我提供的标题，预览图不加额外文字。完成后检查这两张 PNG 的规格。

> 使用 `$ugc-buddy-upload` 把我的 Buddy 项目目录打包为 1.0.0 版，根据原文补齐七语文案。只交付 ZIP 和 SHA-256，不上传。

> 使用 `$ugc-buddy-upload` 将这个 ZIP 导入我已打开的 UGC 网站。核对七个语言页签和展示图顺序，停在表单页面等我检查。

## 准备素材

将 [meta.json 模板](assets/meta.json) 复制到素材目录。相对路径以该文件所在目录为准。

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

## 生成图片与独立检查

[生图指南](references/art-direction.md)分别提供封面、整机预览、连接细节和桌面场景的提示词。技能自带[设备底座](assets/buddy_device_body.png)和[模型连接柱](assets/buddy_device_top.png)。如果只有 STEP 文件，先用 CAD 软件导出模型正面渲染图。

离线合成需要一张背景透明、只包含装饰的正面 PNG。在技能根目录使用 Python 3 和 Pillow 9.1 或更高版本运行以下命令。

```sh
python3 -m pip install "Pillow>=9.1"
python3 scripts/render.py ./my-buddy/icon.png ./my-buddy/art --title 'Mushroom|Buddy'
python3 scripts/check_images.py --cover ./my-buddy/art/cover.png --banner ./my-buddy/art/banner-1.png
```

将示例标题换成作品名，`|` 表示换行，中文标题需用 `--font` 指定中文字体文件。省略 `--title` 可生成无字封面。脚本输出 2048 × 1024 的封面和 1536 × 1024 的预览图。其他像素尺寸只要符合对应比例也可使用。请在项目的 `meta.json` 中把 `coverUrl` 设为 `art/cover.png`，`banner` 设为 `["art/banner-1.png"]`，`icon` 保留原始装饰图。查看成图，核对装配位置和文字。

## 直接运行打包脚本

准备好 Python 3，在仓库根目录执行以下命令。输出文件名不能与已有文件重复。

```sh
python3 -m pip install "Pillow>=9.1"
python3 scripts/check_images.py ./my-buddy/meta.json
python3 scripts/pack.py ./my-buddy/meta.json ./buddy-upload.zip
```

检查脚本会逐张报告文件格式、像素尺寸、比例和字节数，失败时返回非零退出码。打包时会重复图片检查，并校验 STEP 文件头尾、必填文案和 ZIP 完整性。压缩后上限为 50 MiB，解压后上限为 100 MiB。模型几何结构和可打印性需在 CAD 软件中另行检查。

## 提交前核对

把 ZIP 拖入 UGC 上传表单的主文件区。更新时请先打开原作品的编辑页面。核对分类、版本、作者、语言、封面及展示图顺序。只有明确要求提交审核时，技能才会执行提交。

**投稿包和 Studio 下载包用途不同。** 投稿 ZIP 包含作品展示资料。支持该流程的网站会单独上传封面和展示图，再为 Studio 生成只包含 `meta.json`、装饰 PNG 和 STP 模型的三文件下载包。
