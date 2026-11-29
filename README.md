# Prompt Translator（提示词翻译官）

一个把日常大白话、语音碎念或模糊想法，自动翻译成**极简但高杠杆** AI 提示词的 Codex Skill。

> **致谢与来源说明**  
> 本 Skill 根据 **[@poteto](https://x.com/poteto)（土豆姐 / Lauren）** 分享的「如何与 AI 深度对话」核心提示词心法整理制作（包括妄想级目标、复述对齐、`/reframe`、`/sharpen`、`pstack` 四硬要素、原型即规划、代码库才是记忆等实战理念）。  
> 本项目仅做方法论的 Skill 化整理与中文落地实现。**非常欢迎大家修改、Fork、提 Issue 或 Pull Request 给出优化建议！**

## 它解决什么问题

很多时候我们知道大概想让 AI 干什么，但说出来的话偏口语、偏保守（例如“帮我小改一下”“看下对不对”“写详细点”），结果 AI 顺手打了创可贴补丁、或者给了又长又浅的废话。

`prompt-translator` 会在你开口后、AI 动手前，先把你的原话“编译”成精准的高杠杆提示词，并附带 `你的大白话 → 精准咒语词` 对照，帮你边用边积累专业表达。

## 核心机制（六大武器 + 四硬要素）

每次只挑最匹配当前语境的 1–3 个武器，保持 Prompt **短小锋利**，不微操中间步骤，尽量收敛到 `pstack` 4 个硬要素（**明确目标 / 可 Pass-Fail 标准 / 要看的实跑证据 / 约束边界**）：

1. **妄想级目标 & 拒绝补丁**：把“小改/先跑通”升级为根因消除、百倍提速、删半代码、属性测试、隐式不变量与反例；重复踩坑建议固化进强类型 / Lint / CI。
2. **先复述对齐再动手**：长语音或多步骤任务加执行前闸门，先让 AI 用大白话复述目标与流程，确认再干。
3. **词穷 `/reframe` & 反向采访**：说不清时先索要 8–12 个专家术语与邻近学科解法重写需求，或让 AI 一次一问反向采访+过例子。
4. **深度 `/sharpen` 四步重写**：追问“专家会做但我没问的事、最原始一手材料、具体方法工具、第三方客观证据”，变深不摊大。
5. **原型即规划**：纠结无代码的抽象方案时，直接改为并行写 2–3 个可运行原型，跑实验对比拍板。
6. **先裸跑观察**：从零起步时提醒先用朴素提示词裸跑，观察真实翻车模式后再固化规则，不迷信大而全模板。

## 仓库结构

- `SKILL.md` — Skill 主指令、常驻前置契约与六大武器路由
- `references/examples.md` — 典型场景改写示范与“大白话 → 精准咒语词”速查表
- `agents/openai.yaml` — Codex UI 元数据与隐式启用策略

## 安装与使用

### 方式一：安装为 Codex Skill（推荐）

```bash
git clone https://github.com/mawenhao1028/prompt-translator.git "${CODEX_HOME:-$HOME/.codex}/skills/prompt-translator"
```

重启或新开会话后，即可通过 `$prompt-translator` 调用，或在需要改写提示词时自动触发。

### 方式二：常驻前置（每一句实质输入都先过一遍翻译器）

如果你希望平时每说一句实质需求，AI 都先显式给出翻译后的提示词再决定确认或执行，可以在你的全局 `AGENTS.md` 中加入一行路由规则：

```markdown
- 提示词翻译前置（常驻显式启用）：除“好/继续/确认”等简短口令外，用户的每一句实质输入都先过一遍 `prompt-translator`，并在回复或动手前显式展示精简的升级版提示词与 `原话 → 精准词`；若只索要提示词则止步，若任务模糊/多步/有风险则先等确认再执行，若明确且低风险则先展示翻译再按该版直接推进。
```

---

## English Summary

**Prompt Translator** is an open-source Codex Skill that compiles plain, vague, or overly modest prompts into short, high-leverage instructions inspired by **[@poteto](https://x.com/poteto)**'s AI prompting practices (ambitious root-cause goals, plain-language restate gates, `/reframe` vocabulary expansion, `/sharpen` 4-step deepening, 4-element `pstack` structure, prototyping-as-planning, and preferring code/type/test constraints over verbose prose rules).

Issues, suggestions, and Pull Requests are warmly welcome!

## License

[MIT](LICENSE)
