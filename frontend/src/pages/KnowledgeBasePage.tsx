import { useEffect, useState } from 'react'
import { fetchKnowledge } from '@/api/client'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { formatHours } from '@/lib/format'
import { cn } from '@/lib/utils'
import type { Knowledge, RuleDoc } from '@/types'

type Load = { state: 'loading' } | { state: 'error'; message: string } | { state: 'ready'; data: Knowledge }

function RulesTable({ rules }: { rules: RuleDoc[] }) {
  const modules = [...new Set(rules.map((rule) => rule.module))]
  const [selected, setSelected] = useState<string | null>(null)
  const visible = selected ? rules.filter((rule) => rule.module === selected) : rules

  return (
    <div className="grid gap-3">
      <div className="flex flex-wrap gap-2" role="group" aria-label="Filter by module">
        {[null, ...modules].map((module) => (
          <button
            key={module ?? 'all'}
            type="button"
            aria-pressed={selected === module}
            onClick={() => setSelected(module)}
            className={cn(
              'rounded-full border px-3 py-1 text-sm',
              selected === module
                ? 'border-primary bg-primary text-primary-foreground'
                : 'bg-card hover:bg-accent',
            )}
          >
            {module ?? `All rules (${rules.length})`}
          </button>
        ))}
      </div>
      <div className="overflow-hidden rounded-xl border bg-card">
        <Table>
          <TableHeader>
            <TableRow className="bg-muted/60 hover:bg-muted/60">
              <TableHead className="w-20">Rule</TableHead>
              <TableHead className="w-44">Module</TableHead>
              <TableHead className="w-20">Salience</TableHead>
              <TableHead className="w-16">CF</TableHead>
              <TableHead>IF … THEN …</TableHead>
              <TableHead className="w-28">Review</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {visible.map((rule) => (
              <TableRow key={rule.id}>
                <TableCell className="align-top font-mono text-xs">{rule.id}</TableCell>
                <TableCell className="align-top text-sm whitespace-normal">{rule.module}</TableCell>
                <TableCell className="align-top font-mono text-sm">{rule.salience}</TableCell>
                <TableCell className="align-top font-mono text-sm">{rule.cf ?? '–'}</TableCell>
                <TableCell className="align-top text-sm whitespace-normal">
                  <p>{rule.plain_english}</p>
                  <p className="mt-1 text-xs text-muted-foreground">
                    <span className="font-medium">Rationale:</span> {rule.rationale}
                  </p>
                </TableCell>
                <TableCell className="align-top">
                  <span className="rounded-full bg-suspected-soft px-2 py-0.5 text-xs font-medium text-suspected">
                    {rule.review_status}
                  </span>
                  {rule.weight_status === 'provisional' && (
                    <span className="mt-1 block text-xs text-muted-foreground">weight provisional</span>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
    </div>
  )
}

function FramesTable({ data }: { data: Knowledge }) {
  return (
    <div className="grid gap-4">
      <div className="overflow-hidden rounded-xl border bg-card">
        <Table>
          <TableHeader>
            <TableRow className="bg-muted/60 hover:bg-muted/60">
              <TableHead>Activity frame</TableHead>
              <TableHead className="w-44">Area</TableHead>
              <TableHead className="w-20">Hours</TableHead>
              <TableHead>Addresses gap</TableHead>
              <TableHead>Prerequisite of</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {data.activities.map((activity) => (
              <TableRow key={activity.id}>
                <TableCell className="align-top whitespace-normal">
                  <p className="text-sm font-medium">{activity.title}</p>
                  <p className="font-mono text-xs text-muted-foreground">{activity.id}</p>
                  <p className="mt-1 text-xs text-muted-foreground">Alternative: {activity.alternative}</p>
                </TableCell>
                <TableCell className="align-top text-sm whitespace-normal">{data.areas[activity.area]}</TableCell>
                <TableCell className="align-top font-mono text-sm">{formatHours(activity.est_hours)}</TableCell>
                <TableCell className="align-top font-mono text-xs whitespace-normal">
                  {activity.addresses.join(', ') || '–'}
                </TableCell>
                <TableCell className="align-top font-mono text-xs whitespace-normal">
                  {activity.prerequisite_of.join(', ') || '–'}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
    </div>
  )
}

function QuestionsTable({ data }: { data: Knowledge }) {
  return (
    <div className="overflow-hidden rounded-xl border bg-card">
      <Table>
        <TableHeader>
          <TableRow className="bg-muted/60 hover:bg-muted/60">
            <TableHead className="w-28">Question</TableHead>
            <TableHead className="w-28">Stage</TableHead>
            <TableHead className="w-24">Role</TableHead>
            <TableHead>Text</TableHead>
          </TableRow>
        </TableHeader>
        <TableBody>
          {data.questions.map((question) => (
            <TableRow key={question.id}>
              <TableCell className="font-mono text-xs">{question.id}</TableCell>
              <TableCell className="text-sm">{question.stage}</TableCell>
              <TableCell className="text-sm">{question.role ?? 'both'}</TableCell>
              <TableCell className="text-sm whitespace-normal">{question.text}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  )
}

export function KnowledgeBasePage() {
  const [load, setLoad] = useState<Load>({ state: 'loading' })

  useEffect(() => {
    let cancelled = false
    fetchKnowledge()
      .then((data) => {
        if (!cancelled) setLoad({ state: 'ready', data })
      })
      .catch((failure: unknown) => {
        if (!cancelled) {
          const message = failure instanceof Error ? failure.message : 'Could not load the knowledge base.'
          setLoad({ state: 'error', message })
        }
      })
    return () => {
      cancelled = true
    }
  }, [])

  return (
    <div className="mx-auto grid max-w-7xl gap-5 px-6 py-8">
      <div>
        <h1 className="text-3xl font-semibold">Knowledge base</h1>
        <p className="max-w-3xl text-muted-foreground">
          The domain knowledge lives here, separate from the inference engine that reasons over it.
          Changing a rule or activity changes the advice without touching the engine. All rules are
          drafts pending expert review.
        </p>
      </div>
      {load.state === 'loading' && <p role="status" className="text-muted-foreground">Loading…</p>}
      {load.state === 'error' && (
        <p role="alert" className="rounded-lg border border-destructive/40 bg-destructive/10 px-4 py-3 text-sm text-destructive">
          {load.message}
        </p>
      )}
      {load.state === 'ready' && (
        <Tabs defaultValue="rules" className="gap-4">
          <TabsList variant="line" className="h-auto w-full justify-start border-b">
            <TabsTrigger value="rules" className="h-9 flex-none px-4 text-sm">
              Rules ({load.data.rules.length})
            </TabsTrigger>
            <TabsTrigger value="activities" className="h-9 flex-none px-4 text-sm">
              Activities ({load.data.activities.length})
            </TabsTrigger>
            <TabsTrigger value="questions" className="h-9 flex-none px-4 text-sm">
              Questions ({load.data.questions.length})
            </TabsTrigger>
          </TabsList>
          <TabsContent value="rules">
            <RulesTable rules={load.data.rules} />
          </TabsContent>
          <TabsContent value="activities">
            <FramesTable data={load.data} />
          </TabsContent>
          <TabsContent value="questions">
            <QuestionsTable data={load.data} />
          </TabsContent>
        </Tabs>
      )}
    </div>
  )
}
