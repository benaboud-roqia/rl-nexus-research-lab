import { useMemo } from 'react'
import katex from 'katex'

export function Eq({ tex, block = false }: { tex: string; block?: boolean }) {
  const html = useMemo(
    () =>
      katex.renderToString(tex, {
        throwOnError: false,
        displayMode: block,
      }),
    [tex, block],
  )
  return <span className={block ? 'block my-3 overflow-x-auto' : ''} dangerouslySetInnerHTML={{ __html: html }} />
}
