import { NavLink, Outlet } from 'react-router-dom'

export function Layout() {
  return (
    <div className="layout">
      <header className="layout__header">
        <NavLink to="/" className="layout__brand">
          Bone Trauma Lesions
        </NavLink>
        <nav className="layout__nav" aria-label="Main">
          <NavLink to="/" end>
            Home
          </NavLink>
          <NavLink to="/my-cases">My cases</NavLink>
          <NavLink to="/cases">Publications</NavLink>
          <NavLink to="/search">Search</NavLink>
        </nav>
      </header>
      <main className="layout__main">
        <Outlet />
      </main>
    </div>
  )
}
