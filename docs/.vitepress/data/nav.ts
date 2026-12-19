// 导航与侧边栏的唯一数据源：config 与 /toc 页面共用
export const industrialSidebar = [
  { text: '开始', items: [{ text: '工业自动化 · 板块概览', link: '/industrial/' }] },
  {
    text: '控制核心',
    items: [
      { text: 'PLC 原理及应用', link: '/industrial/plc' },
      { text: '计算机控制技术', link: '/industrial/computer-control' },
      { text: 'DSP 原理及应用', link: '/industrial/dsp' },
      { text: '可编程逻辑器件（FPGA/CPLD）', link: '/industrial/pld' }
    ]
  },
  {
    text: '电力与拖动',
    items: [
      { text: '供电技术', link: '/industrial/power' },
      { text: '电力拖动自动控制系统', link: '/industrial/drive' },
      { text: '电机与拖动', link: '/industrial/motor' }
    ]
  },
  {
    text: '系统与集成',
    items: [
      { text: '传感器与检测', link: '/industrial/sensor' },
      { text: '现场总线与工业以太网', link: '/industrial/fieldbus' },
      { text: 'SCADA / HMI / 组态', link: '/industrial/scada' },
      { text: '工业机器人与运动控制', link: '/industrial/robotics' }
    ]
  },
  {
    text: '工业 4.0',
    items: [
      { text: '工业 4.0 总览', link: '/industrial/industry40' },
      { text: 'IIoT 与边缘数据', link: '/industrial/iiot' },
      { text: '数字孪生与虚拟调试', link: '/industrial/digital-twin' }
    ]
  },
  { text: '实践', items: [{ text: '专业综合实训与项目案例', link: '/industrial/project' }] }
]

export const aiSidebar = [
  { text: '开始', items: [{ text: 'AI · 学习路径与概览', link: '/ai/' }] },
  {
    text: '基础',
    items: [
      { text: '机器学习基础', link: '/ai/ml' },
      { text: '深度学习基础', link: '/ai/dl' }
    ]
  },
  {
    text: '大模型',
    items: [
      { text: '大模型原理', link: '/ai/llm' },
      { text: '提示工程', link: '/ai/prompt' },
      { text: 'RAG 检索增强', link: '/ai/rag' },
      { text: '微调与对齐', link: '/ai/finetune' },
      { text: '推理与部署', link: '/ai/deploy' },
      { text: '模型对比与榜单', link: '/ai/models' }
    ]
  },
  {
    text: '应用',
    items: [
      { text: '工业 AI', link: '/ai/industrial' },
      { text: '案例：视觉质检', link: '/ai/case-vision' },
      { text: '案例：预测性维护', link: '/ai/case-maintenance' }
    ]
  }
]

export const agentSidebar = [
  { text: '开始', items: [{ text: 'Agent · 概念与全局', link: '/agent/' }] },
  {
    text: '核心部件',
    items: [
      { text: '概念与架构', link: '/agent/basics' },
      { text: '工具调用', link: '/agent/tool-use' },
      { text: '规划与反思', link: '/agent/planning' },
      { text: '记忆与知识', link: '/agent/memory' }
    ]
  },
  {
    text: '进阶与落地',
    items: [
      { text: '多智能体', link: '/agent/multi' },
      { text: '协议与生态（MCP）', link: '/agent/protocol' },
      { text: '评测与安全', link: '/agent/eval' },
      { text: '评测实操：30 条用例', link: '/agent/eval-practice' },
      { text: '工程化落地', link: '/agent/engineering' }
    ]
  }
]

export const papersSidebar = [
  { text: '论文', items: [{ text: '阅读清单', link: '/papers/' }] },
  {
    text: 'LLM 基础',
    items: [
      { text: 'Attention Is All You Need', link: '/papers/attention' },
      { text: 'GPT-3：少样本学习者', link: '/papers/gpt3' },
      { text: 'InstructGPT：人类反馈对齐', link: '/papers/instructgpt' }
    ]
  },
  {
    text: '检索增强',
    items: [
      { text: 'RAG：检索增强生成', link: '/papers/rag' },
      { text: 'Self-RAG：自我反思检索', link: '/papers/self-rag' }
    ]
  },
  {
    text: 'Agent',
    items: [
      { text: 'ReAct：推理与行动协同', link: '/papers/react' },
      { text: 'Toolformer：自学用工具', link: '/papers/toolformer' },
      { text: 'Reflexion：语言化强化学习', link: '/papers/reflexion' }
    ]
  },
  {
    text: '多智能体',
    items: [
      { text: 'AutoGen：多智能体对话', link: '/papers/autogen' },
      { text: 'MetaGPT：元编程协作', link: '/papers/metagpt' }
    ]
  },
  {
    text: '工具',
    items: [
      { text: '去哪儿挑论文', link: '/papers/explore' },
      { text: '术语表（中英对照）', link: '/papers/glossary' }
    ]
  }
]

export const resourcesSidebar = [
  {
    text: '资料库',
    items: [
      { text: '资料总览', link: '/resources/' },
      { text: '书单与课程', link: '/resources/books' },
      { text: '软件与工具', link: '/resources/tools' },
      { text: '常用网站', link: '/resources/sites' }
    ]
  }
]

export const toolsSidebar = [
  {
    text: '工具',
    items: [
      { text: '工具总览', link: '/tools/' },
      { text: '常用仪器清单', link: '/tools/instruments' },
      { text: '万用表', link: '/tools/multimeter' },
      { text: '示波器', link: '/tools/oscilloscope' },
      { text: '接地与绝缘测试', link: '/tools/ground-resistance' },
      { text: '常用元件与晶振', link: '/tools/components' },
      { text: '电机接线与启动', link: '/tools/motor-wiring' },
      { text: '常见故障排查', link: '/tools/troubleshooting' }
    ]
  }
]

export const aboutSidebar = [
  {
    text: '关于',
    items: [
      { text: '关于本站', link: '/about/' },
      { text: '打赏与鸣谢', link: '/about/donate' },
      { text: '更新日志', link: '/about/changelog' }
    ]
  }
]

export const nav = [
  { text: '工业自动化', link: '/industrial/', activeMatch: '^/industrial/' },
  { text: 'AI', link: '/ai/', activeMatch: '^/ai/' },
  { text: 'Agent', link: '/agent/', activeMatch: '^/agent/' },
  { text: '论文', link: '/papers/', activeMatch: '^/papers/' },
  { text: '工具', link: '/tools/', activeMatch: '^/tools/' },
  { text: '资料', link: '/resources/', activeMatch: '^/resources/' },
  {
    text: '关于',
    items: [
      { text: '关于本站', link: '/about/' },
      { text: '打赏与鸣谢', link: '/about/donate' },
      { text: '更新日志', link: '/about/changelog' },
      { text: '全站目录', link: '/toc' }
    ]
  }
]

export const sections = [
  {
    key: 'industrial',
    title: '工业自动化',
    desc: '从低压电器到 PLC、从供电到现场总线，把课本里的控制讲成能上手的东西。',
    link: '/industrial/',
    color: 'blue',
    sidebar: industrialSidebar
  },
  {
    key: 'ai',
    title: 'AI',
    desc: '机器学习、深度学习、大模型：原理、参数、部署，一条能走通的路。',
    link: '/ai/',
    color: 'violet',
    sidebar: aiSidebar
  },
  {
    key: 'agent',
    title: 'Agent',
    desc: '工具调用、规划、记忆、多智能体与 MCP：把模型变成能干活的系统。',
    link: '/agent/',
    color: 'cyan',
    sidebar: agentSidebar
  },
  {
    key: 'papers',
    title: '论文精读',
    desc: '十篇奠基论文，摘要中英对照，讲清方法、数字和我自己的判断。',
    link: '/papers/',
    color: 'purple',
    sidebar: papersSidebar
  },
  {
    key: 'tools',
    title: '工具',
    desc: '万用表、示波器、接地电阻测试仪、常用元件、电机接线与启动波形。',
    link: '/tools/',
    color: 'teal',
    sidebar: toolsSidebar
  }
]
