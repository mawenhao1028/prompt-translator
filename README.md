# Prompt Translator

[English](#english) | [中文](#中文)

<a id="english"></a>

An open-source Codex Skill that compiles plain, vague, or overly modest requests into **short, high-leverage AI prompts**. Model-tiered: flagship models (GPT-6.3 Astra and newer) act directly on clear, low-risk tasks and clarify material ambiguity or high rework risk first; non-flagship or unconfirmed models display 1-2 lines of `原话 → 精准词` before each substantive input (no confirmation gate from the display), add a full copyable prompt for research or analysis, and ask one question only when ambiguity could change the result.

> **Credits & Attribution**  
> This skill is built directly from the prompting philosophy and practical techniques shared by **[@poteto](https://x.com/poteto) (Lauren / 土豆姐)**—including ambitious root-cause goals, plain-language restate gates, `/reframe`, `/sharpen`, the 4-element `pstack` prompt format, prototyping-as-planning, and treating your codebase (not long prose rules) as memory.  
> This repository turns those ideas into a reusable Codex Skill. **Issues, suggestions, Forks, and Pull Requests are warmly welcome!**

## What Problem It Solves

When we talk to AI casually ("just make a quick fix", "check if this looks okay", "write it in more detail"), AI often responds with fragile band-aid patches or bloated, shallow answers.

`prompt-translator` acts as a lightweight compiler for your words: it upgrades a plain request into a crisp, high-leverage prompt and shows a short `Plain Words -> Precise Terms` mapping so you build sharper prompting vocabulary over time. Flagship models skip per-message transcription and trigger on demand (acting directly on clear, low-risk tasks, and clarifying material ambiguity or high rework risk first); non-flagship/unconfirmed models keep the default 1–2 line display before each substantive input without turning it into a confirmation gate, and add a full copyable prompt for research or analysis.

## Core Mechanisms (12 Weapons + 4 Hard Elements)

For each input, the skill selects only the **1–3 highest-leverage techniques**—keeping prompts short without micromanaging intermediate steps—and converges on the 4-element `pstack` contract (**Clear Goal / Pass-Fail Acceptance Criteria / Runtime Verification Evidence / Scope Boundaries**). The goal element folds in three opening questions—what must not change, what acceptance looks like, and what reference/example exists (say so explicitly when there is none; never pass imagination off as a sample). Long-run or autonomous goals add three leader rules: **(5) verify first**—personally run the commands/paths/interfaces named in the brief before trusting them; **(6) name the cheat paths**—write the laziest shortcuts (deleting tests to go green, bending assertions to hit a metric) into the prohibitions; **(7) keep an open-questions list**—park what you cannot decide, keep working on the rest, neither force it nor stall:

1. **Anti-Politeness & Ambitious Goals**: Replace "just gently tweak it, don't touch anything else" with explicit authorization: "You are the long-term owner of this codebase; rewrite to the root cause, do not paper over it with try/catch, special cases, or compatibility layers; confirm before deleting replaced implementations." Pair 10–100x goals and deletion goals with worktree isolation, behavioral baselines, a separate commit per batch, and enforceable boundaries.
2. **Plain-Language Restate Gate**: For multi-step or ambiguous requests, require the AI to restate your goal, root problem, and workflow in plain language. Pause only when a key input is missing, the ambiguity would change the plan, you asked to wait, or the current rules require confirmation.
3. **`/reframe`, Term-First & Guided Interview**: When one precise term can align the task, lead with that term (`coyote time`, `vacuously true`, `Deletion Test`); otherwise give 1–3 expert terms first, and expand to 8–12 with verified sources only when you confirm a deep reframe. Adjacent-domain techniques and one-question-at-a-time interviews remain optional.
4. **`/sharpen` 4-Step Deepening**: Make the task deeper rather than wider by asking what top domain experts would do that you didn't ask, which raw primary sources to inspect, which concrete tools/methods they use, and what objective third-party evidence proves correctness.
5. **Prototyping as Planning**: Instead of endless abstract plan reviews without code, build 2–3 minimal runnable prototypes in parallel and let real benchmark/experiment outputs decide.
6. **Bare-Run First**: When starting from zero, remind against over-scaffolding with heavy templates/rules upfront—run plain prompts first to observe real failure modes, then codify repeated failures into deterministic checks or a minimal skill.
7. **Make Rules Earn Their Context**: When `AGENTS.md`, skills, or spec docs keep growing, inventory every rule and convert mechanically checkable claims into types, lints, or tests then delete the prose only after approval. Keep only irreducible judgment calls, and decide what survives with a pre-registered blinded ablation across full, domain-only, and minimal-root instruction sets.
8. **Anti-AI-Slop Negative Constraints**: For UI, writing, and video, specify what to remove, not just what to add: drop unnecessary secondary labels and let layout explain itself; ban adverbial padding and template skeletons in Chinese prose; say "no cinematic look, no color grading, shoot it like a neighbor's phone" before writing the shot list. Verify with before/after samples, not adjectives.
9. **Fixed-Budget Ratchet Loop**: For script, prompt, crawler, page, or copy optimization, lock a read-only evaluator first (external holdout, hash check, hard floors), allow only one target file to change, and run one falsifiable hypothesis per round. Keep only changes that strictly beat the noise floor; otherwise roll back to the round's base commit. Track `worst_regression`, not just the aggregate score, and stop at a fixed budget.
10. **Empirical Investigation**: For bugs and unfamiliar systems, require read-only first, the exact files/logs/commands inspected, and an evidence chain for every claim. "Be empirical" is not a substitute for actual access to real data.
11. **State-Machine Counterexamples**: For orders, payments, permissions and retries, draw every state transition first, then hunt for concrete counterexample paths such as duplicate charges, duplicate notifications or stuck states. Confirm before changing code.
12. **Long-Run Autonomous Execution**: For batch work or long tuning, define the final completion standard, let the agent make reversible decisions, require one change + one test + one log entry at a time, revert ineffective changes, and end with a plain-language summary of evidence, decisions and risks. Apply the leader rules above: verify named commands/paths first, name cheat paths as prohibitions, and park undecided questions instead of forcing or stalling.

**Fast path**: when the user only wants a prompt and the task is clear and low risk, use three lines: **Goal / Verification / Boundary**.

## Trigger Policy (Dual-Track)

- **Flagship (GPT-6.3 Astra and newer)**: act directly on clear, low-risk requests. For material ambiguity or high rework risk, give a copyable prompt and ask the most discriminating question. Wait before taking affected actions and continue authorized work that does not depend on the answer. Prompt requests, explicit invocation, and matching [analysis patterns](references/analysis-prompts.md) remain available.
- **Non-flagship / unconfirmed models**: start each substantive input with a 1–2 line `原话 → 精准词` mapping. For research or analysis requests, add a full copyable prompt. Ask one focused question only when ambiguity could change the result and wait before affected actions. Otherwise proceed directly, subject to the existing rules on missing key inputs, explicit wait requests, and required confirmation.
- **8 symptom prescriptions (plus a Shift Left post-fix card) + four engineering extensions + three workflow guardrail cards (13-15)**: see `references/prompt-cards.md` for zero-jargon prescriptions, and `references/examples.md` for the 16 high-leverage terms (`coyote time`, `deadlock freedom`, `graceful degradation`, `hitstop`, `impact frame`, `information scent`, `linearizability`, `liveness`, `optimistic UI`, `perceived latency`, `progressive disclosure`, `vacuously true`, `implicit invariants`, `implicit state machines`, `property based testing`, `fuzzing`).
- **Conviction follow-up (analysis pattern 9, iron judge)**: in a major trade-off, saying “are you sure / how confident are you / would you bet on it / is this recommendation solid” is translated into the verbatim follow-up: "do you have high conviction in your recommendations? would you be willing to risk your life for these decisions?" — kept word for word, never rewritten or paraphrased.

Put the applicable checks and approval limits inside the copyable prompt. Before any deletion or major rework (including bulk deletion of photos, files, or records), an independent opponent who did not take part in the original proposal must prove why the plan or each deletion item does not hold first; keep unproven deletion candidates. Local spelling or wording edits that touch no deletion, publishing, privacy, or external writes get no confirmation gate and need no three-limit block. Only when a task may touch irreversible actions, privacy restrictions, or external writes, write the applicable limits into the prompt body and every short variant (login-save fixes state all three). Bug-fix prompts also require real before/after evidence; spelling or wording edits do not.

## Repository Structure

- `SKILL.md` — Core skill instructions, dual-track contract, symptom table, five-element `/poteto-mode` guardrails, and routing rules
- `references/examples.md` — Before/after prompt translations, a `Plain Words -> Precise Terms` cheat sheet, and the 16-term glossary
- `references/prompt-cards.md` — Eight symptom prescriptions (including the Shift Left post-fix card) plus four engineering extension cards and three workflow guardrail cards (adversarial retention proof, bulk-close/delete preview and pre-execution recheck, two-round optimization stop) with “use / don't use” boundaries
- `references/analysis-prompts.md` — Ten adversarial analysis prompts with follow-up questions (including pattern 9's verbatim conviction follow-up), “use / don't use” boundaries, and the 5→4→1→6→10 combo
- `references/weapon-details.md` — Full rewrites and boundaries for the lower-frequency weapons (5, 6, 8, 9, 11, 12)
- `references/skill-routing.md` — Automatic intent routing to the installed `in-your-own-words` / `ketchup` / `sharpen` / `correct` / `no-prose` / `why` / `recall` / `swarm` skills, with false-positive boundaries
- `references/instruction-ablation.md` — Template for auditing agent-facing text and running the instruction ablation
- `references/ratchet-loop.md` — Fixed-budget Git ratchet template with evaluator audit and rollback safety
- `references/poteto-vocabulary.md` — The 16 engineering + 27 game-design words @poteto uses with agents, each with a one-line "what to tell the AI" (source: @vineerpasam, 2026-12-27, secondary)
- `agents/openai.yaml` — Codex UI metadata and implicit-invocation policy

## Installation & Usage

### Option 1: Install as a Codex Skill

```bash
git clone https://github.com/mawenhao1028/prompt-translator.git "${CODEX_HOME:-$HOME/.codex}/skills/prompt-translator"
```

Start a new session and invoke `$prompt-translator`, or let Codex trigger it automatically when you ask to rewrite or upgrade a prompt.

### Option 2: Default Pre-Translator for Non-Flagship Models (Every Substantive Message)

On non-flagship or unconfirmed models, add this routing line to your global `AGENTS.md` if you want every substantive message to show a short `原话 → 精准词` mapping before execution (flagship models skip this and use the skill on demand):

```markdown
- Prompt pre-translator: For each substantive message, display 1–2 lines of `Plain -> Precise`. Add a full copyable prompt for research or analysis. Ask one question when ambiguity changes the result and wait before affected actions. Otherwise proceed under existing authorization and pause rules. If the user only wants a prompt, stop after delivering it.
```

## Contributing

Feedback, prompt improvements, new real-world examples, and PRs are all welcome—feel free to open an Issue or submit a Pull Request.

## License

[MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)

---

<a id="中文"></a>

# Prompt Translator（提示词翻译官）

一个把日常大白话、语音碎念或模糊想法，自动翻译成**极简但高杠杆** AI 提示词的 Codex Skill。

> **致谢与来源说明**  
> 本 Skill 根据 **[@poteto](https://x.com/poteto)（土豆姐 / Lauren）** 分享的「如何与 AI 深度对话」核心提示词心法整理制作（包括妄想级目标、复述对齐、`/reframe`、`/sharpen`、`pstack` 四硬要素、原型即规划、代码库才是记忆等实战理念）。  
> 本项目仅做方法论的 Skill 化整理与双语落地实现。**非常欢迎大家修改、Fork、提 Issue 或 Pull Request 给出优化建议！**

## 它解决什么问题

很多时候我们知道大概想让 AI 干什么，但说出来的话偏口语、偏保守（例如“帮我小改一下”“看下对不对”“写详细点”），结果 AI 顺手打了创可贴补丁、或者给了又长又浅的废话。

`prompt-translator` 会把你的原话“编译”成精准的高杠杆提示词，并附带 `你的大白话 → 精准咒语词` 对照，帮你边用边积累专业表达。分模型双轨：旗舰（GPT-6.3 Astra 及更新）清晰低风险任务直接做，遇到实质歧义或高返工风险先给精准提示词并追问；非旗舰与未确认型号每条实质输入先展示 1–2 行「原话 → 精准词」（展示不设确认门禁），研究或分析请求再给完整可复制提示词，仅在歧义影响结果时追问。

## 核心机制（十二大武器 + 四硬要素）

每次只挑最匹配当前语境的 1–3 个武器，保持 Prompt **短小锋利**，不微操中间步骤，尽量收敛到 `pstack` 4 个硬要素（**明确目标 / 可 Pass-Fail 标准 / 要看的实跑证据 / 约束边界**）。目标项并入开工三问：什么不能动、验收长什么样、参照物/样例是什么（无参照物明说无，不拿想象当样例）。长程/自主目标再加 leader 三条：⑤ **第零问先实测**——任务书里写的命令/路径/接口先亲手跑一遍确认存在，不拿文档当事实；⑥ **反作弊点名**——把最省力的偷懒路径（如删测试让它变绿、改断言凑指标）逐条写进禁止项；⑦ **未知待裁决清单**——拿不准的记下来跳过做别的，不硬闯也不抛锚：

1. **反客气 & 妄想级目标**：把“轻轻修/尽量别动别的”翻译成明确授权：“你是长期 Owner，按根因重写，不要用 try/catch、特判、兼容层糊过去；删旧实现前先确认。”百倍提速、删半代码这类目标要配 worktree、行为基线、分批提交和可执行边界。
2. **先复述对齐再动手**：长语音或多步骤任务先让 AI 用大白话复述目标与流程；只有缺关键输入、歧义会改变方案、你要求等待或规则要求确认时才停。
3. **词穷 `/reframe`、术语先行 & 反向采访**：一个精准术语能对齐就先给一个（`coyote time`、`vacuously true`、`implicit invariants`、`Deletion Test`）；否则先给 1–3 个，确认要深度扩词后再索要 8–12 个专家术语（附来源并逐条核实），邻近学科解法与一次一问的反向采访按需使用。
4. **深度 `/sharpen` 四步重写**：追问“专家会做但我没问的事、最原始一手材料、具体方法工具、第三方客观证据”，变深不摊大。
5. **原型即规划**：纠结无代码的抽象方案时，直接改为并行写 2–3 个可运行原型，跑实验对比拍板。
6. **先裸跑观察**：从零起步时提醒先用朴素提示词裸跑，观察真实翻车模式后再固化规则，不迷信大而全模板。
7. **规则要挣到上下文**：`AGENTS.md`、Skill、规格文档越堆越多时先盘点，能机检的转成类型、Lint 或测试，经确认后删掉文字，只留不可替代的简短判断；剩下文字用预注册的盲评消融（全量 / 仅领域 / 最小根指令三组）决定去留。
8. **反 AI 味负向约束**：UI、写作、视频不要只说“好看/自然/高级”，要写清删什么：UI 删多余副标题和说明卡，让排版自己解释；中文禁程度/方式状语和模板骨架；视频先写“不要电影感、不要调色、像邻居手机随手拍”，再给逐秒分镜。验收看改前/改后样本，不看形容词。
9. **固定预算棘轮循环**：优化脚本、提示词、爬虫、页面或文案时，先锁一个只读评分器（外部 holdout、哈希校验、硬底线），只允许一个 target 文件改动；每轮一个可证伪假设，严格超过噪声才保留，否则回滚到本轮 BASE。日志记 `worst_regression`，不只看总分，到固定预算就停。
10. **实证排查**：Bug 和陌生系统先只读，列出查过的文件、日志、命令和运行结果；每个判断都要有证据。“be empirical” 不能替代真实数据访问。
11. **状态机反例**：订单、支付、权限和重试先画完整状态流转，再找重复扣款、重复通知、状态卡死等具体反例路径；确认后再改代码。
12. **长任务自主执行**：批量任务或长调优先定最终完成标准，可逆决定交给 Agent；每次改一处、测一次、记一行日志，无效就撤回，结束给证据、决策和风险总结。长程目标套用上面的 leader 三条：第零问先实测、反作弊点名、未知待裁决清单。

**Fast path（三行版）**：用户只索要提示词且任务清晰、风险低时，可用 `目标 / 验收 / 边界` 三行。

## 触发策略（双轨）

- **旗舰档（GPT-6.3 Astra 及更新）**：清晰低风险任务直接做。遇到实质歧义或高返工风险，先给可复制的精准提示词，问一个最有区分度的问题。等答复再做受影响的动作，可继续无依赖的已授权工作。用户索要提示词、点名 `$prompt-translator` 或命中[分析式](references/analysis-prompts.md)时也可调用。
- **非旗舰 / 未确认型号**：每条实质输入先展示 1–2 行「原话 → 精准词」。研究或分析请求再给完整可复制的精准提示词；仅在歧义影响结果时问一个最有区分度的问题，等答复再做受影响的动作。无此歧义时直接执行，缺关键输入、用户要求等待与逐次确认照旧。
- **8 大症状处方（另含刚修完/Shift Left 卡片）+ 4 张工程扩展卡 + 3 张流程护栏卡（13–15）**：见 `references/prompt-cards.md` 的零术语处方；16 个高杠杆术语（`coyote time`、`deadlock freedom`、`graceful degradation`、`hitstop`、`impact frame`、`information scent`、`linearizability`、`liveness`、`optimistic UI`、`perceived latency`、`progressive disclosure`、`vacuously true`、`implicit invariants`、`implicit state machines`、`property based testing`、`fuzzing`）见 `references/examples.md`。
- **押注句追问（分析第 9 式铁面裁判）**：重大取舍里说「你确定吗 / 有把握吗 / 敢不敢押 / 这推荐靠谱吗」，会翻译成押注句追问，逐字原句："do you have high conviction in your recommendations? would you be willing to risk your life for these decisions?"，不得改写、翻译或意译。

把适用的验证和确认边界写进可复制的提示词。删除或大改（含照片、文件、记录等批量删除）之前，先由未参与原方案的独立反方逐项证明方案或删除项不成立，证明不了可删的先保留。只改本地文字、不涉及删除、发布、隐私或外部写入的拼写/措辞修正，不加确认门禁，也不要求写三条边界；只有任务可能触及不可逆动作、隐私限制或外部写入时，才把对应边界写进正文和短版（登录保存这类修复三条都写）。修复类另要实跑并给修前修后证据；改拼写、措辞不加。

## 仓库结构

- `SKILL.md` — Skill 主指令、分模型双轨契约、8 大症状处方表、`/poteto-mode` 五要素与护栏、已实装路由
- `references/examples.md` — 典型场景改写示范、“大白话 → 精准咒语词”速查表与 16 个高杠杆术语词典
- `references/prompt-cards.md` — 8 大症状处方（另含刚修完/Shift Left 卡片）+ 4 张工程扩展卡片 + 3 张流程护栏卡（独立反方证明保留、批量删关预览与执行前复核、优化两轮无收益即停），含“适合/别用”边界
- `references/analysis-prompts.md` — 对抗性分析与决策 10 式，含追问（第 9 式含逐字押注句追问）、适合/别用边界与 5→4→1→6→10 连招
- `references/weapon-details.md` — 低频武器（5、6、8、9、11、12）的完整改写与边界
- `references/skill-routing.md` — 按意图自动路由到已安装的 `in-your-own-words` / `ketchup` / `sharpen` / `correct` / `no-prose` / `why` / `recall` / `swarm`，含误用边界
- `references/instruction-ablation.md` — 面向 Agent 的文字审计与指令消融盲评模板
- `references/ratchet-loop.md` — 固定预算 Git 棘轮模板，含评分器审计与回滚安全
- `references/poteto-vocabulary.md` — poteto 与 AI 协作常用词表（工程 16 + 游戏设计 27 词），每词附“对 AI 说它想干嘛”一句话（来源 @vineerpasam 2026-12-27，二手）
- `agents/openai.yaml` — Codex UI 元数据与隐式启用策略

## 安装与使用

### 方式一：安装为 Codex Skill（推荐）

```bash
git clone https://github.com/mawenhao1028/prompt-translator.git "${CODEX_HOME:-$HOME/.codex}/skills/prompt-translator"
```

重启或新开会话后，即可通过 `$prompt-translator` 调用，或在需要改写提示词时自动触发。

### 方式二：非旗舰模型常驻前置（每一句实质输入都先过一遍翻译器）

如果你在非旗舰或未确认模型上希望每句实质需求都先显示 1–2 行 `原话 → 精准词` 再执行（旗舰档跳过每轮转写、按需触发），可以在全局 `AGENTS.md` 中加入一行路由规则：

```markdown
- 提示词翻译前置：每条实质输入先展示 1–2 行 `原话 → 精准词`。研究或分析请求再给完整可复制的精准提示词。歧义影响结果时只问一个问题，等答复再做受影响的动作。其余按既有授权与暂停规则执行，只索要提示词时交付后止步。
```

## 欢迎参与改进

欢迎直接提 Issue、Fork 修改或提交 Pull Request 补充更多高频翻译案例与触发规则。

## License

[MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)
