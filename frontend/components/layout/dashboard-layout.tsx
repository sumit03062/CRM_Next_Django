'use client'

import { useAuth } from '@/lib/auth-context'
import { useRouter, usePathname } from 'next/navigation'
import Link from 'next/link'
import { useState, useEffect } from 'react'

export function DashboardLayout({ children }: { children: React.ReactNode }) {
  const { user, logout } = useAuth()
  const router = useRouter()
  const pathname = usePathname()
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [mounted, setMounted] = useState(false)
  const [isLogoutLoading, setIsLogoutLoading] = useState(false)

  useEffect(() => {
    setMounted(true)
  }, [])

  function handleLogout() {
    setIsLogoutLoading(true)
    logout()
    router.push('/auth/login')
  }

  if (!mounted) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  const isAdmin = user?.role === 'admin'
  const isManager = user?.role === 'manager'

  const menuItems = [
    { href: '/dashboard', label: 'Dashboard', icon: '📊', color: 'text-blue-500' },
    { href: '/leads', label: 'Leads', icon: '👥', color: 'text-green-500' },
    { href: '/customers', label: 'Customers', icon: '🏢', color: 'text-purple-500' },
    { href: '/deals', label: 'Deals', icon: '💼', color: 'text-yellow-500' },
    { href: '/tasks', label: 'Tasks', icon: '✓', color: 'text-red-500' },
    { href: '/reports', label: 'Reports', icon: '📈', color: 'text-indigo-500' },
    { href: '/ai-chat', label: 'AI Assistant', icon: '🤖', color: 'text-cyan-500' },
    ...(isAdmin || isManager ? [{ href: '/admin', label: 'Settings', icon: '⚙️', color: 'text-gray-500' }] : []),
  ]

  const isActive = (href: string) => pathname === href

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className={`${sidebarOpen ? 'w-64' : 'w-20'} bg-gradient-to-b from-gray-900 to-gray-800 text-white transition-all duration-300 flex flex-col shadow-xl border-r border-gray-700`}>
        {/* Logo */}
        <div className="p-4 border-b border-gray-700">
          <Link href="/dashboard" className={`flex items-center gap-3 ${!sidebarOpen && 'justify-center'}`}>
            <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center font-bold text-lg">
              ⚡
            </div>
            {sidebarOpen && <span className="font-bold text-xl">AI-CRM</span>}
          </Link>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-4 space-y-2 overflow-y-auto">
          {menuItems.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-200 ${
                isActive(item.href)
                  ? 'bg-blue-600 text-white shadow-lg'
                  : 'text-gray-300 hover:bg-gray-700/50 hover:text-white'
              }`}
              title={!sidebarOpen ? item.label : undefined}
            >
              <span className={`text-xl flex-shrink-0 ${isActive(item.href) ? 'scale-110' : ''}`}>
                {item.icon}
              </span>
              {sidebarOpen && <span className="font-medium text-sm">{item.label}</span>}
            </Link>
          ))}
        </nav>

        {/* Sidebar Footer */}
        <div className="p-4 border-t border-gray-700 space-y-3">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="w-full p-2 hover:bg-gray-700 rounded-lg transition text-gray-300 hover:text-white"
            title={sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'}
            aria-label={sidebarOpen ? 'Collapse sidebar' : 'Expand sidebar'}
          >
            {sidebarOpen ? (
              <svg className="w-5 h-5 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
              </svg>
            ) : (
              <svg className="w-5 h-5 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
              </svg>
            )}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top Navigation Bar */}
        <header className="bg-white shadow-sm border-b border-gray-200 h-16 flex items-center justify-between px-6">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">
              Welcome back, {user?.first_name || 'User'}! 👋
            </h2>
          </div>

          <div className="flex items-center gap-4">
            {/* Notifications */}
            <button
              className="p-2 hover:bg-gray-100 rounded-lg transition text-gray-600 hover:text-gray-900 relative"
              aria-label="Notifications"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
              </svg>
              <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
            </button>

            {/* User Menu */}
            <div className="flex items-center gap-3 pl-4 border-l border-gray-200">
              <div className="text-right hidden sm:block">
                <p className="text-sm font-semibold text-gray-900">{user?.full_name || 'User'}</p>
                <p className="text-xs text-gray-600 capitalize">{user?.role || 'user'}</p>
              </div>
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-blue-600 rounded-full flex items-center justify-center text-white font-bold text-sm">
                {user?.first_name?.[0]?.toUpperCase() || 'U'}
              </div>

              {/* Logout Button */}
              <button
                onClick={handleLogout}
                disabled={isLogoutLoading}
                className="p-2 hover:bg-gray-100 rounded-lg transition text-gray-600 hover:text-gray-900 disabled:opacity-50"
                title="Logout"
                aria-label="Logout"
              >
                {isLogoutLoading ? (
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
                ) : (
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                  </svg>
                )}
              </button>
            </div>
          </div>
        </header>

        {/* Content Area */}
        <main className="flex-1 overflow-auto">
          <div className="p-6">
            {children}
          </div>
        </main>
      </div>
    </div>
  )
}
