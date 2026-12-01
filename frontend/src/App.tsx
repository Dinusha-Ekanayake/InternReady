import { useEffect, useState } from 'react'
import { fetchDemoCases } from '@/api/client'
import { AppHeader, type View } from '@/components/AppHeader'
import { DemoCasePicker } from '@/components/DemoCasePicker'
import { useConsultation } from '@/hooks/useConsultation'
import { ConsultationPage } from '@/pages/ConsultationPage'
import { KnowledgeBasePage } from '@/pages/KnowledgeBasePage'
import { WelcomePage } from '@/pages/WelcomePage'
import type { DemoCase } from '@/types'

export default function App() {
  const consultation = useConsultation()
  const [view, setView] = useState<View>('welcome')
  const [demoCases, setDemoCases] = useState<DemoCase[]>([])

  useEffect(() => {
    let cancelled = false
    fetchDemoCases()
      .then((cases) => {
        if (!cancelled) setDemoCases(cases)
      })
      .catch(() => {
        // The picker stays disabled; the consultation itself reports connection errors.
      })
    return () => {
      cancelled = true
    }
  }, [])

  function startConsultation() {
    consultation.start()
    setView('consult')
  }

  function loadDemoCase(demo: DemoCase) {
    consultation.loadCase(demo)
    setView('consult')
  }

  function restart() {
    consultation.reset()
    setView('welcome')
  }

  function navigate(next: View) {
    const hasConsultation = consultation.step !== null || consultation.loading
    setView(next === 'consult' && !hasConsultation ? 'welcome' : next)
  }

  return (
    <div className="min-h-screen bg-background">
      <AppHeader
        view={view}
        onNavigate={navigate}
        actions={<DemoCasePicker cases={demoCases} onSelect={loadDemoCase} />}
      />
      <main>
        {view === 'welcome' && (
          <WelcomePage onStart={startConsultation} onOpenKnowledge={() => setView('knowledge')} />
        )}
        {view === 'consult' && <ConsultationPage consultation={consultation} onRestart={restart} />}
        {view === 'knowledge' && <KnowledgeBasePage />}
      </main>
    </div>
  )
}
