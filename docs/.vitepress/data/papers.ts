// 论文清单：唯一数据源，/papers/ 列表页与首页精选共用
export const papers = [
  {
    href: '/papers/attention',
    title: 'Attention Is All You Need',
    titleZh: '注意力就是你所需要的一切',
    authors: 'Vaswani et al.',
    venue: 'NeurIPS 2017',
    year: 2017,
    tags: ['Transformer', 'LLM 基础'],
    status: '已读',
    rating: 5,
    summary: '丢掉 RNN 与卷积，只用注意力，训练更快、效果更好，之后所有大模型的底座。'
  },
  {
    href: '/papers/gpt3',
    title: 'Language Models are Few-Shot Learners',
    titleZh: '语言模型是少样本学习者',
    authors: 'Brown et al.',
    venue: 'NeurIPS 2020',
    year: 2020,
    tags: ['Scaling', 'LLM 基础'],
    status: '已读',
    rating: 5,
    summary: '175B 参数 + 上下文示例，不更新权重就能做新任务，把"提示"变成一种能力。'
  },
  {
    href: '/papers/instructgpt',
    title: 'Training LMs to follow instructions with human feedback',
    titleZh: '用人类反馈让模型听懂指令',
    authors: 'Ouyang et al.',
    venue: 'NeurIPS 2022',
    year: 2022,
    tags: ['对齐', 'RLHF'],
    status: '已读',
    rating: 5,
    summary: 'SFT → 奖励模型 → PPO 三步，1.3B 模型在人类偏好上打赢 175B 原始 GPT-3。'
  },
  {
    href: '/papers/rag',
    title: 'Retrieval-Augmented Generation',
    titleZh: '检索增强生成',
    authors: 'Lewis et al.',
    venue: 'NeurIPS 2020',
    year: 2020,
    tags: ['RAG'],
    status: '已读',
    rating: 5,
    summary: '把参数化记忆和外部文档检索拼在一起，端到端训练，开放域问答显著提升。'
  },
  {
    href: '/papers/self-rag',
    title: 'Self-RAG: Learning to Retrieve, Generate, and Critique',
    titleZh: '自反思的检索增强',
    authors: 'Asai et al.',
    venue: 'ICLR 2024',
    year: 2024,
    tags: ['RAG', '反思'],
    status: '已读',
    rating: 4,
    summary: '用反思 token 决定要不要检索、引用对不对，按需检索比无脑检索更准也更省。'
  },
  {
    href: '/papers/react',
    title: 'ReAct: Synergizing Reasoning and Acting',
    titleZh: 'ReAct：推理与行动协同',
    authors: 'Yao et al.',
    venue: 'ICLR 2023',
    year: 2023,
    tags: ['Agent', '工具调用'],
    status: '已读',
    rating: 5,
    summary: '把"想一想"和"做一步"交替起来，Agent 循环的范式基本就是这篇定下的。'
  },
  {
    href: '/papers/toolformer',
    title: 'Toolformer: LMs Can Teach Themselves to Use Tools',
    titleZh: 'Toolformer：模型自学用工具',
    authors: 'Schick et al.',
    venue: 'NeurIPS 2023',
    year: 2023,
    tags: ['Agent', '工具调用'],
    status: '已读',
    rating: 3,
    summary: '自监督地给文本插入 API 调用并筛选，模型学会在推理时主动调工具。'
  },
  {
    href: '/papers/reflexion',
    title: 'Reflexion: Language Agents with Verbal RL',
    titleZh: 'Reflexion：用语言反思改进智能体',
    authors: 'Shinn et al.',
    venue: 'NeurIPS 2023',
    year: 2023,
    tags: ['Agent', '反思'],
    status: '已读',
    rating: 4,
    summary: '不更新权重，只把失败经验写成文字存起来，下一轮带着教训重试，HumanEval 到 91%。'
  },
  {
    href: '/papers/autogen',
    title: 'AutoGen: Enabling Next-Gen LLM Applications',
    titleZh: 'AutoGen：用多智能体对话搭应用',
    authors: 'Wu et al.',
    venue: 'arXiv 2023',
    year: 2023,
    tags: ['多智能体', '框架'],
    status: '已读',
    rating: 4,
    summary: '把可对话的智能体当积木，用消息驱动编排，支持人参与环，工程化思路清晰。'
  },
  {
    href: '/papers/metagpt',
    title: 'MetaGPT: Meta Programming for Multi-Agent Collaboration',
    titleZh: 'MetaGPT：多智能体协作的元编程',
    authors: 'Hong et al.',
    venue: 'ICLR 2024',
    year: 2024,
    tags: ['多智能体', 'SOP'],
    status: '已读',
    rating: 3,
    summary: '把软件公司的 SOP 编码成角色与产物，让多智能体按流程交接，减少跑偏。'
  }
]
