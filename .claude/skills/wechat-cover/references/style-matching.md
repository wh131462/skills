# 风格智能匹配

未指定 `style` 参数时，按以下规则从 title + content 中打分，选最高分的风格。

## 关键词词典

每个风格对应一组关键词。命中一次记 1 分，标题命中权重 ×2。

### tech
```
AI, GPT, LLM, 大模型, 算法, 编程, 代码, 程序员, 开发者, 后端, 前端, 全栈,
框架, 源码, 架构, 性能, 调优, 部署, 容器, Docker, K8s, 云原生, DevOps,
TypeScript, Python, Rust, Go, Java, JavaScript, React, Vue, Node,
机器学习, 深度学习, 神经网络, transformer, embedding, RAG, agent,
开源, GitHub, 库, SDK, API, 协议, 工程, 技术, 计算机, 数据结构
```

### finance
```
投资, 理财, 股票, 基金, 债券, 期货, 期权, ETF, 指数, A股, 港股, 美股,
财报, 估值, 市盈率, PE, PB, 现金流, 资产, 负债, 营收, 利润, 毛利,
经济, 通胀, 加息, 降息, 美联储, 央行, GDP, 财政, 货币, 汇率,
商业, 行业, 赛道, 风口, 创业, 融资, 并购, 上市, IPO, 估值, 独角兽,
巴菲特, 索罗斯, 价值投资, 资本, 财富
```

### life
```
生活, 日常, 美食, 餐厅, ���谱, 烹饪, 咖啡, 茶, 酒, 烘焙,
旅行, 旅游, 攻略, 民宿, 酒店, 路线, 城市, 海岛, 山, 自驾,
家, 家居, 装修, 收纳, 整理, 极简, 断舍离, 植物, 宠物, 猫, 狗,
穿搭, 时尚, 美妆, 护肤, 健身, 跑步, 瑜伽, 减肥, 育儿, 亲子,
心情, 治愈, 慢生活, 周末, 假期, 春日, 夏日, 秋日, 冬日
```

### humanity
```
读书, 书评, 书单, 文学, 诗, 散文, 小说, 随笔, 杂文,
历史, 古代, 朝代, 王朝, 文化, 传统, 民俗, 节气, 国学, 古典,
哲学, 思想, 思考, 反思, 批评, 评论, 观察, 洞察,
艺术, 电影, 影评, 音乐, 乐评, 戏剧, 美术, 摄影, 设计史,
人物, 传记, 大师, 先生, 鲁迅, 钱钟书, 木心, 杨绛
```

### bold
```
警告, 危险, 注意, 必看, 重磅, 突发, 揭秘, 真相, 内幕, 黑幕,
拒绝, 别再, 不要, 千万, 立刻, 马上, 已经,
观点, 立场, 态度, 反对, 支持, 撕, 怒, 怼, 硬刚,
独家, 首发, 重要, 紧急, 关键, 致命
```

### minimal
- 默认兜底。当其他所有风格分数都 < 2 时使用。
- 若用户在 title 里加了 emoji 表情或显式说"简约/极简"，也用 minimal。

## 打分流程

```python
def pick_style(title: str, content: str = "") -> str:
    scores = {k: 0 for k in ["tech", "finance", "life", "humanity", "bold"]}
    for style, keywords in DICT.items():
        for kw in keywords:
            if kw in title:
                scores[style] += 2
            if content and kw in content:
                scores[style] += 1
    best, best_score = max(scores.items(), key=lambda x: x[1])
    if best_score < 2:
        return "minimal"
    return best
```

## 边界情况

- **多风格平分**：优先级 `bold > tech > finance > humanity > life > minimal`（情绪强的优先）
- **完全无中文/无关键词**：用 minimal
- **作者是知名 IP**：可在 SKILL.md 流程里允许用户手动覆盖（比如某号一直用 humanity 风格）
- **标题极短（<6 字）**：分数阈值降到 1，否则容易掉到 minimal

## 调整建议

如果发现某类标题总是匹配错（比如"硅谷见闻"匹配到 minimal 而不是 tech），先看看是不是关键词词典覆盖不全，加词通常比改算法更有效。
