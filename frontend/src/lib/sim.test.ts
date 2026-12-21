import { describe, expect, it } from 'vitest'
import { BENCHMARKS } from '../data/benchmarks'

describe('measured tables', () => {
  it('loads measured IoMT DQN false-alarm mean', () => {
    expect(BENCHMARKS.iomt.methods.DQN.false_alarms.mean).toBeCloseTo(0.9375, 3)
  })

  it('loads measured tiny GRPO held-out accuracy', () => {
    expect(BENCHMARKS['reasoning-tiny'].methods.GRPO.test_accuracy.mean).toBeCloseTo(0.88889, 3)
  })

  it('loads measured IQL lost-job mean', () => {
    expect(BENCHMARKS.agents.methods.IQL.lost.mean).toBeCloseTo(0.29, 2)
  })
})
