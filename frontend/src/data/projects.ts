import type { ProjectId } from '../types'

export const PROJECTS: {
  id: ProjectId
  path: string
  code: string
  name: string
  short: string
  algorithms: string[]
  environment: string
  color: string
  claim: string
}[] = [
  {
    id: 'reasoning',
    path: '/lab/reasoning',
    code: '01',
    name: 'LLM Reasoning',
    short: 'Verifiable rewards',
    algorithms: ['GRPO', 'PPO', 'SFT', 'Tiny Transformer', 'DistilGPT-2'],
    environment: 'Digit-pair comparison, one output token',
    color: '#8B5CF6',
    claim: 'Exact match earns 1. This does not establish general reasoning.',
  },
  {
    id: 'iomt',
    path: '/lab/iomt',
    code: '02',
    name: 'IoMT Cybersecurity',
    short: 'Adaptive alert thresholds',
    algorithms: ['DQN', 'PPO'],
    environment: 'Synthetic hospital telemetry scores',
    color: '#22D3EE',
    claim: 'Defensive simulation. No patient data or live captures.',
  },
  {
    id: 'glove',
    path: '/lab/glove',
    code: '03',
    name: 'NeuroGlove',
    short: 'Adaptive sampling',
    algorithms: ['DQN', 'Double DQN'],
    environment: 'Synthetic scalar motion signal',
    color: '#10B981',
    claim: 'Synthetic signals only. Not EMG and not a diagnostic device.',
  },
  {
    id: 'agents',
    path: '/lab/agents',
    code: '04',
    name: 'Multi-Agent Intelligence',
    short: 'Cooperative dispatch',
    algorithms: ['Independent Q-Learning'],
    environment: 'Two queues, two workers, shared reward',
    color: '#A78BFA',
    claim: 'Shared observations and payoffs, no explicit messages.',
  },
  {
    id: 'energy',
    path: '/lab/energy',
    code: '05',
    name: 'Intelligent IoT Energy',
    short: 'Edge radio power',
    algorithms: ['SAC', 'PPO'],
    environment: 'Queue, channel quality, continuous power',
    color: '#34D399',
    claim: 'Energy units are abstract p² totals, not watts.',
  },
]
