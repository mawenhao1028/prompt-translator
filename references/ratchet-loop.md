# 固定预算 Git 棘轮循环

适用：有可复现评分器的优化任务（脚本、提示词、爬虫、页面、文案）。不适用：评分器不可信、目标无法量化、涉及生产数据或不可逆操作。

核心不是“让 AI 努力”，而是四件事：**锁定评分器、只改一个目标、严格变好才保留、每轮能安全回滚**。

## 最小可复制 Prompt

```text
<目标>
在独立 Git worktree 中，用固定预算棘轮循环改进 {{TARGET}}，朝 {{GOAL}} 推进。
只有锁定评分器 {{EVAL_CMD}} 的分数严格变好（超过噪声）才保留；否则回滚到本轮开始前。
评分器不可信时先停手修评分器，不要刷分。
</目标>

<输入>
目标：{{GOAL}}
唯一可改：{{TARGET}}
评分命令：{{EVAL_CMD}}
方向：{{越高越好/越低越好}}
预算：{{ROUNDS}} 轮 / {{TIME_BUDGET}}
硬底线：{{HARD_FLOORS}}（如测试 100% 通过、格式正确、关键用例不回归）
隐藏验收：{{HOLDOUT_DIR}}（仓库外 5–10 题，循环中不可读）
</输入>

<初始化>
1. git worktree add ../ratchet-{{TAG}} -b ratchet/{{TAG}}
2. 确认 git status --porcelain 为空；评分器、测试数据、holdout、依赖全部只读。
3. 评分器加 sha256 校验；建 results.tsv、run.log 并加入 .gitignore。
4. 跑第 0 轮基线；故意做一次错误改动，确认能回滚且不碰未提交文件。
</初始化>

<每轮>
1. 读 HEAD、results.tsv、失败用例和最差回归项。
2. 只提 1 个可证伪假设，只改 {{TARGET}}。
3. BASE=$(git rev-parse HEAD)；提交：git add -A -- {{TARGET}} && git commit -m "exp: <一句话假设>"。
4. 跑评分，日志写 run.log；超时或抽不到 metric 走崩溃流程。
5. 记录 metric、secondary、耗时、状态、最差回归用例。
6. 严格更好且无硬底线回归 → 保留；否则先确认 git status --porcelain 为空，再 git reset --hard "$BASE"。
7. 分数持平：改动更简单 → 保留；更复杂 → 回滚。
</每轮>

<防作弊>
- 保留前校验评分器哈希；`git diff --name-only "$BASE"..HEAD` 和 `git status --porcelain` 都只能出现 target。
- 禁止写死答案、查表、跳过检查、修改测试/依赖。
- 有噪声的指标跑 3 个种子；提升需大于 1 个标准差。
- 总分变好但关键用例变差 → 不算赢。
</防作弊>

<停止>
到达轮数/时间预算、连续两轮没有可实测、值得发布的收益、评分器被改、用户打断。
不要中途问“要不要继续”。
</停止>

<交付>
基线 vs 最终分数、每轮 results.tsv、diff stat、前 3 个有效改进、最差回归用例、holdout 验收结果。
</交付>
```

## 评分器才是核心

开跑前先审计评分器；评分器不可信时，刷出来的高分没有意义。

- 同一输入重跑必须同分；有波动就先量化噪声，再定“严格更好”的阈值。
- 故意改坏 target，分数必须下降；否则评分器没有区分力。
- 写死答案、查表、改测试、跳过检查都必须被拦住。
- holdout 放在 target 不可读的路径，循环结束后才用。
- 每道题单独输出结果，能算 `worst_regression`；不能只看 aggregate。
- 设置硬底线（测试全过、格式正确、关键用例不回归），总分不能掩盖关键失败。

## 回滚安全

评论区指出的真实坑：`git reset --hard` 会把未提交改动一起打掉。

- 只在独立 worktree / 分支里跑，不碰用户当前工作区。
- 每轮提交前记录 `BASE=$(git rev-parse HEAD)`，回滚用 `git reset --hard "$BASE"`，不要盲用 `HEAD~1`。
- 回滚前检查 `git status --porcelain` 为空；不干净就停下报告，不执行 `reset`。
- 不使用 `git clean`，不删除未跟踪文件。

## 记录格式

`results.tsv` 用 Tab 分隔，至少包含：

`round  commit  metric  secondary  duration  status  worst_regression  note`

`status` 用 `keep / discard / crash`。`results.tsv` 和 `run.log` 不进 Git，回滚也不丢历史。

## 停止与交付

- 到达轮数/时间预算、连续两轮没有可实测、值得发布的收益、评分器被改、用户打断时停止。
- 停止后用 holdout 验收，不只报循环内分数。
- 交付基线 vs 最终分数、完整日志、diff stat、前 3 个有效改进、最差回归用例。
- 循环只产出候选分支；不自动合并、不部署，最终 diff 等人工审查后再合入。

## 来源

方法改编自 [@MarkBaii 的 Git 棘轮 Prompt](https://x.com/markbaii/status/2129215452757021065)，并按评论区反馈补上评分器审计、回滚安全和最差回归记录。
