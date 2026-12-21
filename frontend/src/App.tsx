import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { Arena } from './pages/Arena'
import { Command } from './pages/Command'
import { LabAgents } from './pages/LabAgents'
import { LabEnergy } from './pages/LabEnergy'
import { LabGlove } from './pages/LabGlove'
import { LabIoMT } from './pages/LabIoMT'
import { LabReasoning } from './pages/LabReasoning'
import { Landing } from './pages/Landing'
import { Nexa } from './pages/Nexa'
import { Profile } from './pages/Profile'
import { Publication } from './pages/Publication'
import { Source } from './pages/Source'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route element={<Layout />}>
          <Route path="/command" element={<Command />} />
          <Route path="/lab/reasoning" element={<LabReasoning />} />
          <Route path="/lab/iomt" element={<LabIoMT />} />
          <Route path="/lab/glove" element={<LabGlove />} />
          <Route path="/lab/agents" element={<LabAgents />} />
          <Route path="/lab/energy" element={<LabEnergy />} />
          <Route path="/arena" element={<Arena />} />
          <Route path="/nexa" element={<Nexa />} />
          <Route path="/publication" element={<Publication />} />
          <Route path="/source" element={<Source />} />
          <Route path="/profile" element={<Profile />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
