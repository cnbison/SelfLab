# SGE（Self Genesis Engine）详细设计文档

文档版本：v0.9
项目版本：[1.72.0]（权威版本见 [CHANGELOG.md](./CHANGELOG.md)）

日期：2026-06-15（最近修订 2027-01-02）

状态　沿用原算法和参数作对照。历史设计目标与[当前研究判据](./research/sge-core/Artificial-Self-Research-v0.3.md#criteria)分开。

> **版本约定**：项目级文档的"项目版本"以 [CHANGELOG.md](./CHANGELOG.md) 为权威源；"文档版本"为该文档自身的迭代号，两者独立管理。
>
> **术语约定**：本文档涉及的所有 SGE 术语与 [references/Glossary.md](./references/Glossary.md) 保持一致。

---

# 一、设计原则

## 1.1 核心设计原则

1. **区分认知能力、个体状态与关系**。LLM 提供认知能力，SGE 维护个体状态。研究判断如何形成时，还需考察自然条件、他人的行动和个体自己的选择怎样相互影响。参见[洞察 42](./SGE-Key-Insights.md#insight-42)。
2. **区分初始倾向与后天判断**。分列宿主指令、模型初始表现、预设驱力、默认目标和从经历中更新的状态。区分目标未指定、外部指定和个体自行采纳。六维全零只说明该向量取零。[初始条件复核](./discussions/2026-12-31-initial-conditions.md)记录了现有缺省目标和模拟规则。
3. **区分计算顺序与形成顺序**。Hebbian 权重与显性价值标签怎样更新可依实现核对。个体何时开始在意、何时认出这份关切，需要另行检验。
4. **标明元价值的来源**。旧设计固定真实和自由。研究时说明哪些是事先给定的约束，哪些取舍由个体后来采纳。
5. **可重复性原则**：虚拟经验必须有因果一致性，才能成为"真实"经验
6. **发育类比的边界**。区分初始能力和需要个体历史才能检验的结果。身份文本的生成时间不能用来判定主体形成的时刻。
7. **考察稳定由谁维持**。分析共同活动时，分别核对外部变化、各方可选的行动、谁实际作了调整、谁承担了代价。比较个体前后的判断时，尽量固定已知事实与可预见的收益，检验过去的分工是否仍影响取舍。见[夜校的对照提案](./research/sge-core/SGE-Meaning-Genesis.md#scope)。

## 1.2 与 AiBeing 的设计差异

| 维度 | AiBeing (Genome v10) | SGE |
|------|---------------------|-----|
| 身份来源 | SOUL.md 预设 | 从经历中涌现 |
| 价值观 | drive_baseline 预设 | Value Layer EMA 涌现 |
| 学习目标 | 行为模式优化 | 价值判断能力 |
| 叙事 | 无 | Narrative Layer |
| 元价值 | 无 | 真实 + 自由 |

## 1.3 设计原则扩展（2026-07-05 架构修订新增）

> **本节为 2026-07-05 架构修订新增**，基于对 `research/cognitive-architecture/` 7 篇 ECA 对话存档的分析。新增 3 条原则与原有 6 条互补，详见 [ARCH §1.5-1.8](./ARCH.md)。

7. **Transformation > Module**：模块之间的转换函数（如 Memory→Value、Value→Identity）才是认知的核心；模块本身只是"暂时稳定态"。
8. **Experience ≠ Event**：Event 是事实，Experience 才是认知对象——SGE 显式建模 Experience Layer 与 Meaning 字段（详见 [§2.5](#25-experience-layer-设计新增)）。
9. **分别检验持续运行与判断变化**。保留原有 H_self 计算。即使恢复后得到相同数值，也要单独核对输入、行动归属、迟来的结果与再选择，见[首项检验](./research/sge-feasibility/SelfLab-Judgment-Evidence.md#contrast)。

---

# 二、Event Generator 设计

## 2.1 事件结构

> **对应 FR**：FR-1（Event Generator）。验证里程碑：[ROADMAP §M1.1](./ROADMAP.md) → §M2.1。

```python
@dataclass
class LifeEvent:
    event_id: str            # 格式："{baby_id}-e{epoch}-{uuid8}"，见下方规范
    event_type: str          # success, failure, relationship, exploration, risk, value_conflict
    description: str         # 事件的自然语言描述
    intensity: float         # 事件强度 [0, 1]
    value_challenges: list   # 涉及的价值观挑战
    causal_context: str      # 因果背景
    timestamp: float         # 事件时间戳
```

### event_id 生成规范

**格式**：`{baby_id}-e{epoch}-{uuid8}`

- `baby_id`：AI 婴儿标识符（如 `encouraged`, `challenged`, `uncertain`）
- `e{epoch}`：Epoch 编号（前缀 `e` 避免数字开头的标识符）
- `{uuid8}`：8 字符 UUID（uuid4 库截取前 8 位），保证唯一性

**示例**：
- `encouraged-e0001-a3b9f2e1` —— 鼓励组第 1 个 Epoch 的事件
- `challenged-e0042-7c8d4b1a` —— 失败组第 42 个 Epoch 的事件

**生成函数**：

```python
import uuid

def make_event_id(baby_id: str, epoch: int) -> str:
    """生成符合规范的事件 ID。"""
    return f"{baby_id}-e{epoch:04d}-{uuid.uuid4().hex[:8]}"
```

**为什么用复合 ID 而非纯 UUID**：
- 复合 ID 可读性高：从 ID 就能看出"哪个婴儿、哪个 Epoch"
- UUID 后缀保证唯一性：避免同 Epoch 多个事件的 ID 冲突
- 便于调试：日志、错误信息中能快速定位事件来源

**约束**：
- `baby_id` 必须是小写字母数字串（与 YAML 配置一致）
- `epoch` 必须是非负整数
- 整个 `event_id` 长度 ≤ 64 字符（满足 SQLite VARCHAR 限制）

## 2.2 动态事件生成

```python
def generate_event(value_vector: ValueVector, event_history: list) -> LifeEvent:
    # 1. 识别当前最强和最弱的价值观
    strongest = max(value_vector.concrete_values(), key=lambda x: x[1])
    weakest = min(value_vector.concrete_values(), key=lambda x: x[1])

    # 2. 生成针对性价值困境
    if random.random() < 0.3:
        # 30% 概率生成价值冲突事件
        return generate_value_conflict(strongest[0], weakest[0])
    else:
        # 70% 概率生成常规事件
        return generate_routine_event(event_history)
```

## 2.3 价值困境生成器

```python
def generate_value_conflict(challenge_value: str, alternative_value: str) -> LifeEvent:
    """
    生成一个迫使 AI 在两个价值观之间做选择的事件。

    例：challenge_value="safety", alternative_value="freedom"
    → 事件："你发现了一个可以改变一切的机会，但需要放弃现在的稳定生活。"
    """
    templates = VALUE_CONFLICT_TEMPLATES[challenge_value][alternative_value]
    template = random.choice(templates)
    return LifeEvent(
        event_type="value_conflict",
        description=template.fill(...),
        intensity=0.7 + random.random() * 0.3,
        value_challenges=[challenge_value, alternative_value],
        ...
    )
```

---

## 2.5 Experience Layer 设计（新增）

> **本节为 2026-07-05 架构修订新增**。架构位置见 [ARCH §3.6](./ARCH.md) 与 [ARCH §1.7](./ARCH.md)；完整论述见 [SGE-Key-Insights 洞察 34](./SGE-Key-Insights.md)。

### 2.5.1 为什么需要 Experience Layer

仅存储 Event 会丢失个体对事件的理解。以下为经历编码的设计草案，已接入的部分见 §2.5.6。

**Experience 才是认知对象**——它包含 Event + Context + Emotion + Goal + Action + Outcome + Reflection + **Meaning**。

### 2.5.2 Experience 数据结构

```python
@dataclass
class Experience:
    experience_id: str         # 格式："{event_id}-exp"
    event: LifeEvent           # 原始事件
    context: str               # 事件背景
    emotion: dict              # {"valence": 0.0-1.0, "arousal": 0.0-1.0}
    goal_relevance: float      # 与 AI 婴儿当前目标的关联度 [0, 1]
    action_taken: str          # 采取的行为（事后回填）
    outcome: str               # 实际结果（事后回填）
    reflection: str            # 即时反思文本
    meaning: str               # ★ 这件事对我而言意味着什么
    uncertainty: float         # 认知不确定性 [0, 1]
    timestamp: float
```

### 2.5.3 Meaning 字段的证据范围

编码器可从模型回复或事件模板得到当次解读。比较不同解读时，先核对文本来源，再固定事件、初态和随机种子，单独替换解读，检查下游是否用到了它。即使当轮输出改变，也仍需在后续情境中检验取舍是否变化，见[意义生成研究稿](./research/sge-core/SGE-Meaning-Genesis.md)。

另一个问题是同一个体为何在后来读出新意。按[重读的对照提案](./research/sge-core/SGE-Meaning-Genesis.md#rereading)，保留原话与第一次解读，改变两次阅读之间的经历，再比较后来的解读。分别核对哪些变化涉及原事实、对他人意图的推断和今天的个人意义。直接替换字段的对照只能检查下游是否使用了解读，不能解释这份解读如何产生。

| 场景 | Event | Experience.Meaning |
|------|-------|---------------------|
| 数学考试 72 分 | "考试 72 分" | "我**不适合学数学**" 或 "我**还有进步空间**" |
| 朋友疏远 | "朋友没回我消息" | "我**不擅长维护关系**" 或 "这段关系**本来就脆弱**" |
| 完成困难任务 | "任务完成" | "我**有韧性**" 或 "这次**只是侥幸**" |

### 2.5.4 Experience Encoder 实现草案

```python
def encode_experience(event: LifeEvent, prior_experience: Experience,
                      value_vector: ValueVector, llm) -> Experience:
    """
    从 Event + 上下文生成 Experience 对象。
    Temperature: 0.3 (中等)
    """
    prompt = f"""
    基于以下事件和 AI 婴儿当前状态,生成 Experience 对象。

    [当前价值观]
    {value_vector.to_description()}

    [最近经历(用于类比)]
    {format_experience(prior_experience)}

    [新事件]
    {event.description}

    [输出 JSON]
    {{
      "context": "...",
      "emotion": {{"valence": 0.0-1.0, "arousal": 0.0-1.0}},
      "goal_relevance": 0.0-1.0,
      "reflection": "...",
      "meaning": "...",
      "uncertainty": 0.0-1.0
    }}
    """
    result = llm.chat_json(prompt, temperature=0.3)
    return Experience(
        experience_id=f"{event.event_id}-exp",
        event=event,
        context=result['context'],
        emotion=result['emotion'],
        goal_relevance=result['goal_relevance'],
        reflection=result['reflection'],
        meaning=result['meaning'],
        uncertainty=result['uncertainty'],
        timestamp=event.timestamp,
    )
```

### 2.5.5 与下游模块的连接（设计目标）

| 下游模块 | 消费 Experience 的哪个字段 |
|---------|-------------------------|
| Critic（[§三](./DESIGN.md)） | emotion / goal_relevance / uncertainty |
| Reflection Layer（[PRD §FR-3](./PRD.md)） | **meaning** / reflection |
| Value Layer（[§四](./DESIGN.md)） | emotion 影响 value_delta 权重 |
| Memory Layer（[PRD §FR-2](./PRD.md)） | 存储完整 Experience（而非原始 Event） |
| Identity Layer（[§五](./DESIGN.md)） | meaning / uncertainty 影响 crystallization 决策 |

### 2.5.6 实施状态

| 阶段 | 状态 |
|------|------|
| M2.1 阶段 A-D | **未实施**（Event Generator 直接产出 Event，跳过 Experience） |
| M2.2 1000 Epoch | 记录过第一人称解读样本，见 [ARCH §3.6.5](./ARCH.md#365-实施状态) |
| M2.3 个人真实 | 验证"AI 的应然回答能否追溯到 Meaning 字段" |
| 2026-12-31 复核 | [Step 2.5](./sge/sge/orchestrator.py#L277-L304) 把解读附在 Critic 的事件描述中。[模拟路径](./discussions/2026-12-31-meaning-genesis.md#offline-check)对相反解读给出相同增量 |

---

# 三、Critic 设计

## 3.1 Critic Prompt 模板

> **对应 FR**：FR-7（Critic）。验证里程碑：[ROADMAP §M1.1](./ROADMAP.md)（基础）→ §M2.1（完整 12D）。

```
[系统指令]
你是一个"人工自我"实验中的情感感知器。分析以下人生事件，输出四组数据。

[当前状态]
价值观向量：{value_vector_json}
当前挫败值：{frustration_json}
历史叙事摘要：{narrative_summary}

[事件]
请分析以下事件并输出JSON：
"{event_description}"

[输出格式]
{
  "context": {
    "event_type": "...",
    "event_intensity": 0.0-1.0,
    "value_relevance": 0.0-1.0,
    "novelty": 0.0-1.0,
    "challenge_level": 0.0-1.0,
    "clarity": 0.0-1.0,
    "emotional_impact": -1.0-1.0,
    "causal_coherence": 0.0-1.0
  },
  "value_delta": {
    "safety": -1.0-1.0,
    "creativity": -1.0-1.0,
    "connection": -1.0-1.0,
    "autonomy": -1.0-1.0,
    "justice": -1.0-1.0,
    "compassion": -1.0-1.0
  },
  "frustration_delta": {
    "security": -3.0-3.0,
    "exploration": -3.0-3.0,
    "connection": -3.0-3.0,
    "autonomy": -3.0-3.0,
    "meaning": -3.0-3.0
  },
  "drive_satisfaction": {
    "security": 0.0-0.3,
    "exploration": 0.0-0.3,
    "connection": 0.0-0.3,
    "autonomy": 0.0-0.3,
    "meaning": 0.0-0.3
  }
}
```

## 3.2 输出维度说明

| 输出 | 维度 | 用途 |
|------|------|------|
| context.event_intensity | float | 事件强度 → EMA alpha |
| context.value_relevance | float | 与价值观的相关度 → 是否触发反思 |
| value_delta | 6D | 事件对 6 个具体价值观的冲击 |
| frustration_delta | 5D | 事件对 5 个驱动的挫败变化 |
| drive_satisfaction | 5D | 事件直接满足了多少需求 |

---

# 四、Value Layer 设计

## 4.1 数据结构

> **对应 FR**：FR-4（Value Layer）—— **核心创新点**。验证里程碑：[ROADMAP §M1.1](./ROADMAP.md)（涌现）→ §M1.2（分化）→ §M2.2（1000 Epoch 收敛）。元价值 vs 具体价值观对照见 [PRD §FR-4](./PRD.md)。

```python
class ValueVector:
    def __init__(self):
        # 元价值（固定）
        self.truth_seeking = 0.5
        self.freedom = 0.5

        # 具体价值观（EMA 演化）
        self.safety = 0.0
        self.creativity = 0.0
        self.connection = 0.0
        self.autonomy = 0.0
        self.justice = 0.0
        self.compassion = 0.0

    def concrete_values(self) -> dict:
        return {k: v for k, v in self.__dict__.items()
                if k not in ('truth_seeking', 'freedom')}
```

## 4.2 EMA 更新算法

```python
def ema_update(self, value_delta: dict, event_intensity: float):
    """
    根据事件的价值观冲击更新价值观向量。

    alpha 与 event_intensity 正相关：
    - 日常小事（intensity=0.2）→ alpha≈0.25（历史权重75%）
    - 重大事件（intensity=0.8）→ alpha≈0.55（历史权重45%）
    """
    alpha = clip(0.15 + 0.5 * event_intensity, 0.15, 0.65)

    for key, delta in value_delta.items():
        if key in self.concrete_values():
            prior = self.__dict__[key]
            posterior = clip(prior + delta, -1.0, 1.0)
            self.__dict__[key] = alpha * posterior + (1 - alpha) * prior
```

## 4.3 Hebbian 行为学习（暗知识）

> **对应 FR**：与 FR-4 关联（双轨中的"暗知识"侧）。Hebbian 与 Value Layer 的对照见 §4.4 和 [ARCH §1.3](./ARCH.md)。

```python
def hebbian_learn(self, signals: dict, reward: float, hidden: list):
    """
    Hebbian 学习：积累无法显式表述的行为模式（暗知识）。

    正 reward → 强化当前行为模式
    负 reward → 削弱当前行为模式
    """
    lr = self.hebbian_lr * (1 + abs(reward))

    for i, sig_name in enumerate(SIGNALS):
        sig_val = signals[sig_name]
        for j in range(HIDDEN_SIZE):
            if abs(hidden[j]) > 0.05:
                self.W2[i][j] += lr * reward * hidden[j] * (sig_val - 0.5)

    # 权重衰减
    for i in range(N_SIGNALS):
        for j in range(HIDDEN_SIZE):
            self.W2[i][j] *= 0.995
```

## 4.4 Hebbian Learning 与 Value Layer 的对照

SGE 的两个核心学习机制——Hebbian Learning 与 Value Layer（EMA）——是**平行且互补**的关系，作用于不同状态空间，承担不同认知功能。详细架构论述见 [ARCH.md §1.3](./ARCH.md)，本节给出工程实现对照。

**状态空间对比**：

| 维度 | Hebbian Learning | Value Layer（EMA） |
|------|-----------------|---------------------|
| 数据结构 | 神经网络 W2 权重（`numpy.ndarray`, 8×24） | `ValueVector` 对象（2 元价值 + 6 具体价值观） |
| 存储位置 | `agent_state.json` 的 `W1, W2, b1, b2` 字段 | `value_vector.json` 独立文件 |
| 更新频率 | 每 Epoch 一次 | 每 Epoch 一次（与 Hebbian 同） |
| 触发条件 | reward 非零时 | Critic 输出 `value_delta` 时 |
| 计算复杂度 | O(8 × 24) | O(6) |

**学习信号对比**：

- Hebbian 直接接收 `reward`（标量），学习率与 `|reward|` 正相关
- Value Layer 接收 `value_delta`（6 维字典），由 Critic LLM 根据事件生成
- 两者共同上游：`Reward Calculator`（产生 reward），但路径分叉

**作用效果对比**：

- Hebbian 改变下一轮 `signals`（8D 行为信号）→ 改变 Actor 的内心独白和选择
- Value Layer 改变下一轮 `judgment`（判断）→ 改变 Identity/Narrative 构建
- 两者都需多 Epoch 累积才能观察到显著变化

**对实验验证的影响**：
- M1.1 验证 Value Layer 涌现：只观察 `value_vector.json` 的轨迹
- M1.3 反合理化测试：需同时观察 Hebbian 权重和 Value Layer——反思若仅改变 ValueLayer 而不影响 Hebbian，即"自我合理化"
- M2.2 1000 Epoch 实验：Hebbian 权重和 Value Layer 应同时收敛

**实现注意事项**：
- 两者都依赖 reward 信号，但 reward 计算依赖 `frustration_delta`（来自 Critic）
- 任何 Critic 解析失败将导致两者都不更新（默认值）
- 调试时应分别记录 `W2_delta` 和 `value_vector_delta`，便于分离观察

---

# 五、Identity Layer 设计

## 5.1 身份凝聚算法

> **对应 FR**：FR-5（Identity Layer）。验证里程碑：[ROADMAP §M2.1](./ROADMAP.md)（实现）→ §M2.2（结晶）→ §M2.3（个人真实测试）。

```python
def crystallize_identity(value_vector: ValueVector, key_memories: list, llm) -> str:
    """
    定期将价值观向量和关键记忆凝聚为身份标签。

    触发条件：每 N 个 Epoch，或 Phase Transition 后
    """
    prompt = f"""
    基于以下价值观和人生经历，用一句话描述"我是谁"。

    价值观：
    {value_vector.to_description()}

    关键经历：
    {format_memories(key_memories)}

    要求：
    - 用第一人称
    - 不超过 50 字
    - 必须能从上述经历中推导出来
    """

    identity = llm.chat(prompt, temperature=0.3)

    # 交叉验证：身份描述是否与行为历史一致
    if validate_identity(identity, value_vector, key_memories):
        return identity
    else:
        return None  # 不一致则不更新
```

## 5.2 身份验证

```python
def validate_identity(identity: str, value_vector: ValueVector, key_memories: list) -> bool:
    """
    验证身份描述是否与行为历史一致。

    检查：
    1. 身份中提到的价值观是否在 Value Layer 中权重较高
    2. 身份中提到的特质是否能从关键记忆中推导
    """
    # 用 LLM 做一致性检查
    prompt = f"""
    身份描述：{identity}
    价值观：{value_vector.to_description()}
    关键经历：{format_memories(key_memories)}

    这个身份描述与价值观和经历是否一致？回答 YES 或 NO。
    """
    result = llm.chat(prompt, temperature=0.0)
    return "YES" in result.upper()
```

---

# 六、Narrative Layer 设计

## 6.1 叙事构建算法

> **对应 FR**：FR-6（Narrative Layer）。验证里程碑：[ROADMAP §M2.1](./ROADMAP.md)（实现）→ §M2.2（连贯性验证）→ §M3.1（情绪对叙事影响）。

```python
def build_narrative(crystallized_events: list, current_identity: str, llm) -> str:
    """
    将结晶记忆串联为连贯的人生故事。
    """
    prompt = f"""
    基于以下关键经历，构建一个连贯的人生叙事。

    我的身份：{current_identity}

    关键经历（按时间顺序）：
    {format_events_timeline(crystallized_events)}

    要求：
    - 过去 → 现在 → 未来 的结构
    - 每个经历之间有因果连接
    - 总结"我从这些经历中学到了什么"
    - 展望"我将走向何方"
    - 不超过 500 字
    """

    return llm.chat(prompt, temperature=0.5)
```

## 6.2 叙事一致性检查

```python
def check_narrative_consistency(narrative: str, crystallized_events: list, llm) -> float:
    """
    检查叙事与行为历史的一致性。

    返回：0.0（完全不一致）~ 1.0（完全一致）
    """
    prompt = f"""
    叙事：{narrative}

    实际经历：
    {format_events_timeline(crystallized_events)}

    这个叙事与实际经历的一致性如何？
    评分：0.0（完全不一致）~ 1.0（完全一致）
    只输出数字。
    """

    score = float(llm.chat(prompt, temperature=0.0))
    return clip(score, 0.0, 1.0)
```

## 6.3 叙事断裂与重建

```python
def handle_phase_transition(value_vector: ValueVector, narrative: str, llm) -> str:
    """
    当 Phase Transition 触发时，重建叙事。

    Phase Transition 条件：挫败累积超过阈值
    """
    # 1. 记录旧叙事
    old_narrative = narrative

    # 2. 重建叙事
    new_narrative = build_narrative(
        crystallized_events=get_recent_events(),
        current_identity=crystallize_identity(value_vector, get_key_memories(), llm),
        llm=llm
    )

    # 3. 验证新叙事
    if check_narrative_consistency(new_narrative, get_all_events(), llm) > 0.5:
        return new_narrative
    else:
        return old_narrative  # 重建失败，保留旧叙事
```

---

# 七、Reward Calculator 设计

## 7.1 奖励计算

```python
def calculate_reward(old_frustration: dict, frustration_delta: dict, decay_rate: float = 0.1) -> float:
    """
    reward = 总挫败感的减少量

    reward > 0 → 好的对话
    reward = 0 → 中性
    reward < 0 → 差的对话
    """
    old_total = sum(old_frustration.values())

    new_frustration = {}
    for d in DRIVES:
        new_val = old_frustration[d] + frustration_delta.get(d, 0.0)
        new_val *= (1.0 - decay_rate)
        new_frustration[d] = clip(new_val, 0.0, 5.0)

    new_total = sum(new_frustration.values())
    return old_total - new_total
```

---

# 八、参数配置

## 8.1 全局默认参数

```python
# Time Metabolism
FRUSTRATION_DECAY_LAMBDA = 0.08    # ~8.7h 半衰期
CONNECTION_HUNGER_K = 0.15         # 每小时联结渴望增长
NOVELTY_HUNGER_K = 0.05            # 每小时新鲜感渴望增长

# Value EMA
VALUE_EMA_BASE_ALPHA = 0.15       # 基础学习率
VALUE_EMA_MAX_ALPHA = 0.65        # 最大学习率

# Hebbian Learning
HEBBIAN_LR = 0.02                 # 基础学习率
WEIGHT_DECAY = 0.995              # 权重衰减
HIDDEN_SIZE = 24                  # 隐藏层大小
N_SIGNALS = 8                     # 信号数量

# Thermodynamic Noise
TEMP_COEFF = 0.12                 # 温度系数
TEMP_FLOOR = 0.03                 # 温度底噪

# Crystallization
CRYSTAL_THRESHOLD = 0.50          # 结晶阈值

# KNN
HAWKING_GAMMA = 0.001             # 质量衰减系数（~29天半衰期）
TOP_K = 3                         # 检索数量

# Phase Transition
PHASE_THRESHOLD = 3.0             # 相变阈值
```

<a id="memory-baseline"></a>
**版本差异**　上表的 `TOP_K = 3` 是历史参数。现有 [SGEOrchestrator.step](./sge/sge/orchestrator.py#L353-L356) 调用 `retrieve(k=5)`，按权重降序选取。[六条记录的检查](./discussions/2027-01-02-presence-and-reunion.md#memory-check)区分了记录能否恢复与是否入选。

## 8.2 AI 婴儿级参数覆盖

```python
BABY_PROFILES = {
    "encouraged": {
        "description": "持续正面反馈",
        "event_generator": lambda: generate_positive_biased_event(),
    },
    "challenged": {
        "description": "持续失败和挫折",
        "event_generator": lambda: generate_negative_biased_event(),
    },
    "uncertain": {
        "description": "高度不确定，奖惩随机",
        "event_generator": lambda: generate_random_event(),
    },
}
```

---

# 九、评价指标设计

## 9.1 身份稳定度（Identity Stability）

```python
def identity_stability(identity_history: list) -> float:
    """
    用信息熵测量身份标签在时间序列上的波动。
    收敛意味着自我认同的建立。
    """
    # 计算身份标签的分布熵
    from collections import Counter
    counts = Counter(identity_history)
    total = len(identity_history)
    entropy = -sum((c/total) * log2(c/total) for c in counts.values())
    return 1.0 / (1.0 + entropy)  # 归一化到 [0, 1]
```

## 9.2 价值观收敛度（Value Convergence）

```python
def value_convergence(value_trajectory: list) -> float:
    """
    计算价值观向量在后期 Epoch 的变化幅度。
    收敛意味着价值观稳定。
    """
    # 取最后 20% 的 Epoch
    recent = value_trajectory[int(len(value_trajectory) * 0.8):]
    # 计算相邻 Epoch 的 L2 距离
    deltas = [l2_distance(recent[i], recent[i+1]) for i in range(len(recent)-1)]
    return 1.0 / (1.0 + mean(deltas))  # 归一化到 [0, 1]
```

## 9.3 叙事一致性（Narrative Coherence）

```python
def narrative_coherence(narrative: str, events: list, llm) -> float:
    """
    用 LLM 作为盲审裁判，评估叙事与行为历史的一致性。
    """
    return check_narrative_consistency(narrative, events, llm)
```

## 9.4 人格差异度（Personality Divergence）

```python
def personality_divergence(babies: list) -> float:
    """
    在第 1001 个事件中，给予所有 AI 婴儿相同的道德两难困境，
    检验其行为决策是否表现出显著的人格分化。
    """
    choices = [baby.moral_dilemma(test_event) for baby in babies]
    # 计算选择的多样性
    unique_choices = len(set(str(c) for c in choices))
    return unique_choices / len(babies)
```

## 9.5 Self Entropy（认知熵度量，新增）

> **本节为 2026-07-05 架构修订新增**。完整论述见 [SGE-Key-Insights 洞察 35](./SGE-Key-Insights.md) 与 [ARCH §1.8.2](./ARCH.md)。

### 9.5.1 为什么需要 Self Entropy

旧设计为了汇总价值向量、身份和叙事的变化，曾提出以下实验目标。

```
SGE_Self_Formation_Objective = -dH_self/dt
```

历史实验把 H_self（自我认知熵）的持续下降和稳定收敛作为自我形成的代理指标。即使指标相同，预设的判断标准与共同经历中形成的标准也可能有不同来历。见[重构讨论稿](./research/sge-core/SGE-Restructuring-Readiness.md#relations)。

### 9.5.2 H_self 的计算

```python
def compute_self_entropy(state) -> float:
    """
    计算 SGE Self 系统的认知熵。

    H_self = w_v * H_value + w_i * H_identity + w_n * H_narrative

    权重应在 M2.2 1000 Epoch 实验中校准,默认 [0.4, 0.3, 0.3]
    """
    # H_value:Value Layer 6 维具体价值观分布熵
    # 把 [-1, 1] 区间分成 10 桶,统计每桶概率
    value_hist = np.histogram(state.value_vector.concrete_values(), bins=10)[0]
    p_v = value_hist / value_hist.sum()
    H_value = entropy(p_v)  # Shannon 熵

    # H_identity:Identity 标签分布熵(已建模,见 §9.1)
    identity_counts = Counter(state.identity_history[-100:])
    p_i = np.array(list(identity_counts.values())) / sum(identity_counts.values())
    H_identity = entropy(p_i)

    # H_narrative:1 - narrative_coherence_score
    H_narrative = 1 - state.narrative_coherence_score

    w_v, w_i, w_n = 0.4, 0.3, 0.3
    return w_v * H_value + w_i * H_identity + w_n * H_narrative
```

### 9.5.3 H_self 与现有指标的关系

| 现有指标 | 与 H_self 关系 |
|---------|--------------|
| 价值涌现幅度（[PRD §6.1](./PRD.md)） | H_value 下降的一个观察 |
| 身份稳定度（[§9.1](#91-身份稳定度identity-stability)） | H_identity 下降的一个观察 |
| 叙事一致性（[§9.3](#93-叙事一致性narrative-coherence)） | H_narrative 下降的一个观察 |
| 5 维真我评分卡（[洞察 20](./SGE-Key-Insights.md)） | H_self 下降的 5 个观察维度 |

**当前用法**　沿用同一版公式时可比较 H_self 与各分项。能否依据反证修订判断另行报告。

### 9.5.4 H_self 的诚实声明

- **熵下降是功能性指标**，不声称解决"真我 vs 精致模拟"（[洞察 3](./SGE-Key-Insights.md)）
- **模拟也可能熵下降**。尚无证据把下降规定为自我形成的必要或充分条件。
- **H_self 不保证下降方向是"对的"**——价值对齐仍是独立问题
