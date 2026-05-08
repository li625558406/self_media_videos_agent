import { Outlet, Link, useLocation } from 'react-router-dom'

export default function Layout() {
  const location = useLocation()

  const nav = [
    { to: '/projects', label: '项目' },
    { to: '/settings', label: '设置' },
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
          <Link to="/projects" className="text-lg font-bold text-blue-600">
            短视频创作工具
          </Link>
          <nav className="flex gap-4">
            {nav.map(n => (
              <Link
                key={n.to}
                to={n.to}
                className={`text-sm font-medium ${
                  location.pathname.startsWith(n.to)
                    ? 'text-blue-600'
                    : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                {n.label}
              </Link>
            ))}
          </nav>
        </div>
      </header>
      <main className="max-w-6xl mx-auto px-4 py-6">
        <Outlet />
      </main>
    </div>
  )
}
