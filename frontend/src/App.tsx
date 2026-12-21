import { createBrowserRouter, RouterProvider } from 'react-router-dom'
import { Layout } from './components/Layout'
import { CaseFormPage } from './pages/CaseFormPage'
import { CasesPage } from './pages/CasesPage'
import { CaseSearchPage } from './pages/CaseSearchPage'
import { HomePage } from './pages/HomePage'
import { MyCasesPage } from './pages/MyCasesPage'
import { NotFoundPage } from './pages/NotFoundPage'

const router = createBrowserRouter([
  {
    element: <Layout />,
    children: [
      { index: true, element: <HomePage /> },
      { path: 'my-cases', element: <MyCasesPage /> },
      { path: 'my-cases/:caseId/step/:step', element: <CaseFormPage /> },
      { path: 'cases', element: <CasesPage /> },
      { path: 'search', element: <CaseSearchPage /> },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
])

export default function App() {
  return <RouterProvider router={router} />
}