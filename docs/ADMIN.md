# 管理员操作指南 · V0.2

## 开启收稿前

管理员 Augustus Ji 定期在 Gmail 中查阅来信。开放收稿后，由他本人分类、回复、核对文件和授权。更正、撤回或隐私请求优先处理。邮件、附件和审核证据均不自动公开。管理员负责权利请求、应急撤回和备份。核实服务与托管的适用条件、身份与权利核验、数据流和隐私告知、邮箱转发与留存、适用的跨境处理要求、文件安全和独立加密备份。未完成时保留 `config/site.json` 中 `submissions` 为 `paused`。更新政策、联系方式、状态文案和 README 必须同步。

仅在完成上述复核后，由维护人把核实日期写入 `config/operations.json` 的 `effective`，格式 YYYY-MM-DD，且不晚于站点更新时间。逐项确认 mail、rights、privacy、operations、hosting、security、recovery，均须由维护人据实填为布尔值。私人证据不入仓。切至 `open` 时构建器检查该记录。需要暂停时立即改回 `paused`，保留联系和更正渠道。站点不写入后端，不读取邮箱，不接收表单。

## 从来信到公开

1. 仅在受控邮箱和独立加密工作区处理来信。关闭远程图片。审查范围、署名顺序、身份、权利、单位限制、伦理、冲突和风险。涉及管理员的工作先独立复核。收到不安全的文件时隔离处理，禁止执行内容或打开稿件中的链接。
2. Letter 接受邮件正文或 UTF-8 TXT，保留文字和换行。在作者确认后补录必要的题名、署名和主学科。Paper 与 Review 提交题目、作者、摘要 TXT 和不超过 15,000,000 字节的全文 PDF。核实文件名、真实类型、加密、脚本、动作、附件、表单、隐藏信息、元数据、页面和作者权属。用隔离、已更新的本地工具人工复核。不要把稿件交给第三方扫描服务。可疑文件请作者另行导出。
3. 按北京时间首发年串行分配 HW-YYYY-NNNNNN。主学科存储一次。首次年月与 ID 固定。每版向每位作者独立确认最终稿的摘要散列、公开署名、开放下载、CC BY 4.0、托管与复制风险、必要告知和个人信息处理。每次变更重新核实。邮件、同意和审核证据不进 Git 或构建日志。
4. 只从白名单包取文件。学科仓内路径为 `records/YYYY/MM/学科代码/编号/v整数/record.json`。Letter 同目录为 `letter.txt`，需设置 Git 属性 `letter.txt -text` 保留原始字节。建议导入前在本仓设置 `git config --local core.autocrlf false`，核对暂存的 Git blob。Paper 及 Review 只将元数据入 Git，PDF 作为该学科仓公开 Release 附件。标签为编号后接 `-v` 与版本数字，文件名为该标签加 `.pdf`。同一版本不得替换附件或移动标签。优先用不可变 Release。检查未登录下载的字节和 SHA-256。
5. 首次推送已是公开行为。核实提交、文件、邮箱和历史，再将学科仓完整提交固定到主仓。用下列命令预览，确认差异后在相同命令末加 `--apply`。本机需有全部固定提交，PDF 校验缓存位于 `../release-assets/学科仓名/附件名`。索引与来源不符会阻止上线。

```sh
python tools/maintain.py --repo SUBJECT_REPOSITORY --commit FULL_COMMIT
python tools/catalog.py
python tools/build.py --release
python tools/build.py --remote --release
```

6. 核对 `git diff`、生成文件、许可、授权摘要、引用、双语详情、目录去重、版本链接和匿名下载。主仓 main 工作流仅读取固定公开来源，构建通过后再以最少权限发布。GitHub Pages 环境的发布采用当前 main 提交。发布后复核真实访问入口并备份。

## 索引与容量

学科仓只提供 README、RIGHTS、Git 属性和获批记录。源树的未知路径、软链接、子模块、重复 ID、历史快照变化、类型或散列不匹配均被拒绝。月份由路径和首发日期确定。检索按首发日期和 ID 倒序，次学科只交叉索引，列表每批 20 条。

每次发布记录各仓 `git count-objects -v` 与 `git rev-list --disk-usage --objects --all`。单个源树或可达历史达到 250 MiB 时复核，达到 500 MiB 暂停扩量。另记各 Release 字节、下载量与恢复副本。总检索分片超过 2 MiB 复查移动体验。Pages 文件 400 / 650 MiB、构建或部署耗时 6 / 8 分钟、估算月流量 50 / 80 GB 分别预警或暂停扩量。使用 `--visits N` 估算全量索引下载场景，另计网页和附件流量。无法获得真实流量时明确记录未知。分仓不增加服务承诺或绕过平台限额。
