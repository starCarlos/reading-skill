# 阅读搭子 · reading-skill

一个支持自由选读和系统学习的中文 Codex Skill。带着问题读原文，比较不同作者的观点，用新情境检验理解，下次从同一份笔记继续。

## 快速开始

将仓库中的 [reading](reading/) 目录放进 Codex 用户技能目录，保留目录名 `reading`。如果已安装同名技能，先比较版本，避免覆盖本地修改。然后在 Codex 中用 `$reading` 开始。

| 你想做什么 | 可以这样说 |
| --- | --- |
| 选读 | `$reading 我读了《思考，快与慢》前 15 章。下一章先用一个例子让我猜。` |
| 精读 | `$reading 对照这份 PDF，找出最能动摇我这个推断的证据，标明页序。` |
| 跨书对读 | `$reading 对照这两篇摘录，兴趣阅读和刻意练习在哪些条件下会冲突？` |
| 系统学习 | `$reading 从零学算法，今天用一个带重复值的例子学二分查找。` |
| 续读 | `$reading 把今天的判断和未解决的问题留在同书笔记里，下次继续。` |

随时可以说「直接讲，不要考我」。系统学习时可按需练习和评分，未验证的部分单独标明。续读依赖当前工作区中可访问的笔记。间隔复习在对话中进行，不会主动发送通知。

## 本地检索

[检索脚本](reading/scripts/locate.py) 使用 Python 3。EPUB、UTF-8 TXT 和 Markdown 使用标准库，文字版 PDF 另需 `pypdf`。可从仓库根目录试查一段内容。

```sh
python3 reading/scripts/locate.py reading/SKILL.md "精读" --limit 2
```

EPUB 按书脊顺序定位，PDF 按文件页序定位，均从 1 开始。扫描件需另做 OCR 或查看原页，未命中不能证明原书没有相关内容。

## 技能文件

- [入口与阅读方式](reading/SKILL.md)
- [专业课、练习与复习](reading/references/study.md)
- [读书卡与续读记录](reading/references/continuity.md)
- [因人调整讲法](reading/references/adaptation.md)
- [跨章节与多资料学习](reading/references/synthesis.md)
