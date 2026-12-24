# Museum of Attention

[中文](README.zh-CN.md)

A static website about attention modules. It lists 1,500 modules from papers published between 2013 and 2026 and tells their history in eight rooms, ordered by time. Each module has a label with a structure diagram, a short introduction, the paper, the code repository, the licence and the test result. The pages are in English and Chinese.

The site is at <https://attention.chenmingkun.cn>.

![The home page, with the opening text and a rose window that stands for the eight rooms](docs/images/home.png)

## Run it locally

You need Git and Python 3. The pages make no requests to other sites.

```bash
git clone https://github.com/oscar030406/museum-of-attention.git
cd museum-of-attention
python -m http.server 8780 -d site
```

Then open <http://localhost:8780>. You should see the home page shown above.

## Correct an exhibit

The easiest way is to open an issue with the ID at the top left of the label (for example `2015-Bahdanau-Attention`), what is wrong, and your source.

You can also edit the files in `curation/` and open a pull request. Most of them use the exhibit ID as the key:

| To change | File | Fields |
|---|---|---|
| Introduction | `texts.json` | `mechanism_en` in English, `mechanism_zh` in Chinese |
| Test result | `texts.json` | `check_en` in English, `check_zh` in Chinese |
| Paper title, authors, venue | `corrections.json` | `title`, `authors`, `venue`; `null` clears the field |
| Why a module was passed over | `skipped.json` | a key from `reasons`, or one sentence each in `zh` and `en` |
| Number, caption, source and licence of a paper figure | `figures.json` | `fig_no`, `caption`, `source_url`, `license` |
| Caption of a diagram I drew | `figures_house.json` | `caption_en`, `caption_zh`; the diagrams are in `site/figures/house/` |
| Room | `rooms.json` | room keys are the `id` values in `story_rooms/` |
| Tour text | `story_rooms/` | one file per room |

Then rebuild the data and run the checks. This needs Python 3.10 or later and Node.js:

```bash
python build_data.py
python check.py
```

`check.py` prints `全部通过` ("all passed") on its last line when everything is fine. Commit the regenerated files in `site/data/` together with your edit. The year, the code repository and the licence are not stored in `curation/`, so please open an issue for those.

## Suggest an exhibit

Open an issue with links to the paper and the code repository. Exhibits come from my own module library, so a new one appears on the site only after I add it there. The library is not public because many of the upstream repositories in it state no licence.

## What the data covers

- Of the 1,500 modules, I hold code for 1,368. Another 16 are to be rewritten from the paper. The other 116 were passed over, and their labels say why.
- The site shows only the 44 pieces of code I wrote from papers. For other people's code it gives a link.
- Not every module was compared with the official implementation. The test result on each label says what it was compared with and how large the difference was. Labels without a test record say "not recorded".
- The modules rewritten from papers were not trained, and I did not reproduce the results reported in the papers.

## Licence

The code is released under the [MIT licence](LICENSE), and the tour text and introductions under CC BY 4.0. Paper figures belong to their authors and are covered by neither. [LICENSE-CONTENT.md](LICENSE-CONTENT.md) (in Chinese) lists the terms for each kind of content.

If you are an author and would prefer your figure not to appear here, write to <oscar353012@gmail.com> and I will take it down.
