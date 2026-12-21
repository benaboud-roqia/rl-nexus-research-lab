import type { TaskSummary } from '../types'

const seeds = [7, 42, 91]

function stats(values: number[]) {
  const mean = values.reduce((a, b) => a + b, 0) / values.length
  const variance =
    values.reduce((a, b) => a + (b - mean) ** 2, 0) / (values.length - 1)
  return { mean, std: Math.sqrt(variance), values, seeds }
}

function pack(
  task: string,
  rows: Record<string, Record<string, number[]>>,
): TaskSummary {
  const methods: TaskSummary['methods'] = {}
  for (const [method, metrics] of Object.entries(rows)) {
    methods[method] = {}
    for (const [metric, values] of Object.entries(metrics)) {
      methods[method][metric] = stats(values)
    }
  }
  return {
    task,
    available: true,
    note: 'Mean ± sample standard deviation over training seeds 7, 42 and 91. Versioned measured runs.',
    methods,
  }
}

export const BENCHMARKS: Record<string, TaskSummary> = {
  'reasoning-tiny': pack('reasoning-tiny', {
    warmup: {
      train_accuracy: [0.63889, 0.65278, 0.80556],
      test_accuracy: [0.5, 0.55556, 0.77778],
    },
    continued_SFT: {
      train_accuracy: [1, 1, 1],
      test_accuracy: [0.88889, 0.88889, 0.88889],
    },
    GRPO: {
      train_accuracy: [1, 1, 1],
      test_accuracy: [0.88889, 0.77778, 1],
    },
    PPO: {
      train_accuracy: [1, 1, 1],
      test_accuracy: [0.88889, 0.77778, 1],
    },
  }),
  'reasoning-distilgpt2': pack('reasoning-distilgpt2', {
    warmup: {
      train_accuracy: [0.5, 0.5, 0.5],
      test_accuracy: [0.5, 0.5, 0.5],
    },
    continued_SFT: {
      train_accuracy: [0.40278, 0.43056, 0.43056],
      test_accuracy: [0.5, 0.44444, 0.44444],
    },
    GRPO: {
      train_accuracy: [0.19444, 0.19444, 0.19444],
      test_accuracy: [0.22222, 0.22222, 0.22222],
    },
    PPO: {
      train_accuracy: [0.19444, 0.19444, 0.19444],
      test_accuracy: [0.22222, 0.22222, 0.22222],
    },
  }),
  iomt: pack('iomt', {
    fixed: {
      return: [-13.5, -13.5, -13.5],
      misses: [1.9375, 1.9375, 1.9375],
      false_alarms: [5.75, 5.75, 5.75],
      events: [10.125, 10.125, 10.125],
    },
    DQN: {
      return: [-5.02219, -5.14781, -6.13469],
      misses: [0.875, 0.875, 1.125],
      false_alarms: [1.0, 1.0, 0.8125],
      events: [10.125, 10.125, 10.125],
    },
    PPO: {
      return: [-13.50563, -15.63125, -7.80344],
      misses: [1.9375, 2.375, 0.3125],
      false_alarms: [5.75, 5.8125, 6.3125],
      events: [10.125, 10.125, 10.125],
    },
  }),
  glove: pack('glove', {
    fixed: {
      return: [-5.30185, -5.30185, -5.30185],
      error: [3.06185, 3.06185, 3.06185],
      cost: [2.24, 2.24, 2.24],
      samples: [64, 64, 64],
    },
    DQN: {
      return: [-5.21139, -5.07396, -5.22165],
      error: [3.10482, 3.61709, 3.15227],
      cost: [2.10656, 1.45687, 2.06937],
      samples: [60.1875, 41.625, 59.125],
    },
    DoubleDQN: {
      return: [-5.30185, -5.18095, -5.22715],
      error: [3.06185, 3.3872, 3.19715],
      cost: [2.24, 1.79375, 2.03],
      samples: [64, 51.25, 54.875],
    },
  }),
  agents: pack('agents', {
    fixed: {
      return: [58.563, 58.563, 58.563],
      lost: [6.74, 6.74, 6.74],
      served: [94.1, 94.1, 94.1],
    },
    IQL: {
      return: [87.678, 87.422, 82.621],
      lost: [0.11, 0.31, 0.45],
      served: [102.16, 101.99, 101.28],
    },
  }),
  energy: pack('energy', {
    fixed: {
      return: [20.01613, 20.01613, 20.01613],
      energy: [16, 16, 16],
      dropped: [0, 0, 0],
      sent: [31.74353, 31.74353, 31.74353],
    },
    SAC: {
      return: [21.20818, 20.96036, 21.19889],
      energy: [13.72479, 14.51609, 11.969],
      dropped: [0, 0, 0],
      sent: [31.78303, 31.8555, 31.66664],
    },
    PPO: {
      return: [19.90261, 20.28459, 18.53547],
      energy: [13.29051, 12.54696, 13.42999],
      dropped: [0, 0, 0],
      sent: [31.5369, 31.67291, 31.45387],
    },
  }),
}

export const PER_SEED = {
  iomt: {
    7: { DQN: { return: -5.02219, misses: 0.875, false_alarms: 1.0 } },
    42: { DQN: { return: -5.14781, misses: 0.875, false_alarms: 1.0 } },
    91: { DQN: { return: -6.13469, misses: 1.125, false_alarms: 0.8125 } },
  },
}
