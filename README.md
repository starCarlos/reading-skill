# 阅读搭子 · reading-skill

一个支持自由选读和系统学习的中文 Codex Skill。带着问题读原文，比较不同作者的观点，用新情境检验理解，下次从同一份笔记继续。

## 快速开始

只需安装 [reading](reading/) 目录。先下载或克隆仓库，在仓库根目录执行以下命令（macOS、Linux）。如果已有同名目录，先比较版本，避免覆盖本地修改。

```sh
mkdir -p "$HOME/.agents/skills"
if [ ! -e "$HOME/.agents/skills/reading" ] && [ ! -L "$HOME/.agents/skills/reading" ]; then
  cp -R reading "$HOME/.agents/skills/"
else
  echo "发现同名技能，已跳过复制"
fi
```

也可手动复制，确认最终路径为 `~/.agents/skills/reading/SKILL.md`。在 Codex 新会话中输入 `$reading`。找不到技能时，重启 Codex 后重试。

### 不用下载书就能试

> $reading 只看这段自拟材料，能否断定延长开放时间吸引了更多人？「上月图书馆每天开放 8 小时，日均到馆 180 人。本月延长到 10 小时，日均到馆 220 人。附近另一家图书馆本月闭馆装修。」先给我一条提示，别揭晓答案。

可以接着问「现在直接讲，指出哪一句影响判断」。查看回答是否引用了另一家图书馆闭馆的线索，并区分人数增加和增加的原因。

### 更多用法

| 你想做什么 | 可以这样说 |
| --- | --- |
| 选读 | `$reading 请从附件第三章开始，先用一个例子让我猜。` |
| 精读 | `$reading 对照这份 PDF，找出最能动摇我这个推断的证据，标明页序。` |
| 跨书对读 | `$reading 对照这两篇摘录，兴趣阅读和刻意练习在哪些条件下会冲突？` |
| 系统学习 | `$reading 从零学算法，今天用一个带重复值的例子学二分查找。` |
| 续读 | `$reading 把今天的判断和未解决的问题留在同书笔记里，下次继续。` |

随时可以说「直接讲，不要考我」。系统学习时可按需练习和评分，未验证的部分单独标明。续读依赖当前工作区中可访问的笔记。间隔复习在对话中进行，不会主动发送通知。

## 本地检索

[检索脚本](reading/scripts/locate.py) 推荐 Python 3.9 或更高版本。EPUB、UTF-8 TXT 和 Markdown 使用标准库，文字版 PDF 另需 `pypdf`。在运行脚本的 Python 环境中用 `python3 -m pip install pypdf` 安装可选依赖。脚本只在本地读取指定文件，检索结果会出现在调用它的对话或终端里。可从仓库根目录试查一段内容。

```sh
python3 reading/scripts/locate.py reading/SKILL.md "精读" --limit 2
```

EPUB 按书脊顺序定位，PDF 按文件页序定位，均从 1 开始。扫描件需另做 OCR 或查看原页，未命中不能证明原书没有相关内容。

### 复现测试

```sh
python3 -B -m unittest discover -s tests -v
```

测试临时生成样例，不需要提供书籍。未安装 `pypdf` 时会跳过 PDF 测试。

## 技能文件

- [入口与阅读方式](reading/SKILL.md)
- [专业课、练习与复习](reading/references/study.md)
- [读书卡与续读记录](reading/references/continuity.md)
- [因人调整讲法](reading/references/adaptation.md)
- [跨章节与多资料学习](reading/references/synthesis.md)

## 安装包与许可

[下载 v1.0.0](https://github.com/starCarlos/reading-skill/releases/tag/skill-v1.0.0) 并对照 SHA256SUMS 校验。把 ZIP 解压到新建的 `reading` 文件夹，确认 `reading/SKILL.md` 位于技能目录下。如果已经安装同名技能，请先比较版本。

GitHub 源码和这里提供的 ZIP 使用 [MIT](LICENSE)。ClawHub 单独分发的 `reading-companion-cn` 完整技能包另按 MIT-0 授权。许可仅适用于分发的技能内容，不涉及使用者的材料。
