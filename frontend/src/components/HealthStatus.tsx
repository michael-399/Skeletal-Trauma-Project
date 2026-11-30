import { useCallback, useEffect, useState } from 'react'
import { ApiError } from '../api/client'
import { getHealth } from '../api/health'

type State =
  | { kind: 'loading' }
  | { kind: 'ok' }
  | { kind: 'error'; message: string }

export function HealthStatus() {
  const [state, setState] = useState<State>({ kind: 'loading' })

  const check = useCallback((signal?: AbortSignal) => {
    getHealth(signal)
      .then(() => setState({ kind: 'ok' }))
      .catch((err: unknown) => {
        if (signal?.aborted) return
        const message =
          err instanceof ApiError
            ? `API returned ${err.status}${err.detail ? `: ${String(err.detail)}` : ''}`
            : 'Could not reach the API'
        setState({ kind: 'error', message })
      })
  }, [])

  useEffect(() => {
    const controller = new AbortController()
    check(controller.signal)
    return () => controller.abort()
  }, [check])

  return (
    <div className={`health health--${state.kind}`} role="status" aria-live="polite">
      <span className="health__dot" aria-hidden="true" />
      <span>
        {state.kind === 'loading' && 'Checking API…'}
        {state.kind === 'ok' && 'API is up'}
        {state.kind === 'error' && state.message}
      </span>
      {state.kind !== 'loading' && (
        <button type="button" className="health__retry" onClick={() => {
            setState({ kind: 'loading' })
            check()
          }}>
          Recheck
        </button>
      )}
    </div>
  )
}
