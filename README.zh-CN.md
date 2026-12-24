# 注意力博物馆

[English](README.md)

这是一个介绍注意力模块的静态网站。它登记了 1500 个出自 2013 到 2026 年论文的模块，按年代分成八个展室讲它们的历史，每个模块有一张展签，写明结构图、简介、论文、代码仓库、许可证和测试结果。页面有中文和英文。

网站在 <https://attention.chenmingkun.cn>。

![网站首页：开场白和代表八个展室的玫瑰窗](docs/images/home.zh-CN.png)

## 在本机打开

需要 Git 和 Python 3。页面运行时不请求别的网站。

```bash
git clone https://github.com/oscar030406/museum-of-attention.git
cd museum-of-attention
python -m http.server 8780 -d site
```

然后用浏览器打开 <http://localhost:8780>，看到的就是上图的首页。

## 纠错

最省事的办法是开一个 issue，写上展签左上角的馆藏号（例如 `2015-Bahdanau-Attention`）、哪里不对和依据。

也可以直接改 `curation/` 里的文件再提 PR。这些文件大多用馆藏号作键：

| 要改的内容 | 文件 | 写法 |
|---|---|---|
| 简介 | `texts.json` | `mechanism_zh` 是中文，`mechanism_en` 是英文 |
| 测试结果 | `texts.json` | `check_zh` 是中文，`check_en` 是英文 |
| 论文题目、作者、发表在 | `corrections.json` | `title`、`authors`、`venue`，填 `null` 表示清空 |
| 没收的原因 | `skipped.json` | 填 `reasons` 里的键，或者用 `zh` 和 `en` 写一句 |
| 论文图的图号、题注、出处和许可 | `figures.json` | `fig_no`、`caption`、`source_url`、`license` |
| 我画的结构图的说明 | `figures_house.json` | `caption_zh`、`caption_en`，图在 `site/figures/house/` |
| 属于哪个展室 | `rooms.json` | 展室的键见 `story_rooms/` 里各文件的 `id` |
| 导览稿 | `story_rooms/` | 每个展室一个文件 |

改完后重新生成数据并检查。这一步需要 Python 3.10 以上和 Node.js：

```bash
python build_data.py
python check.py
```

`check.py` 最后一行是「全部通过」就可以提交，`site/data/` 里重新生成的文件也要一起提交。年份、代码仓库和许可证不在 `curation/` 里，这几项有错请开 issue。

## 加展品

请开一个 issue，写上论文链接和代码仓库的地址。展品的底稿来自我的模块收藏库，要由我收进库里才会出现在网站上。收藏库没有公开，因为里面不少上游代码没有写明许可证。

## 数据的范围

- 1500 个模块里，1368 个收了代码，16 个打算照论文重写，116 个没有收，展签上写了原因。
- 网站只展示我照论文写的 44 份代码，别人的代码只给链接。
- 不是每份代码都和官方实现对照过。展签的「测试结果」写明了和什么对照、差多少。没有测试记录的写「缺」。
- 照论文重写的模块没有经过训练，也没有复现论文里的指标。

## 许可

代码按 [MIT](LICENSE) 许可开放，导览稿和展品简介按 CC BY 4.0 开放。论文图的版权归原作者，不在这两份许可里。各类内容的许可见 [LICENSE-CONTENT.md](LICENSE-CONTENT.md)。

如果你是论文作者，不愿意自己的图出现在这里，请写信到 <oscar353012@gmail.com>，我会撤下。
