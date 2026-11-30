import { HealthStatus } from '../components/HealthStatus'

export function HomePage() {
  return (
    <section>
      <h1>Bone Trauma Lesions</h1>
      <p>Describe skeletal lesions step by step, attach photos, and compare them with published cases.</p>
      <HealthStatus />
    </section>
  )
}
