# HiddenWings

[中文网站](https://hidden-wings.github.io/) · [English website](https://hidden-wings.github.io/en/) · [投稿指南](https://hidden-wings.github.io/submit/) · [Contact](https://hidden-wings.github.io/en/contact/)

跨学科开放获取研究记录库，收录阴性结果、复现未达标和方法失败的研究。创办人及管理员为 [Augustus Ji](https://augustusji.github.io/zh/)。他定期查看 Gmail，开放收稿后由他本人逐件审核。投稿及联系邮箱为 jiakangji2@gmail.com。当前暂停收稿，请只发送咨询、更正或权利请求。请勿通过 Issues、PR 或讨论区提交稿件或联系资料。

HiddenWings is an independent, open-access research archive founded and managed by [Augustus Ji](https://augustusji.github.io/). It covers null results, unsuccessful replications and methods that did not work. Augustus Ji checks Gmail regularly and reviews each submission personally when intake is open. Submissions are paused. Please use jiakangji2@gmail.com for questions and rights requests. Keep manuscripts and personal information out of public GitHub discussions.

## Collections

Each record has one permanent ID and one primary repository. Secondary fields reference that same ID. The site builds bilingual pages, directory counts, search and citations from pinned commits. All public downloads are free without an account.

| 中文学科页 | English field page | GitHub |
|---|---|---|
| [数学与统计](https://hidden-wings.github.io/subjects/math/) | [Mathematics and statistics](https://hidden-wings.github.io/en/subjects/math/) | [hiddenwings-records-math-stat](https://github.com/hidden-wings/hiddenwings-records-math-stat) |
| [物理与天文](https://hidden-wings.github.io/subjects/phys/) | [Physics and astronomy](https://hidden-wings.github.io/en/subjects/phys/) | [hiddenwings-records-physics-astronomy](https://github.com/hidden-wings/hiddenwings-records-physics-astronomy) |
| [化学](https://hidden-wings.github.io/subjects/chem/) | [Chemistry](https://hidden-wings.github.io/en/subjects/chem/) | [hiddenwings-records-chemistry](https://github.com/hidden-wings/hiddenwings-records-chemistry) |
| [材料科学](https://hidden-wings.github.io/subjects/mat/) | [Materials science](https://hidden-wings.github.io/en/subjects/mat/) | [hiddenwings-records-materials](https://github.com/hidden-wings/hiddenwings-records-materials) |
| [生命科学](https://hidden-wings.github.io/subjects/life/) | [Life sciences](https://hidden-wings.github.io/en/subjects/life/) | [hiddenwings-records-life-sciences](https://github.com/hidden-wings/hiddenwings-records-life-sciences) |
| [医学与健康](https://hidden-wings.github.io/subjects/med/) | [Medicine and health](https://hidden-wings.github.io/en/subjects/med/) | [hiddenwings-records-medicine-health](https://github.com/hidden-wings/hiddenwings-records-medicine-health) |
| [环境与地学](https://hidden-wings.github.io/subjects/env/) | [Environmental and Earth sciences](https://hidden-wings.github.io/en/subjects/env/) | [hiddenwings-records-environment-earth](https://github.com/hidden-wings/hiddenwings-records-environment-earth) |
| [工程](https://hidden-wings.github.io/subjects/eng/) | [Engineering](https://hidden-wings.github.io/en/subjects/eng/) | [hiddenwings-records-engineering](https://github.com/hidden-wings/hiddenwings-records-engineering) |
| [计算机与数据科学](https://hidden-wings.github.io/subjects/cs/) | [Computer science and data science](https://hidden-wings.github.io/en/subjects/cs/) | [hiddenwings-records-computer-data](https://github.com/hidden-wings/hiddenwings-records-computer-data) |
| [社会科学](https://hidden-wings.github.io/subjects/soc/) | [Social sciences](https://hidden-wings.github.io/en/subjects/soc/) | [hiddenwings-records-social-sciences](https://github.com/hidden-wings/hiddenwings-records-social-sciences) |
| [人文学科](https://hidden-wings.github.io/subjects/hum/) | [Humanities](https://hidden-wings.github.io/en/subjects/hum/) | [hiddenwings-records-humanities](https://github.com/hidden-wings/hiddenwings-records-humanities) |
| [跨学科与其他](https://hidden-wings.github.io/subjects/other/) | [Interdisciplinary and other](https://hidden-wings.github.io/en/subjects/other/) | [hiddenwings-records-interdisciplinary-other](https://github.com/hidden-wings/hiddenwings-records-interdisciplinary-other) |

## Build

Use Git and Python 3.9 or newer. The public build requires no dependencies outside the Python standard library.

```sh
python tools/build.py --release --remote
python -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8765/ or http://127.0.0.1:8765/en/. An offline build uses sibling clones of the subject repositories with the pinned objects available locally. Verified PDF assets belong in a separate sibling directory named `release-assets`. Only the contents of `dist` are deployed. See [maintenance](docs/ADMIN.md) and [recovery](docs/RECOVERY.md).

## Rights

A version's [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license covers authorized works identified in its record. It does not automatically license site code, identity, trademarks, personal information or third-party material. No separate software license is granted here.
