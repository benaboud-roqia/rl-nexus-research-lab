declare module 'plotly.js-dist-min' {
  const Plotly: {
    react: (el: HTMLElement, data: unknown, layout: unknown, config?: unknown) => Promise<void>
  }
  export default Plotly
}
