import { Eq } from '../components/Katex'
import { ResultsTable } from '../components/ResultsTable'
import { download } from '../lib/api'
import { PageHeader } from '../components/PageHeader'

export function Publication() {
  return (
    <article className="mx-auto max-w-3xl space-y-6">
      <PageHeader kicker="Manuscript" title="When does a learned policy outperform a simple rule?">
        Roqia Benaboud · Artificial Intelligence & Data Science · Larbi Ben M'hidi University, Algeria
      </PageHeader>
      <section>
        <h2 className="text-xl font-medium">Abstract</h2>
        <p className="mt-2 text-sm leading-7">Five CPU experiments compare learned policies with explicit baselines on generated or simulated tasks: verifiable digit comparison, IoMT alert thresholds, wearable sampling, cooperative dispatch and edge radio power. Reported numbers are means over seeds 7, 42 and 91. The tasks are educational prototypes.</p>
      </section>
      <section>
        <h2 className="text-xl font-medium">Introduction</h2>
        <p className="mt-2 text-sm leading-7">Reinforcement learning is useful when a decision, a reward and a comparison policy can be stated exactly. This laboratory keeps those three objects visible and refuses to treat a higher return as a deployment claim.</p>
      </section>
      <section>
        <h2 className="text-xl font-medium">Problem statement</h2>
        <p className="mt-2 text-sm leading-7">For each task, estimate whether the implemented learner improves the stated evaluation metrics relative to the fixed rule, and report the cost of that change.</p>
      </section>
      <section>
        <h2 className="text-xl font-medium">Research questions</h2>
        <ul className="mt-2 list-disc space-y-1 pl-5 text-sm">
          <li>Does a verifiable reward match supervised continuation on the tiny digit task?</li>
          <li>Can DQN reduce IoMT false alarms relative to a 0.55 threshold?</li>
          <li>Does adaptive glove sampling reduce sample count without hiding reconstruction error?</li>
          <li>Does independent Q-learning reduce lost jobs under asymmetric queues?</li>
          <li>Does SAC reduce abstract energy while preserving delivered work?</li>
        </ul>
      </section>
      <section>
        <h2 className="text-xl font-medium">Related work</h2>
        <p className="mt-2 text-sm leading-7">The implementations follow standard algorithms: Q-learning, DQN, Double DQN, PPO, SAC, and GRPO. Dataset context for optional IoMT import is CICIoMT2024; that dataset was not used in the versioned runs.</p>
      </section>
      <section>
        <h2 className="text-xl font-medium">Methodology</h2>
        <p className="mt-2 text-sm leading-7">Control tasks share a paired evaluation on 16 matched episodes. Agents evaluate 100 greedy episodes. Reasoning uses a fixed held-out split of digit pairs. Only measured JSON files enter the tables.</p>
      </section>
      <section>
        <h2 className="text-xl font-medium">Mathematical formulation</h2>
        <Eq block tex={'r_{\\text{IoMT}}=-4m-f-0.1|\\tau_t-\\tau_{t-1}|'} />
        <Eq block tex={'r_{\\text{glove}}=-|\\hat s-s|-c(a)'} />
        <Eq block tex={'r_{\\text{agents}}=\\text{served}-2\\,\\text{lost}-0.1\\,\\text{pending}'} />
        <Eq block tex={'r_{\\text{energy}}=s-0.6p^2-2d-0.15q'} />
        <Eq block tex={'L^{\\text{CLIP}}=\\mathbb{E}[\\min(r_t A_t,\\,\\mathrm{clip}(r_t,0.8,1.2)A_t)]'} />
      </section>
      <section>
        <h2 className="text-xl font-medium">Experimental configuration</h2>
        <p className="mt-2 text-sm leading-7">Python 3.12, CPU, seeds 7/42/91. Control networks use MLP [32, 32], learning rate 0.001, batch size 64. Reasoning RL uses group size 8, clip [0.8, 1.2] and KL coefficient 0.02.</p>
      </section>
      <section>
        <h2 className="text-xl font-medium">Results</h2>
        {['reasoning-tiny', 'reasoning-distilgpt2', 'iomt', 'glove', 'agents', 'energy'].map((t) => (
          <div key={t} className="panel mt-3 p-3">
            <div className="mono mb-2 text-xs">{t}</div>
            <ResultsTable task={t} />
          </div>
        ))}
      </section>
      <section>
        <h2 className="text-xl font-medium">Discussion</h2>
        <p className="mt-2 text-sm leading-7">IoMT DQN reduced false alarms relative to the fixed threshold in the versioned tables. NeuroGlove DQN sampled less and reconstruction error rose. IQL reduced lost jobs. SAC used less abstract energy than half power. DistilGPT-2 RL accuracy decreased after the frozen-backbone updates. These statements are limited to the reported protocol.</p>
      </section>
      <section>
        <h2 className="text-xl font-medium">Limitations</h2>
        <p className="mt-2 text-sm leading-7">Three seeds are exploratory. Simulations contain no patient data, hardware traces or packet captures. The digit task emits one token. Energy units are uncalibrated. Immediate labels are available in the IoMT simulator.</p>
      </section>
      <section>
        <h2 className="text-xl font-medium">Future work</h2>
        <p className="mt-2 text-sm leading-7">Repeat reasoning across grouped splits, delay IoMT labels, cap consecutive glove holds, reverse agent demand at evaluation, and test bursty radio arrivals.</p>
      </section>
      <section>
        <h2 className="text-xl font-medium">References</h2>
        <ol className="mt-2 list-decimal space-y-1 pl-5 text-sm">
          <li>C. J. C. H. Watkins and P. Dayan. Q-learning. Machine Learning, 1992.</li>
          <li>V. Mnih et al. Human-level control through deep reinforcement learning. Nature, 2015.</li>
          <li>H. van Hasselt, A. Guez, D. Silver. Deep Reinforcement Learning with Double Q-learning. AAAI, 2016.</li>
          <li>J. Schulman et al. Proximal Policy Optimization Algorithms. arXiv:1707.06347, 2017.</li>
          <li>T. Haarnoja et al. Soft Actor-Critic. arXiv:1801.01290, 2018.</li>
          <li>Z. Shao et al. DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models. arXiv:2402.03300, 2024.</li>
          <li>A. Raffin et al. Stable-Baselines3: Reliable Reinforcement Learning Implementations. JMLR, 2021.</li>
          <li>M. Towers et al. Gymnasium: A Standard Interface for Reinforcement Learning Environments. 2024.</li>
          <li>S. Dadkhah et al. CICIoMT2024: A benchmark dataset for multi-protocol security assessment in IoMT. Internet of Things, 28:101351, 2024.</li>
          <li>V. Sanh et al. DistilBERT, a distilled version of BERT. arXiv:1910.01108, 2019. DistilGPT-2 weights: huggingface.co/distilgpt2.</li>
        </ol>
      </section>
      <div className="flex flex-wrap gap-2">
        <button className="btn" onClick={() => download('/api/export/pdf')}>PDF report</button>
        <button className="btn" onClick={() => download('/api/export/csv')}>CSV</button>
        <button className="btn" onClick={() => download('/api/export/json')}>JSON</button>
        <button className="btn" onClick={() => download('/api/export/latex?task=iomt')}>LaTeX table</button>
        <button className="btn" onClick={() => download('/api/export/notebook?task=iomt')}>Jupyter notebook</button>
        <button className="btn" onClick={() => window.print()}>Print / high-resolution charts</button>
      </div>
    </article>
  )
}
