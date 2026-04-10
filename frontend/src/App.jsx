import { useState } from 'react'
import './App.css'

import Header from './components/Header'
import VaultStatusBar from './components/VaultStatusBar'
import TicketIntakeForm from './components/TicketIntakeForm'
import SimilarityResultsPanel from './components/SimilarityResultsPanel'
import GeneratorPanel from './components/GeneratorPanel'

export default function App() {
  const [analysisResults, setAnalysisResults] = useState(null)
  const [analysisLoading, setAnalysisLoading] = useState(false)
  const [prefillTicket, setPrefillTicket] = useState(null)

  function handleIncomingGenerated(ticket) {
    // Pre-fill the intake form with the generated incoming ticket
    setPrefillTicket(ticket)
    setAnalysisResults(null)
  }

  return (
    <div className="app-layout">
      <Header />
      <VaultStatusBar />

      <main className="app-main">
        <TicketIntakeForm
          onResults={setAnalysisResults}
          onLoading={setAnalysisLoading}
          prefillTicket={prefillTicket}
          onPrefillConsumed={() => setPrefillTicket(null)}
        />

        <SimilarityResultsPanel
          results={analysisResults}
          loading={analysisLoading}
        />

        <GeneratorPanel onIncomingGenerated={handleIncomingGenerated} />
      </main>
    </div>
  )
}
